from pathlib import Path
from io import BytesIO
import os
import uuid
import secrets
import time
from threading import Lock

import pandas as pd
from flask import Flask, jsonify, render_template, request, send_file, session
from werkzeug.utils import secure_filename

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = BASE_DIR / "uploads"
DEFAULT_DATA = DATA_DIR / "Automobile_Service_Center_Cleaned.csv"
UPLOAD_DIR.mkdir(exist_ok=True)

app = Flask(__name__)
app.config.update(MAX_CONTENT_LENGTH=10 * 1024 * 1024, SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32), SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax", SESSION_COOKIE_SECURE=bool(os.environ.get("RENDER")))
CACHE = {}
LOCK = Lock()

REQUIRED_COLUMNS = [
    "Service ID", "Customer Name", "Vehicle Number", "Vehicle Brand",
    "Vehicle Type", "Service Date", "Service Type", "Spare Part Name",
    "Labour Cost", "Spare Parts Cost", "Payment Mode", "Service Status",
    "Labour Expense", "Spare Parts Purchase Cost", "Other Expenses",
    "Total Revenue", "Total Expenses", "Net Profit", "Profit Margin %",
    "Customer Rating", "Service Duration (Hours)", "Service Center Location"
]
NUMERIC_COLUMNS = [
    "Labour Cost", "Spare Parts Cost", "Labour Expense",
    "Spare Parts Purchase Cost", "Other Expenses", "Total Revenue",
    "Total Expenses", "Net Profit", "Profit Margin %",
    "Customer Rating", "Service Duration (Hours)"
]

def normalize_dataframe(frame):
    frame = frame.copy()
    frame.columns = [str(c).strip() for c in frame.columns]
    missing = [c for c in REQUIRED_COLUMNS if c not in frame.columns]
    if missing:
        raise ValueError("This file is missing required cleaned-data columns: " + ", ".join(missing))

    frame = frame[REQUIRED_COLUMNS]
    frame["Service Date"] = pd.to_datetime(frame["Service Date"], errors="coerce")
    for col in NUMERIC_COLUMNS:
        frame[col] = pd.to_numeric(frame[col], errors="coerce")
    for col in ["Service ID", "Customer Name", "Vehicle Number", "Vehicle Brand",
                "Vehicle Type", "Service Type", "Spare Part Name", "Payment Mode",
                "Service Status", "Service Center Location"]:
        frame[col] = frame[col].fillna("Not Provided").astype(str).str.strip()

    frame = frame.dropna(subset=["Service Date", "Total Revenue", "Total Expenses", "Net Profit"])
    frame = frame.drop_duplicates(subset=["Service ID"], keep="first")
    frame = frame[frame["Service ID"].ne("")].copy()
    frame["Customer Name"] = "Redacted"
    frame["Vehicle Number"] = "Redacted"
    frame["Service ID"] = [f"JOB-{i:06}" for i in range(1, len(frame)+1)]
    return frame

def load_default():
    if not DEFAULT_DATA.exists():
        raise FileNotFoundError(f"Default dataset not found: {DEFAULT_DATA}")
    return normalize_dataframe(pd.read_csv(DEFAULT_DATA))

ACTIVE_DATA = load_default()
ACTIVE_DATASET_NAME = "Automobile_Service_Center_Cleaned.csv"

def active():
    key = session.get("dataset_key")
    with LOCK:
        entry = CACHE.get(key)
        if entry and time.monotonic() - entry[2] < 1800:
            return entry[:2]
    return ACTIVE_DATA, ACTIVE_DATASET_NAME

def filtered_data(args):
    data = active()[0].copy()
    mapping = {
        "vehicle_type": "Vehicle Type",
        "service_type": "Service Type",
        "status": "Service Status",
        "payment_mode": "Payment Mode",
        "location": "Service Center Location",
        "brand": "Vehicle Brand",
    }
    for key, col in mapping.items():
        value = args.get(key, "").strip()
        if value and value.lower() not in ("all", "all types", "all statuses"):
            data = data[data[col].astype(str) == value]

    start = args.get("date_from", "").strip()
    end = args.get("date_to", "").strip()
    if start:
        start_date = pd.to_datetime(start, errors="coerce")
        if pd.notna(start_date):
            data = data[data["Service Date"] >= start_date]
    if end:
        end_date = pd.to_datetime(end, errors="coerce")
        if pd.notna(end_date):
            data = data[data["Service Date"] <= end_date + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)]
    return data

def safe_records(series):
    return [None if pd.isna(x) else x for x in series.tolist()]

def summary_for(data):
    total_revenue = float(data["Total Revenue"].sum())
    total_expenses = float(data["Total Expenses"].sum())
    net_profit = float(data["Net Profit"].sum())
    profit_margin = (net_profit / total_revenue * 100) if total_revenue else 0
    rating = float(data["Customer Rating"].mean()) if data["Customer Rating"].notna().any() else 0

    status = data["Service Status"].value_counts().sort_values(ascending=False)
    service_type = data["Service Type"].value_counts()
    vehicle = data.groupby("Vehicle Type")["Service ID"].count().sort_values(ascending=False)
    monthly = data.assign(Month=data["Service Date"].dt.to_period("M").astype(str)).groupby("Month")["Total Revenue"].sum().sort_index()
    brands = data.groupby("Vehicle Brand")["Service ID"].count().sort_values(ascending=False).head(10)
    payment = data.groupby("Payment Mode")["Total Revenue"].sum().sort_values(ascending=False)
    expenses = data[["Labour Expense", "Spare Parts Purchase Cost", "Other Expenses"]].sum()
    ratings = data["Customer Rating"].dropna().round().astype(int).value_counts().reindex([1,2,3,4,5], fill_value=0)
    location = data.groupby("Service Center Location")["Service ID"].count().sort_values(ascending=False)
    duration = data.groupby("Service Type")["Service Duration (Hours)"].mean()

    return {
        "dataset_name": active()[1],
        "total_records": int(len(data)),
        "total_revenue": total_revenue,
        "total_expenses": total_expenses,
        "net_profit": net_profit,
        "profit_margin": profit_margin,
        "completed": int((data["Service Status"] == "Completed").sum()),
        "pending": int((data["Service Status"] == "Pending").sum()),
        "in_progress": int((data["Service Status"] == "In Progress").sum()),
        "cancelled": int((data["Service Status"] == "Cancelled").sum()),
        "average_rating": rating,
        "rated_records": int(data["Customer Rating"].notna().sum()),
        "average_duration": float(data["Service Duration (Hours)"].mean()) if data["Service Duration (Hours)"].notna().any() else 0,
        "service_status": {"labels": status.index.tolist(), "values": [int(x) for x in status.values]},
        "service_mix": {"labels": service_type.index.tolist(), "values": [int(x) for x in service_type.values]},
        "vehicle_types": {"labels": vehicle.index.tolist(), "values": [int(x) for x in vehicle.values]},
        "monthly_revenue": {"labels": monthly.index.tolist(), "values": [float(x) for x in monthly.values]},
        "brand_count": int(data["Vehicle Brand"].nunique()),
        "top_brands": {"labels": brands.index.tolist(), "values": [int(x) for x in brands.values]},
        "payment_revenue": {"labels": payment.index.tolist(), "values": [float(x) for x in payment.values]},
        "expense_mix": {"labels": ["Labour Expense", "Spare Parts Purchase Cost", "Other Expenses"], "values": [float(x) for x in expenses.values]},
        "rating_distribution": {"labels": ["1 star", "2 stars", "3 stars", "4 stars", "5 stars"], "values": [int(x) for x in ratings.values]},
        "location_services": {"labels": location.index.tolist(), "values": [int(x) for x in location.values]},
        "duration_by_service": {"labels": duration.index.tolist(), "values": [float(x) for x in duration.fillna(0).values]},
    }

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "records": int(len(active()[0])), "dataset": active()[1]})

@app.route("/api/filters")
def filters():
    d = active()[0]
    return jsonify({
        "vehicle_types": sorted(d["Vehicle Type"].dropna().unique().tolist()),
        "service_types": sorted(d["Service Type"].dropna().unique().tolist()),
        "statuses": sorted(d["Service Status"].dropna().unique().tolist()),
        "payment_modes": sorted(d["Payment Mode"].dropna().unique().tolist()),
        "locations": sorted(d["Service Center Location"].dropna().unique().tolist()),
        "brands": sorted(d["Vehicle Brand"].dropna().unique().tolist()),
        "min_date": d["Service Date"].min().strftime("%Y-%m-%d") if len(d) else "",
        "max_date": d["Service Date"].max().strftime("%Y-%m-%d") if len(d) else "",
    })

@app.route("/api/summary")
def summary():
    return jsonify(summary_for(filtered_data(request.args)))

@app.route("/api/table")
def table():
    d = filtered_data(request.args)
    query = request.args.get("q", "").strip().lower()
    if query:
        mask = d.astype(str).apply(lambda col: col.str.lower().str.contains(query, na=False, regex=False)).any(axis=1)
        d = d[mask]
    page = max(int(request.args.get("page", 1)), 1)
    page_size = min(max(int(request.args.get("page_size", 12)), 1), 100)
    total = len(d)
    start = (page - 1) * page_size
    view = d.iloc[start:start + page_size].copy()
    view["Service Date"] = view["Service Date"].dt.strftime("%Y-%m-%d")
    view = view.astype(object).where(pd.notna(view), None)
    return jsonify({
        "total": int(total),
        "page": page,
        "page_size": page_size,
        "pages": max(1, (total + page_size - 1) // page_size),
        "columns": REQUIRED_COLUMNS,
        "rows": view.to_dict(orient="records")
    })

@app.route("/api/download")
def download():
    d = filtered_data(request.args).copy()
    d["Service Date"] = d["Service Date"].dt.strftime("%Y-%m-%d")
    output = BytesIO()
    d.to_csv(output, index=False)
    output.seek(0)
    return send_file(output, mimetype="text/csv", as_attachment=True,
                     download_name="Automobile_Service_Center_Filtered_Data.csv")

@app.route("/api/upload", methods=["POST"])
def upload():
    if "dataset" not in request.files:
        return jsonify({"error": "Choose a CSV or Excel file first."}), 400
    file = request.files["dataset"]
    if not file.filename:
        return jsonify({"error": "No file selected."}), 400
    ext = Path(secure_filename(file.filename)).suffix.lower()
    if ext not in [".csv", ".xlsx", ".xls"]:
        return jsonify({"error": "Only .csv, .xlsx and .xls files are supported."}), 400
    try:
        if ext == ".csv":
            incoming = pd.read_csv(file)
        else:
            book = pd.ExcelFile(file)
            sheet = "Cleaned_Data" if "Cleaned_Data" in book.sheet_names else book.sheet_names[0]
            incoming = pd.read_excel(book, sheet_name=sheet)
        if len(incoming) > 50000:
            return jsonify({"error": "Maximum 50,000 rows per upload."}), 400
        cleaned = normalize_dataframe(incoming)
        if len(cleaned) == 0:
            return jsonify({"error": "No valid service records were found in the uploaded file."}), 400
        key = session.get("dataset_key") or secrets.token_hex(24)
        session["dataset_key"] = key
        with LOCK:
            for k in list(CACHE):
                if time.monotonic() - CACHE[k][2] >= 1800:
                    CACHE.pop(k)
            if key not in CACHE and len(CACHE) >= 4:
                CACHE.pop(min(CACHE, key=lambda k: CACHE[k][2]))
            CACHE[key] = (cleaned, "Uploaded dataset", time.monotonic())
        return jsonify({
            "message": "Dataset loaded successfully.",
            "dataset_name": "Uploaded dataset",
            "records": int(len(cleaned)),
            "columns": int(len(cleaned.columns))
        })
    except Exception as exc:
        return jsonify({"error": "Unable to read or validate the file. Check the required columns and formats."}), 400

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)

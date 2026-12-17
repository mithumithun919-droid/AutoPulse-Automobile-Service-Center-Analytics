# AutoPulse – Automobile Service Center Intelligence & Analytics

### Turning Automotive Service Data into Actionable Business Insights

![Power BI](https://img.shields.io/badge/Power%20BI-Business%20Intelligence-F2C811?logo=powerbi&logoColor=black) ![Power Query](https://img.shields.io/badge/Power%20Query-Data%20Preparation-217346) ![DAX](https://img.shields.io/badge/DAX-Analytics-E97627) ![Python](https://img.shields.io/badge/Python-Backend-3776AB?logo=python&logoColor=white) ![Flask](https://img.shields.io/badge/Flask-Web%20App-333333?logo=flask) ![Render](https://img.shields.io/badge/Render-Deployed-46E3B7)

### 🚀 [VIEW LIVE DASHBOARD](https://automobile-service-center-analytics.onrender.com)

An end-to-end **Power BI data analytics project** exploring automobile service demand, workshop operations, financial performance, customer satisfaction and payment patterns. The project extends a five-page Power BI report into AutoPulse, an interactive, full-stack automotive analytics website with animated workshop illustrations, dynamic filters and a searchable data explorer.

[![AutoPulse website preview](images/website-preview.png)](https://automobile-service-center-analytics.onrender.com)

*Local preview of the workshop-themed web application. The hosted free instance may respond slowly after inactivity.*

---

## Project at a Glance

| Metric | Value |
|---|---:|
| Initial records (reported) | 50,000 |
| Cleaned records | 19,669 |
| Columns | 22 |
| Record count reduction | 60.66% |
| Power BI dashboard pages | 5 |
| Website analytical sections | 6 |
| Presentation slides | 16 |

## Project Downloads

| Resource | Access |
|---|---|
| Interactive web dashboard | [Launch AutoPulse](https://automobile-service-center-analytics.onrender.com) |
| Cleaned practice dataset | [Download CSV](https://raw.githubusercontent.com/mithumithun919-droid/AutoPulse-Automobile-Service-Center-Analytics/main/data/Automobile_Service_Center_Cleaned.csv) |
| Power BI project presentation | [Download PPTX](Automobile_Service_Center_Professional_Redesign.pptx?raw=true) |
| Python backend | [View source code](app.py) |

### Explore the dataset online

1. Download the cleaned CSV above (use your browser's Save As option if it displays as text).
2. Open the live AutoPulse dashboard.
3. Select **Upload service data** and choose the downloaded CSV.
4. Explore the KPIs, filters, charts and Data Explorer. The included dataset also loads automatically.

Upload only non-sensitive practice data. The application is a portfolio demonstration, not a production customer-data system.

---

## Business Objectives

- Monitor service volumes, completion status and operational workload.
- Compare demand by vehicle type, brand and service category.
- Analyse recorded service value, estimated expenses and profitability.
- Explore customer ratings and payment preferences.
- Support workshop planning, procurement and service-quality decisions.

## Data Preparation & Methodology

**Excel → Power Query → Data enrichment → DAX measures → Power BI → Web analytics**

The preparation workflow includes duplicate removal, missing-value handling, data type conversion, category standardization and financial enrichment. The cleaned data contains service identifiers, vehicle categories, dates, payment modes, job statuses and analytical financial fields. Public dataset identifiers have been redacted or replaced.

### DAX measure examples

Illustrative formulas (replace `Services` with the actual model table name):

```dax
Total Services = DISTINCTCOUNT(Services[Service ID])
Total Revenue = SUM(Services[Total Revenue])
Total Expenses = SUM(Services[Total Expenses])
Net Profit = [Total Revenue] - [Total Expenses]
Profit Margin = DIVIDE([Net Profit], [Total Revenue])
```

Format Profit Margin as a percentage. These measures describe recorded service value and estimated profit, not audited cash receipts.

---

## Power BI Dashboard Showcase

The following five images are cropped photographs of the original Power BI report. They show the selected report views and may contain filtered or rounded figures.

### 01 — Executive Overview

![Executive overview](images/executive-overview.jpg)

Tracks total revenue, service volume, completed and pending jobs, vehicle categories and the near-even mix of repair and general services.

### 02 — Servicing Operations & Status

![Service operations](images/service-operations.jpg)

Compares job status by vehicle type to support workload monitoring and cancellation analysis. The displayed example uses the Cancelled status filter.

### 03 — Revenue & Performance

![Revenue performance](images/revenue-performance.jpg)

Reviews recorded service value, estimated net profit and monthly financial trends across 2024–2026.

### 04 — Vehicle & Customer Insights

![Vehicle and customer insights](images/vehicle-customer.jpg)

Examines vehicle brand demand and customer rating distribution. The displayed Commercial vehicle view reports an average rating of 4.1.

### 05 — Payment & Expense Analysis

![Payment and expense analysis](images/payment-expenses.jpg)

Compares card, UPI and cash payments, estimated profit margin and cost composition. Spare parts form the largest displayed expense category.

---

## Full-Dataset Executive Summary

The web application calculates these baseline metrics from the included cleaned dataset without report filters.

| KPI | Value |
|---|---:|
| Service records | 19,669 |
| Recorded service value | ₹31.49 Cr |
| Estimated expenses | ₹20.94 Cr |
| Estimated net profit | ₹10.55 Cr |
| Estimated profit margin | 33.52% |
| Average synthetic customer rating | 4.06 / 5 |

The Power BI presentation shows a different displayed scope: ₹17.40 Cr recorded revenue, ₹11.47 Cr expenses and ₹5.93 Cr estimated profit. These should not be compared directly with unfiltered website totals without reconciling filters and measures.

## Business Recommendations

- Review pending and cancelled jobs to understand workshop workload and delays.
- Allocate resources across both general and repair services.
- Monitor spare-parts purchasing and reconcile expense measures before making financial decisions.
- Use rating distributions to identify service-quality questions for further investigation.

## Full-Stack Website

AutoPulse provides six analytical sections, an animated car and service bay, workshop tool illustrations, interactive charts, dataset upload, filtering, search, pagination and CSV export.

| Layer | Tools |
|---|---|
| Primary BI analysis | Microsoft Excel, Power Query, DAX, Power BI |
| Backend | Python, Flask, Pandas |
| Frontend | HTML5, CSS3, JavaScript |
| Visualization | Chart.js |
| Hosting | Render |
| Version control | GitHub |

```text
Browser (HTML / CSS / JavaScript)
        ↓ HTTP requests
Flask API → Pandas filtering and aggregation → Cleaned CSV
        ↓ JSON responses
Interactive charts, KPIs and data explorer
```

## Repository Structure

```text
AutoPulse-Automobile-Service-Center-Analytics/
├── app.py
├── requirements.txt
├── render.yaml
├── Procfile
├── START_AUTOPULSE.bat
├── README.md
├── Automobile_Service_Center_Professional_Redesign.pptx
├── data/
│   ├── Automobile_Service_Center_Cleaned.csv
│   └── dataset_profile.json
├── templates/index.html
├── static/
│   ├── css/style.css
│   ├── js/app.js
│   └── img/workshop.svg
└── images/                 # README previews
```

## Run Locally

Clone or download the repository, open the project root in VS Code, and run:

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000` in your browser. Alternatively, use the included Windows launcher. External chart and font libraries require internet access.

## Data Disclosure & Limitations

Expense, rating, duration and location fields include synthetic educational data. Recorded service value includes all job statuses and is not verified collected revenue. Financial estimates are not audited results. Some original dashboard measures and currency labels require reconciliation. Uploaded datasets are processed on the server; use only non-sensitive practice files.

## Conclusion

AutoPulse demonstrates a complete business intelligence workflow, from data preparation and DAX calculations to interactive Power BI reporting and full-stack analytics deployment. It showcases operational analysis, financial interpretation, dashboard development and visual storytelling for a data analytics portfolio.

---

**AutoPulse | Power BI Data Analytics & Business Intelligence Portfolio Project**

# AutoPulse — Automobile Service Center Intelligence & Analytics

**Turning automotive service data into business intelligence.**

An animated workshop-themed analytics application extending a five-page Power BI portfolio project into a full-stack website.

## Project at a glance

| Metric | Full cleaned dataset |
|---|---:|
| Initial records (reported) | 50,000 |
| Cleaned records | 19,669 |
| Columns | 22 |
| Recorded service value | ₹31.49 crore |
| Estimated expenses | ₹20.94 crore |
| Estimated net profit | ₹10.55 crore |
| Estimated margin | 33.52% |

## Features

Executive overview, service operations, revenue analysis, vehicle and customer insights, payment and expense analytics, searchable data explorer, interactive filters, CSV/Excel upload and filtered export. The workshop design includes an animated car, tools and service bay illustration.

## Technology stack

Python • Flask • Pandas • HTML • CSS • JavaScript • Chart.js. Original analysis: Excel, Power Query, DAX and Power BI.

## Run locally

```bash
python -m venv .venv
```

On Windows activate with `.venv\Scripts\activate`, then:

```bash
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000. Internet access is needed for external chart and font assets.

## Dataset

[Download the included cleaned practice dataset](data/Automobile_Service_Center_Cleaned.csv). Customer names and vehicle registration numbers are redacted, and service IDs are replaced with sequential identifiers. The original workbook is intentionally excluded. Financial totals are recorded service values across all statuses, not verified receipts. Expenses, profit, ratings, duration and locations include synthetic educational fields.

Upload only non-sensitive practice data. Uploads are processed on the server, redacted in the named identifier fields and held in a bounded in-memory cache per browser session. They become unavailable after 30 minutes, eviction or server restart. Other text fields are not automatically anonymized. This is a demonstration application, not a production system for customer data.

## Deploy

Upload the project contents to a GitHub repository, then deploy as a Python web service using the included `render.yaml` or the commands below. GitHub Pages cannot run Flask.

- Build: `pip install -r requirements.txt`
- Start: `gunicorn --workers 1 --threads 2 app:app`

Use a single worker for the temporary in-memory upload cache. The live URL will be provided by the hosting service after successful deployment.

## Power BI project presentation

[Download the 16-slide Automobile Service Center Analytics presentation](Automobile_Service_Center_Professional_Redesign.pptx)

The presentation reflects the displayed Power BI report views, including filtered and rounded figures. The web application calculates its own metrics from the selected dataset and filters; the totals may differ.

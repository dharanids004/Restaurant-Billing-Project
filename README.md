
# Restaurant Billing Software (Complete Package)

This project contains a Restaurant Billing System with both a **Streamlit web UI** (`ui/main_ui.py`) and a **Tkinter desktop fallback** (`app.py`).
It uses SQLite for storage and provides export/report functionality.

## Folder structure
```
restaurant_billing/
├── app.py
├── db/
│   └── restaurant.db
├── data/
│   ├── menu.csv
│   ├── sample_bills.json
│   └── sales_report.csv
├── ui/
│   └── main_ui.py
├── utils/
│   ├── calculator.py
│   └── db_utils.py
└── README.md
```

## Quick start (Streamlit UI)
1. Create & activate venv (recommended)
   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\activate
   # macOS/Linux: source .venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install streamlit pandas fpdf
   ```
3. Run Streamlit UI:
   ```bash
   streamlit run ui/main_ui.py
   ```
4. Open the browser to the printed `localhost` address (usually http://localhost:8501)

## Notes
- The Streamlit UI supports a 4-step wizard (Mode → Items → GST/Discount → Payment & Save)
- Saved bills are stored in `db/restaurant.db` and individual JSON exports go to `exports/`
- You can run `python app.py` to try the Tkinter GUI sample instead.


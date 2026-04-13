# Smart Expense Tracker (Python Version)

A complete, production-ready Python expense tracking system with:

✅ FastAPI backend with SQLite database  
✅ Streamlit interactive frontend  
✅ CSV upload + manual entry  
✅ Rule-based auto-categorization  
✅ Financial summary & visualizations  
✅ Clean modular code architecture  

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Terminal 1: Start backend
cd backend && python app.py

# Terminal 2: Start frontend  
streamlit run frontend/app.py
```

Visit `http://localhost:8501` to use the app.

## Features

- **Add Transactions**: Manual entry via form
- **Upload CSV**: Bulk import with validation
- **Auto Categorization**: 12 smart categories
- **Financial Summary**: Income, expenses, balance
- **Visualizations**: Pie & bar charts
- **Category Breakdown**: Detailed spending analysis

## API Endpoints

- `POST /transaction` - Add transaction
- `POST /upload` - Upload CSV
- `GET /transactions` - List all
- `GET /summary` - Financial summary

## Sample Data

Use `data/sample-transactions.csv` to test the upload feature.

See [README.md](README.md) for detailed documentation.

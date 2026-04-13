# Smart Expense Categorization and Personal Finance Insight Platform

A Python-based full-stack application to track expenses, auto-categorize transactions, and visualize spending patterns.

## Tech Stack

- **Backend**: FastAPI (Python)
- **Frontend**: Streamlit (Python)
- **Database**: SQLite
- **Visualization**: Plotly

## Features

1. **Manual Transaction Entry**
   - Add transactions via a simple form
   - Fields: date, description, amount, type (credit/debit)

2. **CSV Upload**
   - Bulk upload transactions from CSV files
   - Automatic validation and categorization

3. **Transaction Categorization**
   - Rule-based keyword matching
   - 12 predefined categories
   - Smart fallback to "Other" for unmatched transactions

4. **Financial Summary**
   - Total income tracking
   - Total expenses tracking
   - Net balance calculation

5. **Visualizations**
   - Pie chart for category distribution
   - Bar chart for category totals
   - Transaction table with filtering

6. **Categories Supported**
   - Salary/Income
   - Investments/Interest
   - Rent
   - Food
   - Travel
   - Shopping
   - Bills & Utilities
   - Entertainment
   - Healthcare
   - Insurance
   - Savings/Transfers
   - Other

## Project Structure

```
python-expense-tracker/
├── backend/
│   ├── app.py                 # FastAPI application
│   ├── models.py              # SQLAlchemy models & DB setup
│   ├── categorizer.py         # Categorization logic
│   └── expenses.db            # SQLite database (auto-created)
├── frontend/
│   └── app.py                 # Streamlit UI
├── data/
│   └── sample-transactions.csv # Sample CSV for testing
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## Installation

### 1. Clone/Download Project
```bash
cd python-expense-tracker
```

### 2. Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate
# On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

## Running the Application

### Terminal 1: Start Backend API
```bash
# Make sure you're in the python-expense-tracker folder
cd backend
python app.py
```

The backend will start on `http://localhost:8000`

API endpoints:
- `POST /transaction` - Add manual transaction
- `POST /upload` - Upload CSV file
- `GET /transactions` - Fetch all transactions
- `GET /summary` - Get financial summary
- `GET /health` - Health check

### Terminal 2: Start Streamlit Frontend
```bash
# In a new terminal, make sure you're in the python-expense-tracker folder
streamlit run frontend/app.py
```

The frontend will open at `http://localhost:8501` in your browser.

## How to Use

### Manual Transaction Entry
1. Go to the "Manual Entry" tab
2. Fill in the date, description, amount, and transaction type
3. Click "Add Transaction"
4. The app will automatically categorize based on keywords

### CSV Upload
1. Use the provided `data/sample-transactions.csv` as a template
2. Prepare your CSV with columns: `date`, `description`, `amount`, `type`
3. Go to the "CSV Upload" tab
4. Upload your CSV file
5. Click "Upload CSV"

### View Summary
- Summary cards show total income, expenses, and net balance
- Pie chart shows spending distribution by category
- Bar chart shows category totals
- Full transaction table shows all records

## CSV Format

Your CSV file must have these columns:

```
date,description,amount,type
2026-03-01,Salary,85000,credit
2026-03-02,Rent,22000,debit
2026-03-03,Food,550,debit
```

- **date**: ISO format (YYYY-MM-DD)
- **description**: Text describing the transaction
- **amount**: Positive number (decimal allowed)
- **type**: Either "credit" or "debit"

## Categorization Rules

The app uses keyword matching to automatically categorize transactions:

- **Salary/Income**: salary, bonus, wage, income
- **Investments/Interest**: interest, dividend, investment, return
- **Rent**: rent, landlord, lease
- **Food**: swiggy, zomato, dominos, starbucks, grocery, restaurant, cafe, pizza, burger
- **Travel**: uber, ola, cab, metro, bus, taxi, flight, train, petrol, fuel
- **Shopping**: amazon, flipkart, mall, store, purchase, shop
- **Bills & Utilities**: electricity, water, mobile, internet, phone, bill, utility, recharge
- **Entertainment**: netflix, spotify, prime, movie, cinema, game, music
- **Healthcare**: pharmacy, hospital, clinic, doctor, medical, medicine
- **Insurance**: insurance, lic, policy, premium
- **Savings/Transfers**: transfer, savings, deposit, upi
- **Other**: Default for unmatched keywords

## Example Workflow

1. **Start both servers** (backend and frontend in separate terminals)
2. **Add some transactions manually**:
   - Date: 2026-03-20, Description: "Uber ride", Amount: 240, Type: Debit
   - Date: 2026-03-20, Description: "Salary", Amount: 85000, Type: Credit

3. **Or upload the sample CSV**:
   - Click "CSV Upload" tab
   - Upload `data/sample-transactions.csv`

4. **View the dashboard**:
   - See summary metrics
   - Check spending distribution in pie chart
   - Review all transactions in the table

## Troubleshooting

### Backend won't start
- Make sure port 8000 is free
- Check that all dependencies are installed: `pip install -r requirements.txt`
- Ensure you're in the backend folder when running `python app.py`

### Streamlit won't connect to backend
- Make sure both servers are running
- Check that backend is on localhost:8000
- Look for error messages in the browser

### CSV upload fails
- Ensure columns are exactly: date, description, amount, type
- Check that dates are in YYYY-MM-DD format
- Verify amounts are valid numbers

## API Documentation

When backend is running, visit `http://localhost:8000/docs` for interactive API docs.

## Future Enhancements

- Date range filtering
- Monthly trends
- Export to PDF/Excel
- Budget goals
- Recurring transaction templates
- Multi-user support
- Dark mode for Streamlit

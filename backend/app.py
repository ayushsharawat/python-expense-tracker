"""FastAPI backend for expense tracking."""

import io
import traceback
from datetime import datetime
from typing import List

import pandas as pd
from fastapi import FastAPI, File, UploadFile, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from models import Transaction, init_db, get_db
from categorizer import categorize_transaction, clean_description

# Initialize FastAPI app
app = FastAPI(title="Expense Tracker API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database
init_db()


# Pydantic models for request/response
class TransactionCreate(BaseModel):
    """Schema for creating a transaction."""
    date: str
    description: str
    amount: float
    type: str  # "credit" or "debit"


class TransactionResponse(BaseModel):
    """Schema for transaction response."""
    id: int
    date: str
    description: str
    amount: float
    type: str = Field(alias="transaction_type")
    category: str
    
    class Config:
        from_attributes = True
        populate_by_name = True


class SummaryResponse(BaseModel):
    """Schema for financial summary."""
    total_income: float
    total_expenses: float
    category_breakdown: List[dict]


def validate_and_normalize_transaction(data: dict) -> dict:
    """Validate and normalize transaction data."""
    try:
        # Validate required fields
        if not all(k in data for k in ["date", "description", "amount", "type"]):
            raise ValueError("Missing required fields")
        
        # Validate amount
        amount = float(data["amount"])
        if amount <= 0:
            raise ValueError("Amount must be greater than 0")
        
        # Validate type
        if data["type"].lower() not in ["credit", "debit"]:
            raise ValueError("Type must be 'credit' or 'debit'")
        
        # Parse date
        try:
            datetime.strptime(data["date"], "%Y-%m-%d")
        except ValueError:
            raise ValueError("Date must be in YYYY-MM-DD format")
        
        return {
            "date": data["date"],
            "description": str(data["description"]).strip(),
            "amount": amount,
            "type": data["type"].lower(),
        }
    except Exception as e:
        raise ValueError(f"Validation error: {str(e)}")


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "ok"}


@app.post("/transaction", response_model=TransactionResponse)
def add_transaction(payload: TransactionCreate, db: Session = Depends(get_db)):
    """Add a manual transaction."""
    try:
        print(f"[POST /transaction] Received: {payload.dict()}")
        
        # Validate and normalize
        data = validate_and_normalize_transaction(payload.dict())
        
        # Categorize
        category = categorize_transaction(data["description"])
        cleaned = clean_description(data["description"])
        
        # Create transaction
        transaction = Transaction(
            date=data["date"],
            description=data["description"],
            cleaned_description=cleaned,
            amount=data["amount"],
            transaction_type=data["type"],
            category=category,
        )
        
        db.add(transaction)
        db.commit()
        db.refresh(transaction)
        
        print(f"[POST /transaction] Saved transaction ID: {transaction.id}")
        return transaction
        
    except ValueError as e:
        print(f"[POST /transaction] Validation failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print(f"[POST /transaction] Error: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail="Failed to add transaction")


@app.post("/upload")
def upload_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Upload transactions via CSV file."""
    try:
        print("[POST /upload] Received CSV file")
        
        # Read CSV
        contents = file.file.read()
        df = pd.read_csv(io.BytesIO(contents))
        # Normalize headers so uploads work with mixed casing/spaces.
        df.columns = [str(col).strip().lower() for col in df.columns]
        
        print(f"[POST /upload] Parsed {len(df)} rows")
        
        # Validate columns
        required_cols = {"date", "description", "amount", "type"}
        if not required_cols.issubset(df.columns):
            raise ValueError(f"CSV must contain columns: {required_cols}")
        
        # Keep only required columns and normalize string-like values.
        df = df[["date", "description", "amount", "type"]].copy()
        df["date"] = df["date"].astype(str).str.strip()
        df["description"] = df["description"].astype(str).str.strip()
        df["type"] = df["type"].astype(str).str.strip().str.lower()
        
        # Process rows
        saved_count = 0
        skipped_count = 0
        for _, row in df.iterrows():
            try:
                # Normalize
                data = validate_and_normalize_transaction(row.to_dict())
                
                # Categorize
                category = categorize_transaction(data["description"])
                cleaned = clean_description(data["description"])
                
                # Create transaction
                transaction = Transaction(
                    date=data["date"],
                    description=data["description"],
                    cleaned_description=cleaned,
                    amount=data["amount"],
                    transaction_type=data["type"],
                    category=category,
                )
                
                db.add(transaction)
                saved_count += 1
                
            except ValueError as e:
                print(f"[POST /upload] Skipping invalid row: {str(e)}")
                skipped_count += 1
                continue
        
        if saved_count == 0:
            raise ValueError("No valid records found in CSV")
        
        db.commit()
        print(f"[POST /upload] Saved {saved_count} transactions, skipped {skipped_count}")
        
        return {
            "message": "Transactions uploaded successfully",
            "count": saved_count,
            "skipped": skipped_count,
        }
        
    except Exception as e:
        print(f"[POST /upload] Error: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@app.get("/transactions", response_model=List[TransactionResponse])
def get_transactions(db: Session = Depends(get_db)):
    """Fetch all transactions."""
    try:
        transactions = db.query(Transaction).order_by(Transaction.date.desc()).all()
        return transactions
    except Exception as e:
        print(f"[GET /transactions] Error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch transactions")


@app.delete("/transactions")
def clear_transactions(db: Session = Depends(get_db)):
    """Delete all transactions."""
    try:
        deleted_count = db.query(Transaction).delete(synchronize_session=False)
        db.commit()
        print(f"[DELETE /transactions] Deleted {deleted_count} transactions")
        return {"message": "All transactions removed", "deleted": deleted_count}
    except Exception as e:
        db.rollback()
        print(f"[DELETE /transactions] Error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to delete transactions")


@app.get("/summary", response_model=SummaryResponse)
def get_summary(db: Session = Depends(get_db)):
    """Get financial summary."""
    try:
        transactions = db.query(Transaction).all()
        
        total_income = sum(t.amount for t in transactions if t.transaction_type == "credit")
        total_expenses = sum(t.amount for t in transactions if t.transaction_type == "debit")
        
        # Category breakdown
        category_totals = {}
        for t in transactions:
            if t.category not in category_totals:
                category_totals[t.category] = {"total": 0, "count": 0}
            category_totals[t.category]["total"] += t.amount
            category_totals[t.category]["count"] += 1
        
        category_breakdown = [
            {"category": cat, "total": data["total"], "count": data["count"]}
            for cat, data in sorted(category_totals.items(), key=lambda x: x[1]["total"], reverse=True)
        ]
        
        return SummaryResponse(
            total_income=total_income,
            total_expenses=total_expenses,
            category_breakdown=category_breakdown,
        )
        
    except Exception as e:
        print(f"[GET /summary] Error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch summary")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

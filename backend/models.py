"""Database models for expense tracking."""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()
DATABASE_URL = "sqlite:///./expenses.db"


class Transaction(Base):
    """Transaction model for storing expense/income records."""
    
    __tablename__ = "transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    date = Column(String, index=True)  # ISO format: YYYY-MM-DD
    description = Column(String, index=True)
    cleaned_description = Column(String)
    amount = Column(Float)
    transaction_type = Column(String)  # "credit" or "debit"
    category = Column(String, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """Convert model to dictionary."""
        return {
            "id": self.id,
            "date": self.date,
            "description": self.description,
            "amount": self.amount,
            "type": self.transaction_type,
            "category": self.category,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


# Database setup
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """Initialize database tables."""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

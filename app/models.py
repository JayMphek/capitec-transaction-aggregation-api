"""
SQLAlchemy ORM models for the database
"""
from sqlalchemy import Column, String, Numeric, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime
from decimal import Decimal
from enum import Enum

from app.db import Base


class TransactionCategory(str, Enum):
    """Transaction category enumeration"""
    GROCERIES = "Groceries"
    TRANSPORT = "Transport"
    ENTERTAINMENT = "Entertainment"
    UTILITIES = "Utilities"
    HEALTHCARE = "Healthcare"
    SHOPPING = "Shopping"
    DINING = "Dining"
    TRANSFER = "Transfer"
    SALARY = "Salary"
    INVESTMENT = "Investment"
    OTHER = "Other"


class TransactionType(str, Enum):
    """Transaction type enumeration"""
    DEBIT = "debit"
    CREDIT = "credit"


class DataSource(str, Enum):
    """Data source enumeration"""
    BANK_ACCOUNT = "bank_account"
    CREDIT_CARD = "credit_card"
    MOBILE_WALLET = "mobile_wallet"


class User(Base):
    """User model for authentication"""
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationship to transactions
    transactions = relationship("Transaction", back_populates="user", cascade="all, delete-orphan")


class Transaction(Base):
    """Transaction model"""
    __tablename__ = "transactions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    txn_id = Column(String(50), unique=True, index=True, nullable=False)  # External transaction ID
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    amount = Column(Numeric(12, 2), nullable=False)
    type = Column(SQLEnum(TransactionType), nullable=False)
    category = Column(SQLEnum(TransactionCategory), nullable=False)
    description = Column(String(500), nullable=False)
    merchant = Column(String(255), nullable=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    source = Column(SQLEnum(DataSource), nullable=False)
    balance_after = Column(Numeric(12, 2), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationship to user
    user = relationship("User", back_populates="transactions")

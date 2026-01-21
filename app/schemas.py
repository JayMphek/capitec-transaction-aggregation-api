"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from app.models import TransactionCategory, TransactionType, DataSource


# ============================================================================
# Authentication Schemas
# ============================================================================

class UserCreate(BaseModel):
    """Schema for user registration"""
    email: EmailStr
    password: str = Field(..., min_length=8, description="Password must be at least 8 characters")


class UserResponse(BaseModel):
    """Schema for user response"""
    id: UUID
    email: str
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    """Schema for JWT token response"""
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Schema for token data"""
    user_id: Optional[UUID] = None


# ============================================================================
# Transaction Schemas
# ============================================================================

class TransactionBase(BaseModel):
    """Base transaction schema"""
    txn_id: str = Field(..., description="External transaction ID")
    amount: Decimal = Field(..., gt=0, description="Transaction amount")
    type: TransactionType
    category: TransactionCategory
    description: str = Field(..., max_length=500)
    merchant: Optional[str] = Field(None, max_length=255)
    timestamp: datetime
    source: DataSource
    balance_after: Optional[Decimal] = None


class TransactionCreate(TransactionBase):
    """Schema for creating a transaction"""
    pass


class TransactionUpdate(BaseModel):
    """Schema for updating a transaction"""
    amount: Optional[Decimal] = Field(None, gt=0)
    category: Optional[TransactionCategory] = None
    description: Optional[str] = Field(None, max_length=500)
    merchant: Optional[str] = Field(None, max_length=255)
    balance_after: Optional[Decimal] = None


class Transaction(TransactionBase):
    """Schema for transaction response"""
    id: UUID
    user_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True


# ============================================================================
# Summary Schemas
# ============================================================================

class TransactionSummary(BaseModel):
    """Schema for transaction summary"""
    total_transactions: int
    total_credits: Decimal
    total_debits: Decimal
    net_amount: Decimal
    categories: dict

    class Config:
        json_encoders = {
            Decimal: lambda v: float(v)
        }


class CategoryBreakdown(BaseModel):
    """Schema for category breakdown"""
    category: TransactionCategory
    total_amount: Decimal
    transaction_count: int
    percentage: float

    class Config:
        json_encoders = {
            Decimal: lambda v: float(v)
        }


class MonthlyTrend(BaseModel):
    """Schema for monthly trend"""
    month: str
    year: int
    total_credits: Decimal
    total_debits: Decimal
    net_amount: Decimal
    transaction_count: int

    class Config:
        json_encoders = {
            Decimal: lambda v: float(v)
        }

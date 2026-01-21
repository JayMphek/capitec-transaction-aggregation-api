"""
CRUD operations for database models
"""
from typing import List, Optional
from datetime import datetime
from decimal import Decimal
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from uuid import UUID

from app import models, schemas
from app.models import TransactionType, TransactionCategory, DataSource


# ============================================================================
# User CRUD
# ============================================================================

def create_user(db: Session, user: schemas.UserCreate) -> models.User:
    """Create a new user"""
    from app.auth import get_password_hash
    
    db_user = models.User(
        email=user.email,
        hashed_password=get_password_hash(user.password)
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_user(db: Session, user_id: UUID) -> Optional[models.User]:
    """Get a user by ID"""
    return db.query(models.User).filter(models.User.id == user_id).first()


# ============================================================================
# Transaction CRUD
# ============================================================================

def create_transaction(
    db: Session,
    transaction: schemas.TransactionCreate,
    user_id: UUID
) -> models.Transaction:
    """Create a new transaction"""
    db_transaction = models.Transaction(
        txn_id=transaction.txn_id,
        user_id=user_id,
        amount=transaction.amount,
        type=transaction.type,
        category=transaction.category,
        description=transaction.description,
        merchant=transaction.merchant,
        timestamp=transaction.timestamp,
        source=transaction.source,
        balance_after=transaction.balance_after
    )
    db.add(db_transaction)
    db.commit()
    db.refresh(db_transaction)
    return db_transaction


def get_transactions(
    db: Session,
    user_id: UUID,
    category: Optional[TransactionCategory] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    min_amount: Optional[Decimal] = None,
    max_amount: Optional[Decimal] = None,
    limit: int = 100,
    offset: int = 0
) -> List[models.Transaction]:
    """Get transactions with filtering"""
    query = db.query(models.Transaction).filter(models.Transaction.user_id == user_id)
    
    if category:
        query = query.filter(models.Transaction.category == category)
    
    if start_date:
        query = query.filter(models.Transaction.timestamp >= start_date)
    
    if end_date:
        query = query.filter(models.Transaction.timestamp <= end_date)
    
    if min_amount:
        query = query.filter(models.Transaction.amount >= min_amount)
    
    if max_amount:
        query = query.filter(models.Transaction.amount <= max_amount)
    
    query = query.order_by(models.Transaction.timestamp.desc())
    
    return query.offset(offset).limit(limit).all()


def get_transaction(db: Session, transaction_id: UUID, user_id: UUID) -> Optional[models.Transaction]:
    """Get a specific transaction by ID (scoped to user)"""
    return db.query(models.Transaction).filter(
        and_(
            models.Transaction.id == transaction_id,
            models.Transaction.user_id == user_id
        )
    ).first()


def get_transaction_summary(
    db: Session,
    user_id: UUID,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None
) -> schemas.TransactionSummary:
    """Get transaction summary for a user"""
    query = db.query(models.Transaction).filter(models.Transaction.user_id == user_id)
    
    if start_date:
        query = query.filter(models.Transaction.timestamp >= start_date)
    
    if end_date:
        query = query.filter(models.Transaction.timestamp <= end_date)
    
    transactions = query.all()
    
    total_credits = sum(
        t.amount for t in transactions if t.type == TransactionType.CREDIT
    )
    total_debits = sum(
        t.amount for t in transactions if t.type == TransactionType.DEBIT
    )
    
    # Category breakdown (only for debits)
    categories = {}
    for txn in transactions:
        if txn.type == TransactionType.DEBIT:
            cat = txn.category.value
            if cat not in categories:
                categories[cat] = {"amount": Decimal(0), "count": 0}
            categories[cat]["amount"] += txn.amount
            categories[cat]["count"] += 1
    
    return schemas.TransactionSummary(
        total_transactions=len(transactions),
        total_credits=total_credits,
        total_debits=total_debits,
        net_amount=total_credits - total_debits,
        categories=categories
    )


def get_category_breakdown(
    db: Session,
    user_id: UUID,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None
) -> List[schemas.CategoryBreakdown]:
    """Get spending breakdown by category"""
    query = db.query(models.Transaction).filter(
        and_(
            models.Transaction.user_id == user_id,
            models.Transaction.type == TransactionType.DEBIT
        )
    )
    
    if start_date:
        query = query.filter(models.Transaction.timestamp >= start_date)
    
    if end_date:
        query = query.filter(models.Transaction.timestamp <= end_date)
    
    transactions = query.all()
    total_spent = sum(t.amount for t in transactions)
    
    category_data = {}
    for txn in transactions:
        cat = txn.category
        if cat not in category_data:
            category_data[cat] = {"amount": Decimal(0), "count": 0}
        category_data[cat]["amount"] += txn.amount
        category_data[cat]["count"] += 1
    
    breakdown = []
    for category, data in category_data.items():
        percentage = (float(data["amount"]) / float(total_spent) * 100) if total_spent > 0 else 0
        breakdown.append(schemas.CategoryBreakdown(
            category=category,
            total_amount=data["amount"],
            transaction_count=data["count"],
            percentage=round(percentage, 2)
        ))
    
    return sorted(breakdown, key=lambda x: x.total_amount, reverse=True)


def get_monthly_trends(
    db: Session,
    user_id: UUID,
    months: int = 6
) -> List[schemas.MonthlyTrend]:
    """Get monthly spending trends"""
    from datetime import timedelta
    
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=months * 30)
    
    query = db.query(models.Transaction).filter(
        and_(
            models.Transaction.user_id == user_id,
            models.Transaction.timestamp >= start_date,
            models.Transaction.timestamp <= end_date
        )
    )
    
    transactions = query.all()
    
    monthly_data = {}
    for txn in transactions:
        key = (txn.timestamp.year, txn.timestamp.month)
        if key not in monthly_data:
            monthly_data[key] = {
                "credits": Decimal(0),
                "debits": Decimal(0),
                "count": 0
            }
        
        if txn.type == TransactionType.CREDIT:
            monthly_data[key]["credits"] += txn.amount
        else:
            monthly_data[key]["debits"] += txn.amount
        monthly_data[key]["count"] += 1
    
    trends = []
    for (year, month), data in sorted(monthly_data.items()):
        month_name = datetime(year, month, 1).strftime("%B")
        trends.append(schemas.MonthlyTrend(
            month=month_name,
            year=year,
            total_credits=data["credits"],
            total_debits=data["debits"],
            net_amount=data["credits"] - data["debits"],
            transaction_count=data["count"]
        ))
    
    return trends

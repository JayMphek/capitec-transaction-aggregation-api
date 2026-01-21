"""
FastAPI main application
"""
from fastapi import FastAPI, HTTPException, Query, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from typing import List, Optional
from decimal import Decimal
from sqlalchemy.orm import Session
import logging
import os

from app.db import get_db
from app import models, schemas, crud, auth
from app.models import TransactionCategory

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============================================================================
# API SETUP
# ============================================================================

app = FastAPI(
    title="Capitec Transaction Aggregation API",
    description="Production-grade API for aggregating and analyzing customer transactions",
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# AUTHENTICATION ENDPOINTS
# ============================================================================

@app.post("/auth/register", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user: schemas.UserCreate,
    db: Session = Depends(get_db)
):
    """
    Register a new user
    
    - **email**: User email address
    - **password**: Password (minimum 8 characters)
    """
    # Check if user already exists
    db_user = auth.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    new_user = crud.create_user(db=db, user=user)
    logger.info(f"New user registered: {new_user.email}")
    return new_user


@app.post("/auth/token", response_model=schemas.Token)
async def login(
    email: str,
    password: str,
    db: Session = Depends(get_db)
):
    """
    Login and get access token
    
    - **email**: User email
    - **password**: User password
    
    Returns a JWT access token for authenticated requests
    """
    user = auth.authenticate_user(db, email, password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    from datetime import timedelta
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": str(user.id)}, expires_delta=access_token_expires
    )
    
    logger.info(f"User logged in: {user.email}")
    return {"access_token": access_token, "token_type": "bearer"}


# ============================================================================
# HEALTH CHECK
# ============================================================================

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "service": "Capitec Transaction Aggregation API",
        "status": "operational",
        "version": "2.0.0",
        "timestamp": datetime.now().isoformat()
    }


# ============================================================================
# TRANSACTION ENDPOINTS (PROTECTED)
# ============================================================================

@app.get("/api/v1/transactions", response_model=List[schemas.Transaction])
async def get_transactions(
    category: Optional[TransactionCategory] = Query(None, description="Transaction category"),
    start_date: Optional[datetime] = Query(None, description="Start date (ISO format)"),
    end_date: Optional[datetime] = Query(None, description="End date (ISO format)"),
    min_amount: Optional[float] = Query(None, description="Minimum amount"),
    max_amount: Optional[float] = Query(None, description="Maximum amount"),
    limit: int = Query(100, ge=1, le=1000, description="Results limit"),
    offset: int = Query(0, ge=0, description="Results offset"),
    current_user: models.User = Depends(auth.get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Retrieve transactions for the authenticated user with optional filtering
    
    - **category**: Filter by transaction category
    - **start_date**: Filter transactions after this date
    - **end_date**: Filter transactions before this date
    - **min_amount**: Minimum transaction amount
    - **max_amount**: Maximum transaction amount
    - **limit**: Maximum number of results
    - **offset**: Number of results to skip
    """
    try:
        min_amount_decimal = Decimal(str(min_amount)) if min_amount else None
        max_amount_decimal = Decimal(str(max_amount)) if max_amount else None
        
        transactions = crud.get_transactions(
            db=db,
            user_id=current_user.id,
            category=category,
            start_date=start_date,
            end_date=end_date,
            min_amount=min_amount_decimal,
            max_amount=max_amount_decimal,
            limit=limit,
            offset=offset
        )
        logger.info(f"Retrieved {len(transactions)} transactions for user {current_user.id}")
        return transactions
    except Exception as e:
        logger.error(f"Error retrieving transactions: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/transactions/{transaction_id}", response_model=schemas.Transaction)
async def get_transaction(
    transaction_id: str,
    current_user: models.User = Depends(auth.get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific transaction by ID (scoped to authenticated user)"""
    try:
        from uuid import UUID
        txn_uuid = UUID(transaction_id)
        transaction = crud.get_transaction(db=db, transaction_id=txn_uuid, user_id=current_user.id)
        
        if not transaction:
            raise HTTPException(status_code=404, detail="Transaction not found")
        
        return transaction
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid transaction ID format")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving transaction: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/summary", response_model=schemas.TransactionSummary)
async def get_summary(
    start_date: Optional[datetime] = Query(None, description="Start date (ISO format)"),
    end_date: Optional[datetime] = Query(None, description="End date (ISO format)"),
    current_user: models.User = Depends(auth.get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get transaction summary for the authenticated user
    
    Includes total credits, debits, net amount, and category breakdown
    """
    try:
        summary = crud.get_transaction_summary(
            db=db,
            user_id=current_user.id,
            start_date=start_date,
            end_date=end_date
        )
        logger.info(f"Generated summary for user {current_user.id}")
        return summary
    except Exception as e:
        logger.error(f"Error generating summary: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/categories", response_model=List[schemas.CategoryBreakdown])
async def get_category_breakdown(
    start_date: Optional[datetime] = Query(None, description="Start date (ISO format)"),
    end_date: Optional[datetime] = Query(None, description="End date (ISO format)"),
    current_user: models.User = Depends(auth.get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get spending breakdown by category for the authenticated user
    
    Shows amount spent, transaction count, and percentage for each category
    """
    try:
        breakdown = crud.get_category_breakdown(
            db=db,
            user_id=current_user.id,
            start_date=start_date,
            end_date=end_date
        )
        logger.info(f"Generated category breakdown for user {current_user.id}")
        return breakdown
    except Exception as e:
        logger.error(f"Error generating category breakdown: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/trends", response_model=List[schemas.MonthlyTrend])
async def get_monthly_trends(
    months: int = Query(6, ge=1, le=24, description="Number of months to analyze"),
    current_user: models.User = Depends(auth.get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get monthly spending trends for the authenticated user
    
    Shows credits, debits, and net amount for each month
    """
    try:
        trends = crud.get_monthly_trends(
            db=db,
            user_id=current_user.id,
            months=months
        )
        logger.info(f"Generated trends for user {current_user.id}")
        return trends
    except Exception as e:
        logger.error(f"Error generating trends: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

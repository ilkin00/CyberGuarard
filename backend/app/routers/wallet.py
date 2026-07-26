from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta
from app import models, auth
from app.schemas import WalletResponse, DepositRequest, SubscriptionRequest, TransactionResponse
from app.database import get_db

router = APIRouter(prefix="/api/wallet", tags=["wallet"])

@router.get("/balance", response_model=WalletResponse)
def get_balance(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    wallet = db.query(models.Wallet).filter(models.Wallet.user_id == current_user.id).first()
    if not wallet:
        raise HTTPException(status_code=404, detail="Cüzdan bulunamadı")
    return wallet

@router.post("/deposit")
def deposit(
    deposit: DepositRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    wallet = db.query(models.Wallet).filter(models.Wallet.user_id == current_user.id).first()
    if not wallet:
        raise HTTPException(status_code=404, detail="Cüzdan bulunamadı")
    
    transaction = models.Transaction(
        amount=deposit.amount,
        transaction_type="deposit",
        description=deposit.description or "Bakiye yükleme",
        status="completed",
        wallet_id=wallet.id
    )
    db.add(transaction)
    
    wallet.balance += deposit.amount
    db.commit()
    
    return {"message": f"{deposit.amount} TL başarıyla yüklendi", "new_balance": wallet.balance}

@router.post("/subscribe")
def subscribe(
    subscription: SubscriptionRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    wallet = db.query(models.Wallet).filter(models.Wallet.user_id == current_user.id).first()
    if not wallet:
        raise HTTPException(status_code=404, detail="Cüzdan bulunamadı")
    
    if wallet.balance < subscription.amount:
        raise HTTPException(status_code=400, detail="Yetersiz bakiye")
    
    wallet.balance -= subscription.amount
    
    current_user.is_subscribed = True
    current_user.subscription_end_date = datetime.now() + timedelta(days=30)
    
    transaction = models.Transaction(
        amount=subscription.amount,
        transaction_type="subscription",
        description=f"{subscription.plan_name} aboneliği",
        status="completed",
        wallet_id=wallet.id
    )
    db.add(transaction)
    db.commit()
    
    return {
        "message": f"{subscription.plan_name} aboneliği başarıyla satın alındı",
        "new_balance": wallet.balance,
        "subscription_end_date": current_user.subscription_end_date
    }

@router.get("/transactions", response_model=List[TransactionResponse])
def get_transactions(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    wallet = db.query(models.Wallet).filter(models.Wallet.user_id == current_user.id).first()
    if not wallet:
        raise HTTPException(status_code=404, detail="Cüzdan bulunamadı")
    
    return db.query(models.Transaction).filter(
        models.Transaction.wallet_id == wallet.id
    ).order_by(models.Transaction.created_at.desc()).all()

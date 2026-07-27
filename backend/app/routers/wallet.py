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

# ============================================
# 💳 ÖDEME CALLBACK (Payment Gateway'den)
# ============================================

@router.post("/payment/callback")
async def payment_callback(
    callback_data: dict,
    db: Session = Depends(get_db),
):
    """
    Payment Gateway'den gelen callback'i işle
    """
    try:
        transaction_id = callback_data.get("transaction_id")
        user_id = callback_data.get("user_id")
        amount = callback_data.get("amount")
        status = callback_data.get("status")
        event = callback_data.get("event")
        
        if not all([transaction_id, user_id, amount]):
            raise HTTPException(status_code=400, detail="Eksik veri")
        
        # Kullanıcı cüzdanını bul
        wallet = db.query(models.Wallet).filter(models.Wallet.user_id == user_id).first()
        if not wallet:
            raise HTTPException(status_code=404, detail="Cüzdan bulunamadı")
        
        if event == "payment.completed" and status == "completed":
            # Bakiyeyi artır
            wallet.balance += amount
            
            # İşlem kaydı
            transaction = models.Transaction(
                amount=amount,
                transaction_type="deposit",
                description=f"Ödeme ile bakiye yükleme - {transaction_id}",
                status="completed",
                wallet_id=wallet.id
            )
            db.add(transaction)
            db.commit()
            
            return {
                "status": "success",
                "message": "Bakiye başarıyla güncellendi",
                "new_balance": wallet.balance
            }
        
        elif event == "payment.refunded":
            # İade işlemi
            wallet.balance -= amount
            
            transaction = models.Transaction(
                amount=-amount,
                transaction_type="refund",
                description=f"İade - {transaction_id}",
                status="completed",
                wallet_id=wallet.id
            )
            db.add(transaction)
            db.commit()
            
            return {
                "status": "success",
                "message": "İade başarıyla işlendi",
                "new_balance": wallet.balance
            }
        
        return {"status": "ignored", "message": "İşlem işlenmedi"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app import models, auth
from app.database import get_db
import requests
import os

router = APIRouter(prefix="/api/payment", tags=["payment"])

# Payment Simulator URL
PAYMENT_SIMULATOR_URL = os.getenv("PAYMENT_SIMULATOR_URL", "http://payment-simulator:5001")
PAYMENT_API_KEY = os.getenv("PAYMENT_API_KEY", "cyberguard_payment_secret_key_2024")

# ============================================
# 📦 REQUEST MODELS
# ============================================

class DepositRequest(BaseModel):
    user_id: int
    amount: float
    card_number: str = "4111111111111111"
    card_holder: str = "Test User"
    expiry_month: int = 12
    expiry_year: int = 2025
    cvv: int = 123
    description: str = "Bakiye yükleme"


class SimpleDepositRequest(BaseModel):
    user_id: int
    amount: float


# ============================================
# 💰 ÖDEME İŞLEMLERİ
# ============================================

@router.post("/deposit")
async def deposit_via_payment(
    deposit_data: DepositRequest = Body(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Payment Simulator üzerinden bakiye yükleme
    """
    # Admin kontrolü
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    # Kullanıcı kontrolü
    user = db.query(models.User).filter(models.User.id == deposit_data.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı")
    
    # Payment Simulator'a istek gönder
    payment_data = {
        "user_id": deposit_data.user_id,
        "amount": deposit_data.amount,
        "currency": "TRY",
        "card_number": deposit_data.card_number,
        "card_holder": deposit_data.card_holder,
        "expiry_month": deposit_data.expiry_month,
        "expiry_year": deposit_data.expiry_year,
        "cvv": deposit_data.cvv,
        "description": deposit_data.description
    }
    
    try:
        response = requests.post(
            f"{PAYMENT_SIMULATOR_URL}/payment",
            json=payment_data,
            headers={
                "Content-Type": "application/json",
                "X-API-Key": PAYMENT_API_KEY
            },
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            
            if result.get("status") == "success":
                return {
                    "success": True,
                    "message": "Ödeme başarıyla tamamlandı",
                    "transaction_id": result.get("transaction_id"),
                    "amount": deposit_data.amount,
                    "user_id": deposit_data.user_id,
                    "payment_response": result
                }
            else:
                return {
                    "success": False,
                    "message": "Ödeme başarısız",
                    "payment_response": result
                }
        else:
            return {
                "success": False,
                "message": f"Payment Simulator hatası: {response.status_code}",
                "payment_response": response.text
            }
            
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=500, detail=f"Payment Simulator bağlantı hatası: {str(e)}")


@router.post("/deposit-simple")
async def deposit_simple(
    deposit_data: SimpleDepositRequest = Body(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Basit bakiye yükleme (Direkt cüzdana ekleme)
    """
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    wallet = db.query(models.Wallet).filter(models.Wallet.user_id == deposit_data.user_id).first()
    if not wallet:
        raise HTTPException(status_code=404, detail="Cüzdan bulunamadı")
    
    # Bakiyeyi artır
    wallet.balance += deposit_data.amount
    
    # İşlem kaydı
    transaction = models.Transaction(
        amount=deposit_data.amount,
        transaction_type="deposit",
        description=f"Admin tarafından manuel yükleme",
        status="completed",
        wallet_id=wallet.id
    )
    db.add(transaction)
    db.commit()
    
    return {
        "success": True,
        "message": f"{deposit_data.amount} TL başarıyla yüklendi",
        "user_id": deposit_data.user_id,
        "new_balance": wallet.balance
    }


@router.get("/test-payment")
async def test_payment(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Payment Simulator bağlantı testi
    """
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    try:
        response = requests.get(
            f"{PAYMENT_SIMULATOR_URL}/health",
            timeout=5
        )
        
        if response.status_code == 200:
            return {
                "status": "connected",
                "payment_simulator": response.json()
            }
        else:
            return {
                "status": "error",
                "message": f"Payment Simulator sağlık kontrolü başarısız: {response.status_code}"
            }
            
    except requests.exceptions.RequestException as e:
        return {
            "status": "error",
            "message": f"Payment Simulator bağlanamadı: {str(e)}"
        }

# ============================================
# 📞 CALLBACK (Payment Simulator'dan gelen)
# ============================================

@router.post("/callback")
async def payment_callback(
    callback_data: dict,
    db: Session = Depends(get_db),
):
    """
    Payment Simulator'dan gelen callback'i işle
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
            wallet.balance += amount
            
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

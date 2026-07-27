"""
Payment Gateway Simulator - Payonner Benzeri Ödeme Sistemi
CyberGuard Projesi için Demo Ödeme Simülatörü
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import json
import os
import uuid
import hashlib
import hmac
from functools import wraps

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

# Veritabanı (JSON dosyası)
DATA_FILE = "data/transactions.json"
os.makedirs("data", exist_ok=True)

# API Key (Payonner gibi)
API_KEY = "cyberguard_payment_secret_key_2024"
MERCHANT_ID = "CG_MERCHANT_001"

# ============================================
# 📁 VERİTABANI İŞLEMLERİ
# ============================================

def load_transactions():
    """İşlemleri JSON'dan yükle"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {"transactions": [], "total_volume": 0}

def save_transactions(data):
    """İşlemleri JSON'a kaydet"""
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2, default=str)

# ============================================
# 🔐 API KEY DOĞRULAMA
# ============================================

def require_api_key(f):
    """API Key kontrolü decorator'ı"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        api_key = request.headers.get('X-API-Key')
        if not api_key or api_key != API_KEY:
            return jsonify({
                "status": "error",
                "message": "Geçersiz API Key",
                "code": "INVALID_API_KEY"
            }), 401
        return f(*args, **kwargs)
    return decorated_function

# ============================================
# 💳 ÖDEME İŞLEMLERİ
# ============================================

@app.route("/", methods=["GET"])
def index():
    """Ana sayfa"""
    return jsonify({
        "service": "CyberGuard Payment Gateway Simulator",
        "version": "1.0.0",
        "status": "online",
        "merchant": MERCHANT_ID,
        "endpoints": {
            "/payment": "POST - Ödeme işlemi başlat",
            "/payment/status": "POST - Ödeme durumu sorgula",
            "/payment/refund": "POST - Ödeme iade",
            "/balance": "GET - Bakiye sorgula",
            "/transactions": "GET - İşlem geçmişi",
            "/health": "GET - Sağlık kontrolü"
        }
    })

@app.route("/health", methods=["GET"])
def health():
    """Sağlık kontrolü"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "payment-gateway"
    })

# ============================================
# 💰 ÖDEME BAŞLAT
# ============================================

@app.route("/payment", methods=["POST"])
@require_api_key
def process_payment():
    """
    Ödeme işlemi başlatır
    Payonner benzeri sistem simülasyonu
    
    Request:
    {
        "user_id": 1,
        "amount": 100.00,
        "currency": "TRY",
        "card_number": "4111111111111111",
        "card_holder": "Ahmet Yılmaz",
        "expiry_month": 12,
        "expiry_year": 2025,
        "cvv": 123,
        "description": "Bakiye yükleme"
    }
    
    Response:
    {
        "status": "success",
        "transaction_id": "PAY-20250101-ABC123",
        "amount": 100.00,
        "currency": "TRY",
        "status": "completed",
        "message": "Ödeme başarıyla tamamlandı"
    }
    """
    try:
        data = request.get_json()
        
        # Zorunlu alanları kontrol et
        required_fields = ["user_id", "amount", "card_number", "card_holder"]
        for field in required_fields:
            if field not in data:
                return jsonify({
                    "status": "error",
                    "message": f"Eksik alan: {field}",
                    "code": "MISSING_FIELD"
                }), 400
        
        # Kart numarası kontrolü (sadece format kontrolü)
        card_number = data["card_number"].replace(" ", "")
        if not card_number.isdigit() or len(card_number) < 13:
            return jsonify({
                "status": "error",
                "message": "Geçersiz kart numarası",
                "code": "INVALID_CARD"
            }), 400
        
        # Tutar kontrolü
        amount = float(data["amount"])
        if amount <= 0:
            return jsonify({
                "status": "error",
                "message": "Tutar 0'dan büyük olmalı",
                "code": "INVALID_AMOUNT"
            }), 400
        
        # 1000 TL üzeri işlemlerde manuel onay simülasyonu
        # (Payonner'de olduğu gibi bazı işlemler manuel onay bekler)
        status = "completed"
        if amount > 1000:
            status = "pending_review"  # Manuel inceleme
        
        # Benzersiz işlem ID oluştur
        transaction_id = f"PAY-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"
        
        # İşlem kaydı
        transaction = {
            "transaction_id": transaction_id,
            "user_id": data["user_id"],
            "amount": amount,
            "currency": data.get("currency", "TRY"),
            "card_last_four": card_number[-4:],
            "card_holder": data["card_holder"],
            "description": data.get("description", "Bakiye yükleme"),
            "status": status,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "metadata": {
                "merchant": MERCHANT_ID,
                "payment_method": "credit_card"
            }
        }
        
        # Veritabanına kaydet
        db_data = load_transactions()
        db_data["transactions"].append(transaction)
        db_data["total_volume"] += amount if status == "completed" else 0
        save_transactions(db_data)
        
        # Eğer işlem tamamlandıysa, API'ye callback gönder
        if status == "completed":
            # Callback gönder (CyberGuard API'ye)
            send_callback(transaction, "payment.completed")
        
        return jsonify({
            "status": "success",
            "transaction_id": transaction_id,
            "amount": amount,
            "currency": data.get("currency", "TRY"),
            "status": status,
            "message": "Ödeme başarıyla tamamlandı" if status == "completed" else "Ödeme incelemede",
            "requires_review": status == "pending_review"
        }), 200
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e),
            "code": "PROCESSING_ERROR"
        }), 500

# ============================================
# 📊 ÖDEME DURUMU SORGULA
# ============================================

@app.route("/payment/status", methods=["POST"])
@require_api_key
def payment_status():
    """
    Ödeme durumunu sorgula
    
    Request:
    {
        "transaction_id": "PAY-20250101-ABC123"
    }
    """
    try:
        data = request.get_json()
        transaction_id = data.get("transaction_id")
        
        if not transaction_id:
            return jsonify({
                "status": "error",
                "message": "transaction_id gerekli",
                "code": "MISSING_TRANSACTION_ID"
            }), 400
        
        db_data = load_transactions()
        
        for tx in db_data["transactions"]:
            if tx["transaction_id"] == transaction_id:
                return jsonify({
                    "status": "success",
                    "transaction": tx
                }), 200
        
        return jsonify({
            "status": "error",
            "message": "İşlem bulunamadı",
            "code": "TRANSACTION_NOT_FOUND"
        }), 404
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e),
            "code": "QUERY_ERROR"
        }), 500

# ============================================
# 🔄 İADE (REFUND)
# ============================================

@app.route("/payment/refund", methods=["POST"])
@require_api_key
def process_refund():
    """
    Ödeme iadesi
    
    Request:
    {
        "transaction_id": "PAY-20250101-ABC123",
        "reason": "Müşteri iptali"
    }
    """
    try:
        data = request.get_json()
        transaction_id = data.get("transaction_id")
        reason = data.get("reason", "Müşteri talebi")
        
        if not transaction_id:
            return jsonify({
                "status": "error",
                "message": "transaction_id gerekli",
                "code": "MISSING_TRANSACTION_ID"
            }), 400
        
        db_data = load_transactions()
        
        for tx in db_data["transactions"]:
            if tx["transaction_id"] == transaction_id:
                if tx["status"] == "refunded":
                    return jsonify({
                        "status": "error",
                        "message": "Bu işlem zaten iade edilmiş",
                        "code": "ALREADY_REFUNDED"
                    }), 400
                
                if tx["status"] != "completed":
                    return jsonify({
                        "status": "error",
                        "message": "Sadece tamamlanmış işlemler iade edilebilir",
                        "code": "NOT_COMPLETED"
                    }), 400
                
                # İade işlemi
                tx["status"] = "refunded"
                tx["refunded_at"] = datetime.now().isoformat()
                tx["refund_reason"] = reason
                db_data["total_volume"] -= tx["amount"]
                save_transactions(db_data)
                
                # Callback gönder
                send_callback(tx, "payment.refunded")
                
                return jsonify({
                    "status": "success",
                    "transaction_id": transaction_id,
                    "refunded_amount": tx["amount"],
                    "message": "İade başarıyla tamamlandı"
                }), 200
        
        return jsonify({
            "status": "error",
            "message": "İşlem bulunamadı",
            "code": "TRANSACTION_NOT_FOUND"
        }), 404
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e),
            "code": "REFUND_ERROR"
        }), 500

# ============================================
# 💰 BAKİYE SORGULA
# ============================================

@app.route("/balance", methods=["GET"])
@require_api_key
def get_balance():
    """
    Toplam bakiye sorgula
    """
    db_data = load_transactions()
    return jsonify({
        "status": "success",
        "balance": db_data["total_volume"],
        "currency": "TRY",
        "merchant": MERCHANT_ID,
        "transaction_count": len(db_data["transactions"])
    }), 200

# ============================================
# 📋 İŞLEM GEÇMİŞİ
# ============================================

@app.route("/transactions", methods=["GET"])
@require_api_key
def get_transactions():
    """
    Tüm işlem geçmişi
    """
    db_data = load_transactions()
    return jsonify({
        "status": "success",
        "transactions": db_data["transactions"],
        "total": len(db_data["transactions"]),
        "total_volume": db_data["total_volume"]
    }), 200

# ============================================
# 📞 CALLBACK GÖNDERME
# ============================================

def send_callback(transaction, event_type):
    """
    CyberGuard API'sine callback gönder
    """
    try:
        import requests
        
        # CyberGuard API URL
        callback_url = "http://backend:8000/api/payment/callback"
        
        payload = {
            "event": event_type,
            "transaction_id": transaction["transaction_id"],
            "user_id": transaction["user_id"],
            "amount": transaction["amount"],
            "currency": transaction["currency"],
            "status": transaction["status"],
            "timestamp": datetime.now().isoformat()
        }
        
        # API'ye bildir
        response = requests.post(
            callback_url,
            json=payload,
            headers={
                "Content-Type": "application/json",
                "X-API-Key": API_KEY
            },
            timeout=5
        )
        
        if response.status_code == 200:
            print(f"✅ Callback başarılı: {transaction['transaction_id']}")
        else:
            print(f"⚠️ Callback hatası: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Callback gönderilemedi: {e}")

# ============================================
# 🚀 BAŞLAT
# ============================================

if __name__ == "__main__":
    print("""
    ╔══════════════════════════════════════════════════╗
    ║    CyberGuard Payment Gateway Simulator         ║
    ║    Payonner Benzeri Ödeme Sistemi               ║
    ╚══════════════════════════════════════════════════╝
    
    📌 API Key: cyberguard_payment_secret_key_2024
    📌 Merchant ID: CG_MERCHANT_001
    
    🔗 Endpoints:
        POST /payment         - Ödeme başlat
        POST /payment/status  - Durum sorgula
        POST /payment/refund  - İade yap
        GET  /balance         - Bakiye sorgula
        GET  /transactions    - İşlem geçmişi
        GET  /health          - Sağlık kontrolü
    
    🚀 Server: http://localhost:5001
    """)
    
    app.run(host='0.0.0.0', port=5001, debug=True)

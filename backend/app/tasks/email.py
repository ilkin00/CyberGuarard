from app.celery_app import celery_app

@celery_app.task
def send_welcome_email(user_email: str, username: str):
    """Hoş geldin emaili gönder"""
    print(f"📧 Hoş geldin emaili gönderiliyor: {user_email} - {username}")
    # Gerçek email servisi buraya gelecek
    return {"status": "sent", "email": user_email}

@celery_app.task
def send_subscription_email(user_email: str, plan_name: str):
    """Abonelik emaili gönder"""
    print(f"📧 Abonelik emaili gönderiliyor: {user_email} - {plan_name}")
    return {"status": "sent", "email": user_email}

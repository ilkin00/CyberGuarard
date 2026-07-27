## 📄 README.MD İÇERİĞİ

```markdown
# 🛡️ CyberGuard Haber Platformu

> **Haber + Forum + Mesajlaşma + Cüzdan + Sosyal Ağ** - Tek çatı altında eksiksiz bir dijital platform

[![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Redis](https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis&logoColor=white)](https://redis.io/)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![Flutter](https://img.shields.io/badge/Flutter-02569B?style=for-the-badge&logo=flutter&logoColor=white)](https://flutter.dev/)
[![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)](https://reactjs.org/)

---

## 📋 İçindekiler
- [Proje Hakkında](#-proje-hakkında)
- [Teknolojiler](#-teknolojiler)
- [Özellikler](#-özellikler)
- [Mimari](#-mimari)
- [Kurulum](#-kurulum)
- [API Dokümantasyonu](#-api-dokümantasyonu)
- [Geliştirme](#-geliştirme)
- [Test](#-test)
- [Deploy](#-deploy)
- [Katkıda Bulunma](#-katkıda-bulunma)
- [Lisans](#-lisans)

---

## 🎯 Proje Hakkında

CyberGuard, **haber okuma**, **forum tartışmaları**, **anlık mesajlaşma**, **dijital cüzdan** ve **sosyal ağ** özelliklerini tek bir platformda birleştiren modern bir web/mobil uygulamasıdır.

### 🚀 Neden CyberGuard?

- ✅ **Tek çatı altında** 5 ana modül
- ✅ **Modern teknolojiler** ile geliştirilmiş
- ✅ **Docker** ile kolay kurulum
- ✅ **Flutter** ile çoklu platform desteği
- ✅ **Reddit tarzı** forum sistemi
- ✅ **Facebook tarzı** mesajlaşma
- ✅ **Payonner benzeri** ödeme simülatörü
- ✅ **Tam teşekküllü** admin paneli

---

## 🔧 Teknolojiler

### Backend
| Teknoloji | Versiyon | Açıklama |
|-----------|----------|----------|
| **Python** | 3.11+ | Ana programlama dili |
| **FastAPI** | 0.104+ | Web framework |
| **SQLAlchemy** | 2.0+ | ORM |
| **PostgreSQL** | 16 | Ana veritabanı |
| **Redis** | 7.2 | Cache ve session yönetimi |
| **Celery** | 5.3+ | Arka plan görevleri |
| **Alembic** | 1.12+ | Veritabanı migration |
| **Pydantic** | 2.0+ | Veri doğrulama |
| **python-jose** | 3.3+ | JWT token |
| **passlib** | 1.7+ | Şifre hashleme |

### Frontend (Admin Panel)
| Teknoloji | Versiyon | Açıklama |
|-----------|----------|----------|
| **React** | 18.3+ | UI kütüphanesi |
| **TypeScript** | 5.0+ | Tip güvenliği |
| **Vite** | 5.0+ | Build aracı |
| **Tailwind CSS** | 3.4+ | Stil |
| **React Router** | 7.0+ | Sayfa yönlendirme |
| **React Query** | 5.0+ | API yönetimi |
| **Axios** | 1.6+ | HTTP istemcisi |
| **Recharts** | 3.5+ | Grafikler |

### Mobile (Flutter)
| Teknoloji | Versiyon | Açıklama |
|-----------|----------|----------|
| **Flutter** | 3.16+ | UI framework |
| **Dart** | 3.0+ | Programlama dili |
| **Dio** | 5.3+ | HTTP istemcisi |
| **Riverpod** | 2.0+ | State yönetimi |

### DevOps
| Teknoloji | Açıklama |
|-----------|----------|
| **Docker** | Konteyner yönetimi |
| **Docker Compose** | Multi-konteyner orkestrasyonu |
| **Nginx** | Reverse proxy |
| **Git** | Versiyon kontrol |

---

## ✨ Özellikler

### 1. 👤 Kullanıcı Yönetimi
- ✅ Kayıt / Giriş (JWT token)
- ✅ Profil yönetimi
- ✅ Kullanıcı arama
- ✅ Arkadaşlık sistemi
- ✅ Takip sistemi
- ✅ Engelleme sistemi
- ✅ Karma puanı
- ✅ Çevrimiçi durumu

### 2. 📰 Haber Sistemi
- ✅ Haber CRUD (Admin)
- ✅ Kategoriler ve alt kategoriler
- ✅ Etiket sistemi
- ✅ Manşet (Öne çıkan) haberler
- ✅ Son dakika haberleri
- ✅ Trend haberler
- ✅ Editör seçimi
- ✅ Premium içerik
- ✅ Yorum sistemi (hiyerarşik)
- ✅ Beğeni sistemi
- ✅ Kaydetme sistemi
- ✅ Görsel yükleme (base64 / dosya)
- ✅ SEO dostu slug
- ✅ Okuma süresi
- ✅ Görüntülenme sayacı

### 3. 💬 Forum (Reddit Tarzı)
- ✅ Kategoriler
- ✅ Posta oluşturma (başlık, içerik, görsel)
- ✅ Hiyerarşik yorumlar (iç içe)
- ✅ Upvote / Downvote
- ✅ Karma puanı
- ✅ Posta sabitleme
- ✅ Posta kilitleme
- ✅ NSFW filtresi
- ✅ Sıralama seçenekleri (Hot, New, Top, Controversial)
- ✅ Zaman filtresi (Hour, Day, Week, Month, Year, All)
- ✅ Kaydedilen postalar
- ✅ Posta görüntülenme sayacı

### 4. 💰 Cüzdan ve Abonelik
- ✅ Kişisel cüzdan
- ✅ Bakiye yükleme
- ✅ Aylık abonelik sistemi
- ✅ İşlem geçmişi
- ✅ Premium içerik erişimi
- ✅ Ödeme simülatörü (Payonner benzeri)

### 5. 📨 Mesajlaşma (Facebook Tarzı)
- ✅ Anlık mesajlaşma (WebSocket)
- ✅ Okundu bilgisi
- ✅ Yazıyor göstergesi
- ✅ Çevrimiçi durumu
- ✅ Konuşma listesi
- ✅ Okunmamış mesaj sayısı
- ✅ Medya mesajları (resim, video, dosya)
- ✅ Mesaj arama
- ✅ Mesaj silme
- ✅ Engelleme

### 6. 🤝 Sosyal Ağ
- ✅ Takip et / takibi bırak
- ✅ Takipçi listesi
- ✅ Takip edilenler
- ✅ Feed (takip edilenlerin paylaşımları)
- ✅ Bildirimler
- ✅ Kullanıcı istatistikleri
- ✅ Gizlilik ayarları (Public, Followers, Private)
- ✅ Profil görüntüleme (gizlilik ayarlarına göre)

### 7. 🔐 Admin Panel
- ✅ Dashboard (istatistikler)
- ✅ Kullanıcı yönetimi
- ✅ Haber yönetimi
- ✅ Forum yönetimi
- ✅ Cüzdan yönetimi
- ✅ İşlem yönetimi
- ✅ Kategori yönetimi
- ✅ Yorum yönetimi

---

## 🏗️ Mimari

```
┌─────────────────────────────────────────────────────────────────┐
│                      CyberGuard Platform                        │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │   React      │  │   Flutter    │  │   Flutter    │         │
│  │ Admin Panel  │  │ Mobile App   │  │  Web App     │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
│         │                  │                  │                 │
│         └──────────────────┼──────────────────┘                 │
│                            ▼                                    │
│              ┌─────────────────────────┐                       │
│              │    FastAPI Backend      │                       │
│              │    (REST API + WS)      │                       │
│              └─────────────────────────┘                       │
│                            │                                    │
│         ┌──────────────────┼──────────────────┐                │
│         ▼                  ▼                  ▼                │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐            │
│  │ PostgreSQL  │  │    Redis    │  │  Nginx      │            │
│  │  (Veritabanı)│  │  (Cache)   │  │(Reverse Proxy)│           │
│  └─────────────┘  └─────────────┘  └─────────────┘            │
└─────────────────────────────────────────────────────────────────┘
```

### Veritabanı Şeması (Ana Tablolar)

| Tablo | Açıklama |
|-------|----------|
| `users` | Kullanıcı bilgileri, profil, gizlilik |
| `wallets` | Kullanıcı cüzdanları |
| `transactions` | İşlem geçmişi |
| `categories` | Haber kategorileri |
| `news` | Haber içerikleri |
| `news_tags` | Haber etiketleri ilişkisi |
| `comments` | Haber yorumları |
| `forum_categories` | Forum kategorileri |
| `forum_posts` | Forum gönderileri |
| `forum_comments` | Forum yorumları (hiyerarşik) |
| `forum_votes` | Forum oyları |
| `messages` | Mesajlar |
| `follows` | Takip ilişkileri |
| `friendships` | Arkadaşlık ilişkileri |
| `notifications` | Bildirimler |

---

## 🚀 Kurulum

### Ön Koşullar
- Docker & Docker Compose
- Git
- Node.js (Admin panel için)
- Flutter (Mobile/Web uygulama için)

### 1. Projeyi Klonla
```bash
git clone https://github.com/yourusername/cyberguard.git
cd cyberguard
```

### 2. Backend'i Başlat
```bash
# Docker ile tüm servisleri başlat
docker-compose up -d --build

# Logları izle
docker-compose logs -f backend
```

### 3. Admin Panel'i Başlat
```bash
cd admin-frontend
npm install
npm run dev
```
Admin panel: http://localhost:5173/admin

### 4. Flutter Uygulamasını Başlat
```bash
cd frontend
flutter pub get
flutter run -d chrome  # Web için
# veya
flutter run -d android  # Android için
```

---

## 📚 API Dokümantasyonu

### Swagger UI
```
http://localhost:8000/docs
```

### ReDoc
```
http://localhost:8000/redoc
```

### Ana Endpoint'ler

| Modül | Endpoint | Açıklama |
|-------|----------|----------|
| **Kullanıcı** | `/api/users` | Kayıt, giriş, profil |
| **Haber** | `/api/news` | Haber CRUD, kategoriler |
| **Forum** | `/api/forum` | Forum postaları, yorumlar |
| **Mesaj** | `/api/messages` | Mesajlaşma |
| **Cüzdan** | `/api/wallet` | Bakiye, işlemler |
| **Ödeme** | `/api/payment` | Ödeme işlemleri |
| **Sosyal** | `/api/social` | Takip, arkadaşlık |
| **Admin** | `/admin` | Yönetim paneli |

### Örnek API Çağrıları

#### Kullanıcı Kaydı
```bash
curl -X POST http://localhost:8000/api/users/register \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","email":"admin@test.com","full_name":"Admin","password":"123456"}'
```

#### Kullanıcı Girişi
```bash
curl -X POST http://localhost:8000/api/users/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"123456"}'
```

#### Haber Oluştur (Admin)
```bash
curl -X POST http://localhost:8000/api/news/ \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Test","content":"İçerik","category_id":1}'
```

#### Forum Postası Oluştur
```bash
curl -X POST http://localhost:8000/api/forum/posts \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Başlık","content":"İçerik","category_id":1}'
```

---

## 💻 Geliştirme

### Backend (FastAPI)

#### Klasör Yapısı
```
backend/
├── app/
│   ├── main.py              # Uygulama giriş noktası
│   ├── config.py            # Konfigürasyon
│   ├── database.py          # Veritabanı bağlantısı
│   ├── models.py            # SQLAlchemy modelleri
│   ├── schemas.py           # Pydantic şemaları
│   ├── auth.py              # Kimlik doğrulama
│   ├── routers/             # API endpoint'leri
│   │   ├── users.py
│   │   ├── news.py
│   │   ├── forum.py
│   │   ├── messages.py
│   │   ├── wallet.py
│   │   ├── admin.py
│   │   ├── payment.py
│   │   └── social.py
│   └── utils/               # Yardımcı fonksiyonlar
│       ├── cache.py
│       └── pagination.py
├── migrations/              # Alembic migration'ları
├── requirements.txt
├── Dockerfile
└── entrypoint.sh
```

#### Yeni Model Ekleme
1. `models.py`'ye model ekle
2. `schemas.py`'ye Pydantic şema ekle
3. `routers/` klasörüne yeni router ekle
4. Migration oluştur:
   ```bash
   docker exec -it cyberguard_backend alembic revision --autogenerate -m "yeni_model"
   docker exec -it cyberguard_backend alembic upgrade head
   ```

### Admin Panel (React)

```bash
cd admin-frontend
npm run dev  # Geliştirme
npm run build  # Production build
```

### Mobile (Flutter)

```bash
cd frontend
flutter pub get
flutter run -d chrome  # Web
flutter run -d android  # Android
flutter build apk  # APK build
```

---

## 🧪 Test

### Backend Test
```bash
# Test script'ini çalıştır
chmod +x test_api.sh
./test_api.sh
```

### Manuel Test
```bash
# Health check
curl http://localhost:8000/health

# Tüm endpoint'leri test et
curl http://localhost:8000/docs
```

---

## 🚀 Deploy

### Docker ile Production

```bash
# Production build
docker-compose -f docker-compose.prod.yml up -d --build
```

### Manual Deploy

#### Backend
```bash
# Gunicorn ile
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app

# Uvicorn ile
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

#### Admin Panel
```bash
# Build
npm run build

# Serve with nginx
# veya
serve -s build
```

#### Flutter
```bash
# Web build
flutter build web

# Android build
flutter build apk --release

# iOS build
flutter build ios --release
```

---

## 🤝 Katkıda Bulunma

1. Fork'la
2. Feature branch oluştur (`git checkout -b feature/amazing-feature`)
3. Commit yap (`git commit -m 'Add amazing feature'`)
4. Push yap (`git push origin feature/amazing-feature`)
5. Pull Request aç

### Kod Standartları
- **Python**: PEP 8, Black formatter
- **TypeScript**: ESLint, Prettier
- **Dart**: dart format

---

## 📄 Lisans

MIT License - Detaylar için [LICENSE](LICENSE) dosyasına bakın.

---

## 📞 İletişim

- **Proje Sahibi**: [İsmail AYYILDIZ](https://github.com/ismailayyildiz)
- **Email**: ismailayyildiz@cyberguard.com
- **Website**: https://cyberguard.com

---

## 🙏 Teşekkürler

- [FastAPI](https://fastapi.tiangolo.com/)
- [SQLAlchemy](https://www.sqlalchemy.org/)
- [Flutter](https://flutter.dev/)
- [React](https://reactjs.org/)
- [Tailwind CSS](https://tailwindcss.com/)

---

⭐️ **Projeyi beğendiyseniz yıldız vermeyi unutmayın!** ⭐️
```

---

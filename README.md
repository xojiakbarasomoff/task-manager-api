# Task Manager API

> Django + DRF asosida qurilgan REST API. Portfolio loyihasi (Junior CV uchun).

JWT autentifikatsiya, foydalanuvchi rollari (Admin / Manager / User), PostgreSQL, Docker Compose, Swagger dokumentatsiya va pytest testlari bilan to'liq jihozlangan.

---

## Texnik stack

| Qatlam | Texnologiya |
|---|---|
| Framework | Django 5, Django REST Framework |
| Auth | SimpleJWT (access + refresh + blacklist) |
| Database | PostgreSQL 16 |
| Docs | drf-spectacular (OpenAPI 3 + Swagger UI + ReDoc) |
| Filter | django-filter |
| Tests | pytest + pytest-django |
| Deploy | Docker + Docker Compose + Gunicorn |

---

## Funksiyalar

- Email asosida ro'yxatdan o'tish va login (JWT)
- 3 ta rol: `ADMIN`, `MANAGER`, `USER`
- Vazifalarni (Task) yaratish, ko'rish, yangilash, o'chirish
- Vazifa kategoriyalari
- Holat (status), muhimlik (priority), muddatga (due_date) filtrlash
- Sarlavha bo'yicha qidiruv
- Muddati o'tgan vazifalar uchun maxsus filtr (`?is_overdue=true`)
- Sahifalash (pagination)
- Mening tasklarim endpointi (`/tasks/my/`)
- Swagger UI orqali interaktiv hujjat
- Birlik (unit) testlar

---

## Rollar va ruxsatlar

| Amal | USER | MANAGER | ADMIN |
|---|:---:|:---:|:---:|
| Ro'yxatdan o'tish | ✅ | — | — |
| O'z taskini ko'rish | ✅ | ✅ | ✅ |
| Hamma tasklarni ko'rish | ❌ | ✅ | ✅ |
| Task yaratish | ❌ | ✅ | ✅ |
| O'z taskini to'liq tahrirlash | ❌ | ✅ (owner) | ✅ |
| Biriktirilgan taskning **statusini** o'zgartirish | ✅ | ✅ | ✅ |
| Kategoriya yaratish | ❌ | ✅ | ✅ |
| Foydalanuvchilar ro'yxati | ❌ | ❌ | ✅ |
| Userning rolini o'zgartirish | ❌ | ❌ | ✅ |

---

## Tezkor ishga tushirish (Docker)

```bash
# 1. Repository ni clone qiling
git clone <your-repo-url> task_manager_api
cd task_manager_api

# 2. .env yarating
cp .env.example .env

# 3. Containerlarni ishga tushiring
docker compose up --build

# 4. Boshqa terminalda — superuser yaratish
docker compose exec web python manage.py createsuperuser
```

API quyidagi manzilda ishlaydi: **http://localhost:8000**

| Sahifa | URL |
|---|---|
| Swagger UI | http://localhost:8000/api/docs/ |
| ReDoc | http://localhost:8000/api/redoc/ |
| OpenAPI schema | http://localhost:8000/api/schema/ |
| Django admin | http://localhost:8000/admin/ |

---

## API endpointlari

### Auth

| Method | Endpoint | Tavsif |
|---|---|---|
| `POST` | `/api/v1/auth/register/` | Yangi user yaratish |
| `POST` | `/api/v1/auth/login/` | JWT access + refresh olish |
| `POST` | `/api/v1/auth/refresh/` | Access tokenni yangilash |
| `GET`  | `/api/v1/auth/me/` | Joriy user ma'lumotlari |
| `GET`  | `/api/v1/auth/users/` | Userlar ro'yxati (admin) |
| `PATCH`| `/api/v1/auth/users/{id}/role/` | Rolni o'zgartirish (admin) |

### Tasks

| Method | Endpoint | Tavsif |
|---|---|---|
| `GET`    | `/api/v1/tasks/` | Vazifalar ro'yxati |
| `POST`   | `/api/v1/tasks/` | Yangi vazifa (manager+) |
| `GET`    | `/api/v1/tasks/{id}/` | Bitta vazifa |
| `PATCH`  | `/api/v1/tasks/{id}/` | Yangilash |
| `DELETE` | `/api/v1/tasks/{id}/` | O'chirish |
| `GET`    | `/api/v1/tasks/my/` | Mening tasklarim |

### Categories

| Method | Endpoint |
|---|---|
| `GET / POST` | `/api/v1/categories/` |
| `GET / PATCH / DELETE` | `/api/v1/categories/{id}/` |

### Filtrlash misollari

```
GET /api/v1/tasks/?status=TODO
GET /api/v1/tasks/?priority=HIGH&status=IN_PROGRESS
GET /api/v1/tasks/?due_from=2025-01-01&due_to=2025-12-31
GET /api/v1/tasks/?is_overdue=true
GET /api/v1/tasks/?search=django
GET /api/v1/tasks/?ordering=-created_at
```

---

## Foydalanish misoli (cURL)

```bash
# 1. Register
curl -X POST http://localhost:8000/api/v1/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"email":"john@example.com","full_name":"John","password":"StrongPass123!","password2":"StrongPass123!"}'

# 2. Login → token oling
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"john@example.com","password":"StrongPass123!"}' | jq -r .access)

# 3. Tasklarni ko'rish
curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/api/v1/tasks/
```

---

## Testlarni ishga tushirish

```bash
# Docker ichida
docker compose exec web pytest

# Coverage bilan
docker compose exec web pytest --cov=apps --cov-report=term-missing

# Lokal (Postgres lokal yoki test sqlite bilan)
pytest
```

Test fayllar joylashuvi:
```
apps/users/tests/test_users.py    # Auth va user testlari
apps/tasks/tests/test_tasks.py    # Task va kategoriya testlari
```

---

## Loyihaning tuzilmasi

```
task_manager_api/
├── config/                  # Django settings, urls, wsgi
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── apps/
│   ├── users/               # Custom user, auth, JWT
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── permissions.py
│   │   ├── urls.py
│   │   └── tests/
│   └── tasks/               # Task, Category
│       ├── models.py
│       ├── serializers.py
│       ├── views.py
│       ├── permissions.py
│       ├── filters.py
│       ├── urls.py
│       └── tests/
├── conftest.py              # pytest umumiy fixturalar
├── pytest.ini
├── manage.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── entrypoint.sh
├── .env.example
└── README.md
```

---

## Lokal (Dockersiz) ishga tushirish

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

# .env da DB_HOST=localhost qiling va PostgreSQL ni alohida ishga tushiring

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

---

## CV uchun bu loyiha nimani ko'rsatadi

- **Django + DRF**: ViewSet, Serializer, Router, Generic views
- **Authentication**: JWT (SimpleJWT), custom User model, email-based login
- **Authorization**: Custom permission classlar, role-based access control
- **Database**: PostgreSQL, indekslar, ForeignKey, related_name
- **API design**: REST principles, versionlash (`/api/v1/`), filterlash, pagination
- **Testing**: pytest, fixturalar, integratsiya testlari
- **DevOps**: Docker, Docker Compose, multi-service setup, healthcheck
- **Documentation**: OpenAPI 3, Swagger UI, ReDoc
- **Best practices**: `.env` orqali sozlama, settings tashkiloti, app-based struktura

---

## Litsenziya

MIT — istalgan tarzda foydalanishingiz mumkin.

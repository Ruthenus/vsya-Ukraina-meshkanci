# vsya-Ukraina-meshkanci

**Вся Україна — мешканці**  
Довідник і соцмережа за адресою.

Репозиторій GitHub: `vsya-Ukraina-meshkanci`  
Публічний шлях API: **https://nomer.org/allUkraine**  
(локально: `http://127.0.0.1:8000/allUkraine/`)

---

## Що реалізовано

- Реєстрація / JWT
- Адреса: індекс, область, місто, вулиця, будинок, корпус, квартира
- Пошук жителів по всій країні
- Пости, оголошення, чат будинку
- Приватні повідомлення
- Підтвердження адреси модератором
- Привʼязка Telegram ID (`POST /allUkraine/telegram/link/`, у боті `/link`)
- Swagger: `/allUkraine/docs/`
- Мінімалістичний фронтенд: `/`
- Telegram-бот

---

## Швидкий старт (обовʼязковий порядок)

> **Важливо:** спочатку міграції, потім суперкористувач.  
> Інакше: `no such table: users_user` або `InconsistentMigrationHistory`.

### 1. Віртуальне середовище

```bash
python -m venv .venv
```

Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
source .venv/bin/activate
```

### 2. Залежності

```bash
pip install -r requirements.txt
```

| Пакет | Навіщо |
|-------|--------|
| Django | Фреймворк |
| djangorestframework | REST API |
| djangorestframework-simplejwt | JWT |
| django-cors-headers | CORS |
| drf-spectacular | Swagger |
| Pillow | Аватари |
| requests | HTTP у боті |
| aiogram | Telegram-бот |

### 3. Папки migrations (якщо їх немає)

У репозиторії **немає** готових файлів міграцій — їх створює Django.

PowerShell:

```powershell
New-Item -ItemType Directory -Force users\migrations
New-Item -ItemType Directory -Force posts\migrations
New-Item -ItemType Directory -Force announcements\migrations
New-Item -ItemType Directory -Force chat\migrations
New-Item -ItemType Directory -Force messaging\migrations

New-Item -ItemType File -Force users\migrations\__init__.py
New-Item -ItemType File -Force posts\migrations\__init__.py
New-Item -ItemType File -Force announcements\migrations\__init__.py
New-Item -ItemType File -Force chat\migrations\__init__.py
New-Item -ItemType File -Force messaging\migrations\__init__.py
```

> Папка називається **`migrations`** (з **s**), не `migration`.

### 4. Міграції (правильний порядок)

```bash
python manage.py makemigrations users
python manage.py makemigrations posts
python manage.py makemigrations announcements
python manage.py makemigrations chat
python manage.py makemigrations messaging
python manage.py makemigrations
python manage.py migrate
```

Очікується серед іншого:

```text
Applying users.0001_initial... OK
Applying posts.0001_initial... OK
```

### 5. Суперкористувач

```bash
python manage.py createsuperuser
```

Можуть запитати поля адреси:

| Поле | Приклад |
|------|---------|
| postal_code | 01001 |
| city | Київ |
| street | Хрещатик |
| building | 1 |
| corpus | А |
| apartment | 10 |

### 6. Запуск

```bash
python manage.py runserver
```

| URL | Що це |
|-----|--------|
| http://127.0.0.1:8000/ | Фронтенд |
| http://127.0.0.1:8000/allUkraine/docs/ | Swagger |
| http://127.0.0.1:8000/admin/ | Адмінка |

---

## Типові помилки

### `no such table: users_user`

Не виконали `migrate` або не було `users.0001_initial`.

```powershell
python manage.py makemigrations users
python manage.py migrate
python manage.py createsuperuser
```

### `InconsistentMigrationHistory: admin.0001_initial ... users.0001_initial`

БД створили **до** появи міграції `users`. Скиньте БД:

```powershell
Remove-Item -Force db.sqlite3 -ErrorAction SilentlyContinue
python manage.py migrate
python manage.py createsuperuser
```

### `makemigrations` → `No changes detected`

1. У `config/settings.py` мають бути:

```python
AUTH_USER_MODEL = "users.User"

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "rest_framework_simplejwt",
    "corsheaders",
    "drf_spectacular",
    "users",
    "posts",
    "announcements",
    "chat",
    "messaging",
    "frontend",
]
```

2. Створіть `*/migrations/__init__.py` (див. крок 3).
3. Знову: `python manage.py makemigrations users`

### Перевірка додатків і моделі

```powershell
python manage.py shell -c "from django.apps import apps; print([a.label for a in apps.get_app_configs()])"
python manage.py shell -c "from users.models import User; print([f.name for f in User._meta.get_fields()])"
dir users\migrations
```

---

## PyCharm

1. **File → Open** → папка `vsya-Ukraina-meshkanci`
2. Interpreter → Virtualenv (`.venv`)
3. Terminal: `pip install -r requirements.txt`
4. Кроки 3–6 зі «Швидкого старту»
5. Run Configuration: Script `manage.py`, Parameters `runserver`

---

## GitHub

```bash
git init
git add .
git commit -m "Initial: vsya-Ukraina-meshkanci"
git branch -M main
git remote add origin https://github.com/<ЛОГІН>/vsya-Ukraina-meshkanci.git
git push -u origin main
```

API-шлях `/allUkraine/` не змінюється (концепт nomer.org).

---

## Telegram

- API: `POST /allUkraine/telegram/link/` з `{"telegram_id": ...}`
- Бот: `/login` → `/link`
- Фронт: вкладка «Telegram»

---

## Адреса в моделі

`postal_code`, `region`, `city`, `street`, `building`, `corpus`, `apartment`

---

## Структура

```
vsya-Ukraina-meshkanci/
├── config/
├── users/
├── posts/
├── announcements/
├── chat/
├── messaging/
├── bot/
├── frontend/
├── manage.py
├── requirements.txt
└── README.md
```


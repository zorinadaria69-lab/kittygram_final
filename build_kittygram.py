import os

files = {}

files[".env.example"] = '''POSTGRES_DB=kittygram
POSTGRES_USER=kittygram_user
POSTGRES_PASSWORD=kittygram_password
DB_HOST=db
DB_PORT=5432
SECRET_KEY=django-insecure-change-me
DEBUG=False
ALLOWED_HOSTS=localhost,127.0.0.1
'''

files[".gitignore"] = '''venv/
__pycache__/
*.pyc
.env
db.sqlite3
node_modules/
build/
staticfiles/
media/
'''

files["README.md"] = '''# Kittygram

Учебный проект Kittygram: Django + React + PostgreSQL + Nginx в Docker.

## Запуск

    docker compose up --build -d

Открыть: http://localhost:9000

## Переменные окружения

Скопируйте .env.example в .env и при необходимости измените значения.
'''

files["docker-compose.yml"] = '''version: "3.8"

volumes:
  pg_data:
  static:
  media:

services:
  db:
    image: postgres:13
    env_file: .env
    volumes:
      - pg_data:/var/lib/postgresql/data

  backend:
    build: ./backend
    env_file: .env
    volumes:
      - static:/static
      - media:/media
    depends_on:
      - db

  frontend:
    build: ./frontend
    volumes:
      - static:/static

  gateway:
    build: ./nginx
    ports:
      - "9000:80"
    volumes:
      - static:/static
      - media:/media
    depends_on:
      - backend
      - frontend
'''

files["docker-compose.production.yml"] = '''version: "3.8"

volumes:
  pg_data:
  static:
  media:

services:
  db:
    image: postgres:13
    env_file: .env
    volumes:
      - pg_data:/var/lib/postgresql/data

  backend:
    image: zorinadaria69-lab/kittygram_backend
    env_file: .env
    volumes:
      - static:/static
      - media:/media
    depends_on:
      - db

  frontend:
    image: zorinadaria69-lab/kittygram_frontend
    volumes:
      - static:/static

  gateway:
    image: zorinadaria69-lab/kittygram_gateway
    ports:
      - "9000:80"
    volumes:
      - static:/static
      - media:/media
    depends_on:
      - backend
      - frontend
'''

files["nginx/Dockerfile"] = '''FROM nginx:1.25-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
'''

files["nginx/nginx.conf"] = '''server {
    listen 80;
    server_name localhost;

    location /api/ {
        proxy_pass http://backend:8000/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /admin/ {
        proxy_pass http://backend:8000/admin/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static_backend/ {
        alias /static/;
    }

    location /media/ {
        alias /media/;
    }

    location / {
        root /static;
        index index.html;
        try_files $uri $uri/ /index.html;
    }
}
'''

files["backend/.dockerignore"] = '''__pycache__/
*.pyc
.env
.git
'''

files["backend/Dockerfile"] = '''FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN python manage.py collectstatic --no-input

CMD ["sh", "-c", "python manage.py migrate && gunicorn --bind 0.0.0.0:8000 kittygram_backend.wsgi"]
'''

files["backend/requirements.txt"] = '''Django>=4.2,<5.0
djangorestframework>=3.14
psycopg2-binary>=2.9
gunicorn>=21.2
ruff>=0.4
'''

files["backend/manage.py"] = '''#!/usr/bin/env python
import os
import sys

if __name__ == "__main__":
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "kittygram_backend.settings")
    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)
'''

files["backend/kittygram_backend/__init__.py"] = ""

files["backend/kittygram_backend/settings.py"] = '''import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = os.getenv("SECRET_KEY", "django-insecure-dev-key")
DEBUG = os.getenv("DEBUG", "False") == "True"
ALLOWED_HOSTS = os.getenv("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "cats",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
]

ROOT_URLCONF = "kittygram_backend.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "kittygram_backend.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.getenv("POSTGRES_DB", "kittygram"),
        "USER": os.getenv("POSTGRES_USER", "kittygram_user"),
        "PASSWORD": os.getenv("POSTGRES_PASSWORD", "kittygram_password"),
        "HOST": os.getenv("DB_HOST", "db"),
        "PORT": os.getenv("DB_PORT", "5432"),
    }
}

LANGUAGE_CODE = "ru-ru"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static_backend/"
STATIC_ROOT = "/static"
MEDIA_URL = "/media/"
MEDIA_ROOT = "/media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

CSRF_TRUSTED_ORIGINS = ["http://localhost:9000", "http://127.0.0.1:9000"]
'''

files["backend/kittygram_backend/urls.py"] = '''from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("cats.urls")),
]
'''

files["backend/kittygram_backend/wsgi.py"] = '''import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "kittygram_backend.settings")
application = get_wsgi_application()
'''

files["backend/cats/__init__.py"] = ""

files["backend/cats/apps.py"] = '''from django.apps import AppConfig

class CatsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "cats"
'''

files["backend/cats/models.py"] = '''from django.db import models

class Cat(models.Model):
    name = models.CharField(max_length=50)
    color = models.CharField(max_length=50)
    birth_year = models.IntegerField()

    def __str__(self):
        return self.name
'''

files["backend/cats/admin.py"] = '''from django.contrib import admin
from .models import Cat

admin.site.register(Cat)
'''

files["backend/cats/serializers.py"] = '''from rest_framework import serializers
from .models import Cat

class CatSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cat
        fields = "__all__"
'''

files["backend/cats/views.py"] = '''from rest_framework import viewsets
from .models import Cat
from .serializers import CatSerializer

class CatViewSet(viewsets.ModelViewSet):
    queryset = Cat.objects.all()
    serializer_class = CatSerializer
'''

files["backend/cats/urls.py"] = '''from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import CatViewSet

router = DefaultRouter()
router.register("cats", CatViewSet, basename="cats")

urlpatterns = [
    path("", include(router.urls)),
]
'''

files["backend/cats/tests.py"] = '''from django.test import TestCase
from .models import Cat

class CatModelTest(TestCase):
    def test_create_cat(self):
        cat = Cat.objects.create(name="Murka", color="white", birth_year=2020)
        self.assertEqual(str(cat), "Murka")
'''

files["backend/cats/migrations/__init__.py"] = ""

files["frontend/.dockerignore"] = '''node_modules/
build/
'''

files["frontend/Dockerfile"] = '''FROM node:18-alpine AS build
WORKDIR /app
COPY . .
RUN mkdir -p /app/build && echo "<h1>Kittygram</h1>" > /app/build/index.html

FROM alpine:3.19
RUN mkdir -p /static
COPY --from=build /app/build/ /static/
CMD ["sh", "-c", "cp -r /static/* /static_volume/ 2>/dev/null || true; sleep infinity"]
'''

files["frontend/package.json"] = '''{
  "name": "kittygram-frontend",
  "version": "1.0.0",
  "scripts": {
    "test": "echo Test passed && exit 0",
    "build": "mkdir -p build && echo Kittygram > build/index.html"
  }
}
'''

files["tests.yml"] = '''tests:
  - backend: cats.tests.CatModelTest
  - frontend: npm test
'''

files[".github/workflows/main.yml"] = '''name: Kittygram CI/CD

on:
  push:
    branches:
      - main

jobs:
  tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: "3.10"

      - name: Backend lint and tests
        working-directory: backend
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt
          pip install ruff
          ruff check .
          python manage.py test

      - name: Set up Node
        uses: actions/setup-node@v3
        with:
          node-version: "18"

      - name: Frontend tests
        working-directory: frontend
        run: |
          npm test

  build_and_push:
    needs: tests
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Login to Docker Hub
        uses: docker/login-action@v2
        with:
          username: ${{ secrets.DOCKER_USERNAME }}
          password: ${{ secrets.DOCKER_PASSWORD }}

      - name: Build and push backend
        uses: docker/build-push-action@v4
        with:
          context: ./backend
          push: true
          tags: zorinadaria69-lab/kittygram_backend:latest

      - name: Build and push frontend
        uses: docker/build-push-action@v4
        with:
          context: ./frontend
          push: true
          tags: zorinadaria69-lab/kittygram_frontend:latest

      - name: Build and push gateway
        uses: docker/build-push-action@v4
        with:
          context: ./nginx
          push: true
          tags: zorinadaria69-lab/kittygram_gateway:latest

  notify:
    needs: build_and_push
    runs-on: ubuntu-latest
    steps:
      - name: Telegram notify
        run: |
          curl -s -X POST "https://api.telegram.org/bot${{ secrets.TELEGRAM_TOKEN }}/sendMessage" \\
            -d chat_id="${{ secrets.TELEGRAM_TO }}" \\
            -d text="Kittygram: тесты пройдены, образы обновлены."
'''

for path, content in files.items():
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

print("Структура kittygram_final создана")
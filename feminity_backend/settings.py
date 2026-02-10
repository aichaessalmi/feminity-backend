import os
import dj_database_url  # Import indispensable pour Render
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# --- SÉCURITÉ ---
# En local, si la variable n'existe pas, on met une clé par défaut
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'django-insecure-local-key-test')

# DEBUG est True par défaut en local, False sur Render
DEBUG = os.environ.get('DJANGO_DEBUG', 'True') == 'True'

# Autorise localhost et ton adresse Render
ALLOWED_HOSTS = os.environ.get('DJANGO_ALLOWED_HOSTS', '127.0.0.1 localhost').split()
RENDER_EXTERNAL_HOSTNAME = os.environ.get('RENDER_EXTERNAL_HOSTNAME')
if RENDER_EXTERNAL_HOSTNAME:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)

# --- APPLICATIONS ---
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "whitenoise.runserver_nostatic", # Pour les fichiers statiques sur Render
    "django.contrib.staticfiles",
    'rest_framework',
    'corsheaders',
    'store.apps.StoreConfig',
]

# --- MIDDLEWARE ---
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware', # Indispensable pour Render
    'django.contrib.sessions.middleware.SessionMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = "feminity_backend.urls"

# --- BASE DE DONNÉES (Le switch magique) ---
# Si on est sur Render (DATABASE_URL présent), on utilise Postgres.
# Sinon, on utilise SQLite.
if os.environ.get('DATABASE_URL'):
    DATABASES = {
        'default': dj_database_url.config(conn_max_age=600, ssl_require=True)
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

# --- CORS & MEDIA ---
CORS_ALLOW_ALL_ORIGINS = True # Pratique pour le développement

STATIC_URL = "static/"
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
# Pour servir les fichiers statiques efficacement
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
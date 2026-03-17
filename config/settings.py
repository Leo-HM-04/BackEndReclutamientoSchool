from pathlib import Path
from decouple import config
from datetime import timedelta
import os

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = config('SECRET_KEY', default='django-insecure-CHANGE-THIS-12345')
DEBUG = config('DEBUG', default=True, cast=bool)
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='*').split(',')


# ══════════════════════════════════════════════════════════════
# CONFIGURACIÓN PARA SUBDIRECTORIO (NGINX)
# ══════════════════════════════════════════════════════════════



# Anthropic API Configuration
ANTHROPIC_API_KEY = config('ANTHROPIC_API_KEY', default='')

# ══════════════════════════════════════════════════════════════
# CONFIGURACIÓN DE EMAIL
# ══════════════════════════════════════════════════════════════

# Leer de variables de entorno
EMAIL_HOST = config('EMAIL_HOST', default='smtp.hostinger.com')
EMAIL_PORT = config('EMAIL_PORT', default=465, cast=int)
EMAIL_USE_TLS = config('EMAIL_USE_TLS', default=False, cast=bool)
EMAIL_USE_SSL = config('EMAIL_USE_SSL', default=True, cast=bool)
EMAIL_HOST_USER = config('EMAIL_HOST_USER', default='automatizaciones@bechapra.com.mx')
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='mA5^+:VK@4')
DEFAULT_FROM_EMAIL = config('DEFAULT_FROM_EMAIL', default='Automatizaciones <automatizaciones@bechapra.com.mx>')
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend' 

# Email para CCO (Copia Oculta) - El sistema recibe copia de cada email
SYSTEM_BCC_EMAIL = 'automatizaciones@bechapra.com.mx'  # ← CAMBIAR (mismo que EMAIL_HOST_USER)

# ══════════════════════════════════════════════════════════════
# CONFIGURACIÓN DEL SITIO
# ══════════════════════════════════════════════════════════════

SITE_NAME = 'PReclutamiento'
SITE_URL = config('SITE_URL', default='http://localhost:3000')
FRONTEND_URL = config('FRONTEND_URL', default=SITE_URL)
INTERNAL_REPORT_TOKEN = config('INTERNAL_REPORT_TOKEN', default='')
INTERNAL_REPORT_FRONTEND_URL = config('INTERNAL_REPORT_FRONTEND_URL', default=FRONTEND_URL)
SUPPORT_EMAIL = 'soporte@tudominio.com'  # ← CAMBIAR


INSTALLED_APPS = [
    'daphne',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',
    'channels',
    'django_celery_beat',
    'django_celery_results',
    'django_extensions',
    'apps.accounts',
    'apps.clients',
    'apps.profiles',
    'django_filters',
    'apps.candidates',
    'apps.ai_services.apps.AiServicesConfig',
    'apps.evaluations',
    'apps.notifications',
    'apps.documents',
    'apps.backups',
]

# ══════════════════════════════════════════════════════════════
# CONFIGURACION DE RESPALDOS
# ══════════════════════════════════════════════════════════════
BACKUP_NOTIFY_EMAIL = 'leo.bechapra@gmail.com'

# ✅ CORREGIDO: Eliminada la duplicación de CorsMiddleware
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',  # Solo una vez, ANTES de CommonMiddleware
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'
ASGI_APPLICATION = 'config.asgi.application'

DATABASES = {
    'default': {
        'ENGINE': config('DB_ENGINE', default='django.db.backends.postgresql'),
        'NAME': config('DB_NAME', default='recruitment_db'),
        'USER': config('DB_USER', default='postgres'),
        'PASSWORD': config('DB_PASSWORD', default='postgres'),
        'HOST': config('DB_HOST', default='db'),
        'PORT': config('DB_PORT', default='5432'),
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'es-mx'
TIME_ZONE = 'America/Mexico_City'
USE_I18N = True
USE_TZ = True

# Subpath configuration (production with /reclutamiento)
# Configuración para subdirectorio - Hardcoded para producción
if DEBUG:
    FORCE_SCRIPT_NAME = ''
else:
    FORCE_SCRIPT_NAME = '/reclutamiento'


DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
AUTH_USER_MODEL = 'accounts.User'


# URLs de archivos estáticos y media (con soporte para subdirectorio)
if FORCE_SCRIPT_NAME:
    STATIC_URL = f'{FORCE_SCRIPT_NAME}/static/'
    MEDIA_URL = f'{FORCE_SCRIPT_NAME}/media/'
else:
    STATIC_URL = '/static/'
    MEDIA_URL = '/media/'

STATIC_ROOT = BASE_DIR / 'staticfiles'
MEDIA_ROOT = BASE_DIR / 'media'

# ✅ REST FRAMEWORK - Configuración correcta
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ],
}

# ✅ SIMPLE JWT - Configuración completa
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=36),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7), 
    'ROTATE_REFRESH_TOKENS': False,
    'BLACKLIST_AFTER_ROTATION': True,
    'UPDATE_LAST_LOGIN': True,

    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
    'VERIFYING_KEY': None,
    'AUDIENCE': None,
    'ISSUER': None,

    'AUTH_HEADER_TYPES': ('Bearer',),
    'AUTH_HEADER_NAME': 'HTTP_AUTHORIZATION',
    'USER_ID_FIELD': 'id',
    'USER_ID_CLAIM': 'user_id',

    'AUTH_TOKEN_CLASSES': ('rest_framework_simplejwt.tokens.AccessToken',),
    'TOKEN_TYPE_CLAIM': 'token_type',

    'JTI_CLAIM': 'jti',
}

CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {'hosts': [('redis', 6379)]},
    },
}

CELERY_BROKER_URL = 'redis://redis:6379/0'
CELERY_RESULT_BACKEND = 'redis://redis:6379/0'
CELERY_TIMEZONE = TIME_ZONE

os.makedirs(BASE_DIR / 'logs', exist_ok=True)

# ✅ CORS Configuration - Configuración completa
# CORS from environment or default dev origins
CORS_ALLOWED_ORIGINS_ENV = config('CORS_ALLOWED_ORIGINS', default='')
if CORS_ALLOWED_ORIGINS_ENV:
    CORS_ALLOWED_ORIGINS = [origin.strip() for origin in CORS_ALLOWED_ORIGINS_ENV.split(',')]
else:
    CORS_ALLOWED_ORIGINS = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
        "http://localhost:3002",
        "http://127.0.0.1:3002",
    ]

CORS_ALLOW_CREDENTIALS = True

# ✅ AGREGADO: Métodos HTTP permitidos
CORS_ALLOW_METHODS = [
    'DELETE',
    'GET',
    'OPTIONS',
    'PATCH',
    'POST',
    'PUT',
]

# ✅ Headers permitidos
CORS_ALLOW_HEADERS = [
    'accept',
    'accept-encoding',
    'authorization',
    'content-type',
    'dnt',
    'origin',
    'user-agent',
    'x-csrftoken',
    'x-requested-with',
]

# ══════════════════════════════════════════════════════════════
# CSRF Configuration para subdirectorio
# ══════════════════════════════════════════════════════════════
CSRF_COOKIE_SECURE = not DEBUG  # True en producción
CSRF_COOKIE_HTTPONLY = False  # Debe ser False para que JS pueda leerlo
CSRF_COOKIE_SAMESITE = 'Lax'
CSRF_TRUSTED_ORIGINS = [
    'https://bausen.mx',
    'https://www.bausen.mx',
]

# ══════════════════════════════════════════════════════════════
# X-Frame-Options: SAMEORIGIN permite embeber PDFs/media en iframes del mismo dominio
# ══════════════════════════════════════════════════════════════
X_FRAME_OPTIONS = 'SAMEORIGIN'

# ══════════════════════════════════════════════════════════════
# Proxy SSL: Django detrás de nginx/reverse proxy con HTTPS
# Indica a Django que confíe en el header X-Forwarded-Proto del proxy
# ══════════════════════════════════════════════════════════════
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# Si estás usando subdirectorio, asegúrate de que el cookie path incluya el prefijo
if FORCE_SCRIPT_NAME:
    CSRF_COOKIE_PATH = FORCE_SCRIPT_NAME + '/'
else:
    CSRF_COOKIE_PATH = '/'

SESSION_COOKIE_SECURE = not DEBUG
SESSION_COOKIE_PATH = CSRF_COOKIE_PATH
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
# MÓDULOS PORTADOS: Entrevistas Bot, Reuniones (Teams), Talento
# Externo (PDL) y Verificación de Cédula Profesional (SEP/RNP).
# Todas las integraciones degradan con elegancia si falta la clave.
# ══════════════════════════════════════════════════════════════

# ── Gemini AI (Google) — Generación de preguntas y análisis de entrevista ──────
GEMINI_API_KEY = config('GEMINI_API_KEY', default='')

# ── Groq Whisper — Transcripción de audio del bot de entrevistas ───────────────
GROQ_API_KEY = config('GROQ_API_KEY', default='')

# ── Kokoro TTS (voz local del bot de entrevistas) ──────────────────────────────
KOKORO_ENABLED = config('KOKORO_ENABLED', default=True, cast=bool)
KOKORO_VOICE_ID = config('KOKORO_VOICE_ID', default='ef_dora')
KOKORO_AVAILABLE_VOICES = [
    voice.strip()
    for voice in config(
        'KOKORO_AVAILABLE_VOICES',
        default='ef_dora,em_alex,em_santa',
    ).split(',')
    if voice.strip()
]
KOKORO_MODEL_DIR = config('KOKORO_MODEL_DIR', default=str(BASE_DIR / '.cache' / 'kokoro'))
KOKORO_CACHE_DIR = config('KOKORO_CACHE_DIR', default=str(BASE_DIR / 'media' / 'tts_cache'))
KOKORO_MODEL_FILENAME = config('KOKORO_MODEL_FILENAME', default='kokoro-v1.0.onnx')
KOKORO_VOICES_FILENAME = config('KOKORO_VOICES_FILENAME', default='voices-v1.0.bin')
KOKORO_SPEED = config('KOKORO_SPEED', default=0.95, cast=float)
KOKORO_TRIM_SILENCE = config('KOKORO_TRIM_SILENCE', default=True, cast=bool)
KOKORO_ONNX_PROVIDER = config('KOKORO_ONNX_PROVIDER', default='CPUExecutionProvider')

# ── People Data Labs — Búsqueda de Talento Externo ─────────────────────────────
PDL_API_KEY = config('PDL_API_KEY', default='')

# ── SEP / RNP — Verificación oficial de Cédula Profesional ─────────────────────
SEP_RNP_API_URL = config('SEP_RNP_API_URL', default='https://cedulaprofesional.sep.gob.mx/api')
SEP_RNP_TOKEN_API_URL = config('SEP_RNP_TOKEN_API_URL', default=SEP_RNP_API_URL)
SEP_RNP_CLIENT_ID = config('SEP_RNP_CLIENT_ID', default='rnp-angular-app-prod')
SEP_RNP_API_KEY = config('SEP_RNP_API_KEY', default='65da8s675f8s75fda675s8d76as87d5as675da')
SEP_RNP_REQUEST_TIMEOUT = config('SEP_RNP_REQUEST_TIMEOUT', default=20, cast=int)
SEP_RNP_TOKEN_CACHE_SECONDS = config('SEP_RNP_TOKEN_CACHE_SECONDS', default=900, cast=int)

# ── Microsoft Teams (Graph API - client_credentials flow) ──────────────────────
# Si AZURE_* queda vacío, las reuniones usan enlace manual (degradación elegante).
AZURE_TENANT_ID = config('AZURE_TENANT_ID', default='')
AZURE_CLIENT_ID = config('AZURE_CLIENT_ID', default='')
AZURE_CLIENT_SECRET = config('AZURE_CLIENT_SECRET', default='')
TEAMS_ORGANIZER_USER_ID = config('TEAMS_ORGANIZER_USER_ID', default='')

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
    'config.mongo_apps.MongoAdminConfig',
    'config.mongo_apps.MongoAuthConfig',
    'config.mongo_apps.MongoContentTypesConfig',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',
    'channels',
    'config.mongo_apps.MongoCeleryBeatConfig',
    'config.mongo_apps.MongoCeleryResultsConfig',
    'django_extensions',
    'apps.accounts',
    'apps.clients',
    'apps.profiles',
    'django_filters',
    'apps.candidates.apps.CandidatesConfig',
    'apps.ai_services.apps.AiServicesConfig',
    'apps.evaluations',
    'apps.notifications',
    'apps.documents',
    'apps.backups',
    'apps.data_quality.apps.DataQualityConfig',
    'apps.meetings',
    'apps.interviews',
]

# ══════════════════════════════════════════════════════════════
# CONFIGURACION DE RESPALDOS
# ══════════════════════════════════════════════════════════════
BACKUP_NOTIFY_EMAIL = 'leo.bechapra@gmail.com'
EMERGENCY_RESTORE_PASSWORD = config('EMERGENCY_RESTORE_PASSWORD', default='Restore2026!')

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
        'ENGINE': config('DB_ENGINE', default='django_mongodb_backend'),
        'NAME': config('DB_NAME', default='recruitment_db'),
        'HOST': config('DB_HOST', default='localhost'),
        'PORT': config('DB_PORT', default='27017', cast=int),
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'es-mx'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Subpath configuration - solo en producción si es necesario
FORCE_SCRIPT_NAME = config('FORCE_SCRIPT_NAME', default='')


DEFAULT_AUTO_FIELD = 'django_mongodb_backend.fields.ObjectIdAutoField'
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
        'CONFIG': {'hosts': [(config('REDIS_HOST', default='localhost'), 6379)]},
    },
}

CELERY_BROKER_URL = config('CELERY_BROKER_URL', default='redis://localhost:6379/0')
CELERY_RESULT_BACKEND = config('CELERY_RESULT_BACKEND', default='redis://localhost:6379/0')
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
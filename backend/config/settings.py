import os
from pathlib import Path
BASE_DIR=Path(__file__).resolve().parent.parent
SECRET_KEY=os.getenv('SECRET_KEY','local-development-only-change-me-123456789')
DEBUG=os.getenv('DEBUG','1')=='1'
ALLOWED_HOSTS=os.getenv('ALLOWED_HOSTS','localhost,127.0.0.1,backend').split(',')

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    'corsheaders',
    'rest_framework',
    'drf_spectacular',
    'django_filters',

    'restaurant',
]

MIDDLEWARE=[
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware'
]
ROOT_URLCONF='config.urls'
TEMPLATES=[{'BACKEND':'django.template.backends.django.DjangoTemplates','DIRS':[],'APP_DIRS':True,'OPTIONS':{'context_processors':['django.template.context_processors.request','django.contrib.auth.context_processors.auth','django.contrib.messages.context_processors.messages']}}]
WSGI_APPLICATION='config.wsgi.application'
DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3','NAME':BASE_DIR/'db.sqlite3'}}
if os.getenv('DB_HOST'):
    DATABASES={'default':{'ENGINE':'django.db.backends.postgresql','NAME':os.environ['DB_NAME'],'USER':os.environ['DB_USER'],'PASSWORD':os.environ['DB_PASSWORD'],'HOST':os.environ['DB_HOST'],'PORT':os.getenv('DB_PORT','5432')}}
LANGUAGE_CODE='es-pe'
TIME_ZONE='America/Lima'
USE_I18N=True
USE_TZ=True
STATIC_URL='/static/'
STATIC_ROOT=BASE_DIR/'staticfiles'
DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'
CORS_ALLOWED_ORIGINS=os.getenv('CORS_ALLOWED_ORIGINS','http://localhost:5173,http://127.0.0.1:5173').split(',')
REST_FRAMEWORK={'DEFAULT_AUTHENTICATION_CLASSES':['rest_framework_simplejwt.authentication.JWTAuthentication'],'DEFAULT_PERMISSION_CLASSES':['rest_framework.permissions.IsAuthenticated'],'DEFAULT_SCHEMA_CLASS':'drf_spectacular.openapi.AutoSchema','DEFAULT_THROTTLE_CLASSES':['rest_framework.throttling.UserRateThrottle','rest_framework.throttling.AnonRateThrottle'],'DEFAULT_THROTTLE_RATES':{'user':'3000/hour','anon':'100/hour'}}

SPECTACULAR_SETTINGS = {
    'TITLE': 'RestoFlow API',

    'DESCRIPTION': (
        'API REST del sistema de comandas digitales, '
        'cocina KDS y control de mesas para restaurantes.'
    ),

    'VERSION': '1.0.0',

    'ENUM_NAME_OVERRIDES': {

        # Estados de las atenciones.
        'EstadoAtencionEnum': [
            ('OCUPADA', 'Ocupada'),
            ('POR_COBRAR', 'Por cobrar'),
            ('CERRADA', 'Cerrada'),
            ('CANCELADA', 'Cancelada'),
        ],

        # Estados de los platos de una comanda.
        'EstadoDetalleEnum': [
            ('PENDIENTE', 'Pendiente'),
            ('PREPARACION', 'En preparación'),
            ('LISTO', 'Listo'),
        ],

        # Estados permitidos al actualizar el KDS.
        'EstadoActualizacionKDSEnum': [
            ('PREPARACION', 'PREPARACION'),
            ('LISTO', 'LISTO'),
        ],
    },
}

# SEGURIDAD DE AUTENTICACIÓN
LOGIN_MAX_ATTEMPTS = 3

LOGIN_LOCKOUT_SECONDS = 60

SIMPLE_JWT = {
    'TOKEN_OBTAIN_SERIALIZER':
        'restaurant.authentication.LoginSeguroSerializer',
}

# VALIDACIÓN DE CONTRASEÑAS

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': (
            'django.contrib.auth.password_validation.'
            'UserAttributeSimilarityValidator'
        ),
    },
    {
        'NAME': (
            'django.contrib.auth.password_validation.'
            'MinimumLengthValidator'
        ),
        'OPTIONS': {
            'min_length': 10,
        },
    },
    {
        'NAME': (
            'django.contrib.auth.password_validation.'
            'CommonPasswordValidator'
        ),
    },
    {
        'NAME': (
            'django.contrib.auth.password_validation.'
            'NumericPasswordValidator'
        ),
    },
]

# Permitir que el frontend consulte el tiempo de bloqueo.
CORS_EXPOSE_HEADERS = ['Retry-After']


# CONFIGURACIÓN DE DESPLIEGUE HTTPS

if os.getenv('RENDER') == 'true':

    render_hostname = os.getenv(
        'RENDER_EXTERNAL_HOSTNAME'
    )

    if render_hostname:
        ALLOWED_HOSTS.append(render_hostname)

        CSRF_TRUSTED_ORIGINS = [
            f'https://{render_hostname}'
        ]

    SECURE_PROXY_SSL_HEADER = (
        'HTTP_X_FORWARDED_PROTO',
        'https'
    )

    SESSION_COOKIE_SECURE = True

    CSRF_COOKIE_SECURE = True

    SECURE_SSL_REDIRECT = True
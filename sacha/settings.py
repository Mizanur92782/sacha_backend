

from pathlib import Path
from decouple import config   #! for find .env variable
import redis
from datetime import timedelta
# file directory file
BASE_DIR = Path(__file__).resolve().parent.parent



# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = config("SECRET_KEY" ,cast=str)
if not SECRET_KEY:
     raise ValueError("SECRET_KEY environment variable not set")


     
# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = config("DEBUG", cast=bool)
if not DEBUG:
     raise ValueError("DEBUG environment variable not set")

     
     
ALLOWED_HOSTS = config("ALLOWED_HOSTS", cast=lambda v: [s.strip() for s in v.split(',')])
if not ALLOWED_HOSTS:
    raise ValueError("ALLOWED_HOSTS environment variable not set")

    
    
# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # ! third party apps
    'rest_framework',
    'drf_yasg',
    'phonenumber_field',

    #! mizan'r apps
    'authentication',
    'tenant',
    'owner',
    'siteadmin',
    
    
]





#!user request <-----> middleware (check) <-----> view <----> response

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]


#! project urls path
ROOT_URLCONF = 'sacha.urls'



#! for templates
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]



#! # WSGI application for production server

WSGI_APPLICATION = 'sacha.wsgi.application'




#!===================>> password validation ===============>

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'MIN_LENGTH': 9
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
    
]




#!==================>> Database ======================>
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

#! Set for postgreSql
DB_ENGINE = config('DB_ENGINE', default='sqlite')
DB_NAME = config('DB_NAME', default=None)
DB_USER = config('DB_USER', default=None)
DB_PASSWORD = config('DB_PASSWORD', default=None)
DB_HOST = config('DB_HOST', default=None)
DB_PORT = config('DB_PORT', default=None)

#! Only use PostgreSQL if all required vars are available
if DB_ENGINE == 'postgresql' and all([DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT]):
    DATABASES['default'] = {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': DB_NAME,
        'USER': DB_USER,
        'PASSWORD': DB_PASSWORD,
        'HOST': DB_HOST,
        'PORT': DB_PORT,
    }


    
    
    
    
#!==================>> Database ======================>
REDIS_HOST = config('REDIS_HOST', default='localhost')
REDIS_PORT = config('REDIS_PORT', cast=int, default=6379)
REDIS_DB   = config('REDIS_DB', cast=int, default=0)
REDIS_PASSWORD = config('REDIS_PASSWORD', default=None)
    
 


#-------------------------------
# Try connect Docker Redis first
# ------------------------------


try:
    r = redis.StrictRedis(
        host=REDIS_HOST,
        port=REDIS_PORT,
        db=REDIS_DB,
        password=REDIS_PASSWORD,
        socket_connect_timeout=2  # 2 sec timeout
    )
    r.ping()  # check if Redis is alive
    REDIS_URL = f"redis://{REDIS_PASSWORD + '@' if REDIS_PASSWORD else ''}{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}"
except redis.ConnectionError:
    # If Docker Redis not running, fallback to localhost
    REDIS_HOST = 'localhost'
    REDIS_PORT = 6379
    REDIS_DB   = 0
    REDIS_PASSWORD = None
    REDIS_URL = f"redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}"

# ------------------------------
# Django CACHES setting
# ------------------------------
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": REDIS_URL,
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        }
    }
}




#!=================>> Swgger Set for tokens authentication ===========>>
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',  # JWT auth
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',  # Default: Auth required
    ),
}

#! ----------- set for Bearer autheriztion  settings in swagger UI ------------
SWAGGER_SETTINGS = {
    'SECURITY_DEFINITIONS': {
        'Bearer': {
            'type': 'apiKey',
            'name': 'Authorization',
            'in': 'header',
            'description': 'JWT Authorization header using the Bearer scheme. Example: "Bearer <token>"',
        }
    },
    'USE_SESSION_AUTH': False,  # Disable Basic Auth / Session Auth in Swagger that show email and password
}


#!============================== JWT Token settings ==============>>
ACCESS_TOKEN_DAYS = config("ACCESS_TOKEN_DAYS", cast=int)
REFRESH_TOKEN_DAYS = config("REFRESH_TOKEN_DAYS", cast=int)

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(days=ACCESS_TOKEN_DAYS),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=REFRESH_TOKEN_DAYS),

    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    "AUTH_HEADER_TYPES": ("Bearer",),
}





#!=========================> SMTP sittings==========>
EMAIL_BACKEND = config('EMAIL_BACKEND')
EMAIL_HOST = config('EMAIL_HOST')
EMAIL_PORT = config('EMAIL_PORT', cast=int)
EMAIL_USE_TLS = config('EMAIL_USE_TLS', cast=bool)
EMAIL_HOST_USER = config('EMAIL_HOST_USER')
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD')



#!============================= OTP Expire Time ==========
OTP_EXPIRE_TIME = config('OTP_EXPIRE_TIME', cast=int, default=300)  # 5 minutes default






USE_I18N = True        # Translation system enable
USE_L10N = True        # Local format for date/number/currency
USE_TZ = True          # Timezone-aware datetime
TIME_ZONE = 'Asia/Almaty'  # Kazakhstan timezone (UTC+6)



DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Custom User Model
AUTH_USER_MODEL = 'authentication.User'



#!============= > static files setting ==========
STATIC_URL = '/static/'
STATICFILES_DIRS = [
    BASE_DIR / 'static',
]
STATIC_ROOT = BASE_DIR / 'staticfiles'




#!=================> media settings =======
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

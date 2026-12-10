import os
from pathlib import Path
from django.core.exceptions import ImproperlyConfigured
BASE_DIR=Path(__file__).resolve().parent.parent
if (BASE_DIR/'.env').exists():
    for line in (BASE_DIR/'.env').read_text().splitlines():
        if line.strip() and not line.lstrip().startswith('#') and '=' in line:
            k,v=line.split('=',1);os.environ.setdefault(k.strip(),v.strip().strip('"').strip("'"))
DEBUG=os.getenv('DJANGO_DEBUG','1')=='1'
SECRET_KEY=os.getenv('DJANGO_SECRET_KEY','local-development-only-run-setup-to-generate-a-secret')
if not DEBUG and (len(SECRET_KEY)<40 or SECRET_KEY.startswith('local-development')):
    raise ImproperlyConfigured('Set DJANGO_SECRET_KEY to a random secret before production.')
ALLOWED_HOSTS=os.getenv('DJANGO_ALLOWED_HOSTS','127.0.0.1,localhost').split(',')
CSRF_TRUSTED_ORIGINS=[origin.strip() for origin in os.getenv('DJANGO_CSRF_TRUSTED_ORIGINS','').split(',') if origin.strip()]
INSTALLED_APPS=['django.contrib.admin','django.contrib.auth','django.contrib.contenttypes','django.contrib.sessions','django.contrib.messages','django.contrib.staticfiles','obe']
MIDDLEWARE=['django.middleware.security.SecurityMiddleware','django.contrib.sessions.middleware.SessionMiddleware','django.middleware.common.CommonMiddleware','django.middleware.csrf.CsrfViewMiddleware','django.contrib.auth.middleware.AuthenticationMiddleware','django.contrib.messages.middleware.MessageMiddleware','django.middleware.clickjacking.XFrameOptionsMiddleware']
ROOT_URLCONF='config.urls'
TEMPLATES=[{'BACKEND':'django.template.backends.django.DjangoTemplates','DIRS':[BASE_DIR/'templates'],'APP_DIRS':True,'OPTIONS':{'context_processors':['django.template.context_processors.request','django.contrib.auth.context_processors.auth','django.contrib.messages.context_processors.messages','obe.context_processors.access']}}]
WSGI_APPLICATION='config.wsgi.application'
DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3','NAME':Path(os.getenv('DJANGO_SQLITE_PATH',BASE_DIR/'db.sqlite3')),'OPTIONS':{'timeout':30}}}
if os.getenv('DB_ENGINE')=='postgresql':
    DATABASES={'default':{'ENGINE':'django.db.backends.postgresql','NAME':os.environ['DB_NAME'],'USER':os.environ['DB_USER'],'PASSWORD':os.environ['DB_PASSWORD'],'HOST':os.getenv('DB_HOST','localhost'),'PORT':os.getenv('DB_PORT','5432')}}
AUTH_PASSWORD_VALIDATORS=[{'NAME':'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},{'NAME':'django.contrib.auth.password_validation.MinimumLengthValidator'},{'NAME':'django.contrib.auth.password_validation.CommonPasswordValidator'},{'NAME':'django.contrib.auth.password_validation.NumericPasswordValidator'}]
LANGUAGE_CODE='id'
TIME_ZONE='Asia/Jakarta'
USE_I18N=True
USE_TZ=True
STATIC_URL='static/'
STATICFILES_DIRS=[BASE_DIR/'static']
STATIC_ROOT=BASE_DIR/'staticfiles'
DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'
LOGIN_URL='login'
LOGIN_REDIRECT_URL='dashboard'
LOGOUT_REDIRECT_URL='login'
SESSION_COOKIE_HTTPONLY=True
SESSION_COOKIE_SAMESITE='Lax'
if not DEBUG:
    SESSION_COOKIE_SECURE=True
    CSRF_COOKIE_SECURE=True
    SECURE_SSL_REDIRECT=True
DATA_DIR=BASE_DIR/'data'
# CQI disembunyikan sementara di seluruh alur (bimbingan 10 Des 2026). Kode dan data tetap ada.
# Munculkan lagi dengan OBE_SHOW_CQI=1. Superuser tetap bisa membuka /cqi/ untuk pemeriksaan.
OBE_SHOW_CQI=os.getenv('OBE_SHOW_CQI','0')=='1'
# RPS langsung terverifikasi saat diajukan, oleh akun sistem "Aplikasi Verifikator" (bimbingan 10 Des 2026, AR-33/AR-34).
# Matikan dengan OBE_AUTO_VERIFY_RPS=0 untuk memakai alur verifikasi GPM.
OBE_AUTO_VERIFY_RPS=os.getenv('OBE_AUTO_VERIFY_RPS','1')=='1'

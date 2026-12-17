import os
SECRET_KEY=os.environ.get('DJANGO_SECRET_KEY','dev-only-change-me')
DEBUG=os.environ.get('DJANGO_DEBUG','1')=='1'
ALLOWED_HOSTS=['*']
INSTALLED_APPS=['django.contrib.contenttypes','django.contrib.auth','corsheaders','routing_app']
MIDDLEWARE=['corsheaders.middleware.CorsMiddleware','django.middleware.common.CommonMiddleware']
ROOT_URLCONF='config.urls'
CORS_ALLOW_ALL_ORIGINS=True
USE_TZ=True
DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'

from django.urls import path
from routing_app.views import health, plan_route
urlpatterns=[path('api/health/',health),path('api/plan/',plan_route)]

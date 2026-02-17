from django.urls import path
from tenant.views import tenant_home


app_name = "tenant"

urlpatterns = [
    path("", tenant_home, name="home"),
]

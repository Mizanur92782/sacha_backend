from django.urls import path
from siteadmin.views import siteadmin_home


app_name = "siteadmin"

urlpatterns = [
    path("", siteadmin_home, name="home"),
]

from django.urls import path
from owner.views import owner_home


app_name = "owner"

urlpatterns = [
    path("", owner_home, name="home"),
]

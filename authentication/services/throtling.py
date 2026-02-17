from rest_framework.views import APIView
from rest_framework.throttling import UserRateThrottle, AnonRateThrottle
from rest_framework.response import Response


# Custom throttle class for this view
class loginUserThrottle(UserRateThrottle):
    rate = "5/min"  # override the default rate


class loginAnonThrottle(AnonRateThrottle):
    rate = "5/min"

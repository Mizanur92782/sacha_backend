from django.utils.decorators import method_decorator
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.permissions import AllowAny
from rest_framework.parsers import MultiPartParser, FormParser
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from authentication.serializer.login_ser import CustomTokenObtainPairSerializer


@method_decorator(
    name="post",
    decorator=swagger_auto_schema(
        operation_summary="Login",
        operation_description="Authenticate user and return JWT access/refresh tokens.",
        tags=["Authentication"],
        manual_parameters=[
            openapi.Parameter("email", openapi.IN_FORM, type=openapi.TYPE_STRING, required=True),
            openapi.Parameter("password", openapi.IN_FORM, type=openapi.TYPE_STRING, required=True),
        ],
        responses={
            200: openapi.Response(description="Login successful"),
            401: "Invalid credentials",
        },
    ),
)
class MyTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer
    permission_classes = [AllowAny]
    parser_classes = [MultiPartParser, FormParser]
    

    

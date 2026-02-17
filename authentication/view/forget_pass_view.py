from rest_framework import generics, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django.core.cache import cache
import json
import uuid
from authentication.model.user_mod import User
from authentication.services.otp import GENERATE_OTP, MATCH_HASED_OTP
from authentication.utilities.send_email import SEND_OTP_EMAIL
from authentication.serializer.forget_password_ser import PasswordForgetRequestSerializer, ResetPasswordSerializer
from authentication.serializer.signup_ser import OTPVerifySerializer
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi




class PasswordForgetRequestView(generics.GenericAPIView):
    serializer_class = PasswordForgetRequestSerializer
    permission_classes = [AllowAny]
    parser_classes = [MultiPartParser, FormParser]

    @swagger_auto_schema(
        operation_summary="Request Password Reset OTP",
        operation_description="Send password reset OTP to user email.",
        tags=["Authentication"],
        manual_parameters=[
            openapi.Parameter("email", openapi.IN_FORM, type=openapi.TYPE_STRING, required=True),
        ],
        responses={
            200: openapi.Response(description="OTP sent"),
            404: "User not found",
            400: "Validation error",
        },
    )
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]

        if not User.objects.filter(email=email).exists():
            return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

        otp = GENERATE_OTP()
        
        # Save OTP to cache
        from authentication.services.otp import HASH_OTP
        from django.conf import settings
        data = {"otp": HASH_OTP(otp)}
        cache.set(
            key=f"password_forget:{email}",
            value=json.dumps(data),
            timeout=settings.OTP_EXPIRE_TIME,
        )
        
        SEND_OTP_EMAIL("Short time OTP to Retrieve password of Your Catestial",email, otp)

        return Response({"message": f"Short time OTP sent to {email}"}, status=status.HTTP_200_OK)

        
class PasswordForgetVerifyOTPView(generics.GenericAPIView):
    serializer_class = OTPVerifySerializer
    permission_classes = [AllowAny]
    parser_classes = [MultiPartParser, FormParser]
    
    @swagger_auto_schema(
        operation_summary="Verify Password Reset OTP",
        operation_description="Verify OTP and return reset token.",
        tags=["Authentication"],
        manual_parameters=[
            openapi.Parameter("email", openapi.IN_FORM, type=openapi.TYPE_STRING, required=True),
            openapi.Parameter("otp", openapi.IN_FORM, type=openapi.TYPE_STRING, required=True),
        ],
        responses={
            200: openapi.Response(description="OTP verified"),
            400: "Invalid OTP / OTP expired",
        },
    )
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]
        otp = serializer.validated_data["otp"]

        cached_data = cache.get(f"password_forget:{email}")
        if not cached_data:
            return Response({"error": "OTP expired"}, status=status.HTTP_400_BAD_REQUEST)

        data = json.loads(cached_data)
        if not MATCH_HASED_OTP(otp, data["otp"]):
            return Response({"error": "Invalid OTP"}, status=status.HTTP_400_BAD_REQUEST)

        reset_token = str(uuid.uuid4())
        cache.set(
            f"password_reset_token:{reset_token}",
            email,
            timeout=300,
        )
        cache.delete(f"password_forget:{email}")

        return Response(
            {
                "reset_token": reset_token,
                "message": "OTP verified",
            },
            status=status.HTTP_200_OK,
        )


class ResetPasswordView(generics.GenericAPIView):
    serializer_class = ResetPasswordSerializer
    permission_classes = [AllowAny]
    parser_classes = [MultiPartParser, FormParser]

    @swagger_auto_schema(
        operation_summary="Reset Password",
        operation_description="Reset password with a valid reset token.",
        tags=["Authentication"],
        manual_parameters=[
            openapi.Parameter("reset_token", openapi.IN_FORM, type=openapi.TYPE_STRING, required=True),
            openapi.Parameter("new_password", openapi.IN_FORM, type=openapi.TYPE_STRING, required=True),
        ],
        responses={
            200: openapi.Response(description="Password reset successful"),
            400: "Invalid token / validation error",
        },
    )
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        reset_token = serializer.validated_data["reset_token"]
        new_password = serializer.validated_data["new_password"]

        email = cache.get(f"password_reset_token:{reset_token}")
        if not email:
            return Response({"error": "Invalid token"}, status=status.HTTP_400_BAD_REQUEST)

        user = User.objects.get(email=email)
        user.set_password(new_password)
        user.save()

        cache.delete(f"password_reset_token:{reset_token}")

        return Response({"message": "Password reset successful"}, status=status.HTTP_200_OK)

        

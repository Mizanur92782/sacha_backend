from rest_framework import generics, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django.core.cache import cache
from django.db import transaction, IntegrityError
from rest_framework_simplejwt.tokens import RefreshToken
import json
import os
from authentication.model.user_mod import User
from authentication.model.profile_mod import Profile
from authentication.serializer.signup_ser import OTPVerifySerializer, RegisterRequestSerializer
from authentication.services.otp import SAVE_SIGNUP_DATA,GENERATE_OTP,MATCH_HASED_OTP
from authentication.utilities.send_email import SEND_OTP_EMAIL
from authentication.services.user_create import UserCreation
from authentication.services.profile_create import ProfileCreation
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from authentication.utilities.choices import UserRole
from  pro_utilities.custom_responser import custome_success_response

class RegisterRequestView(generics.GenericAPIView):
    serializer_class = RegisterRequestSerializer
    permission_classes = [AllowAny]
    parser_classes = [MultiPartParser, FormParser]

    @swagger_auto_schema(
        operation_summary="Request Signup OTP",
        operation_description="Validate registration data and send OTP to email.",
        tags=["Authentication"],
        manual_parameters=[
            openapi.Parameter(
                "role",
                openapi.IN_FORM,
                type=openapi.TYPE_STRING,
                required=True,
                enum=[choice[0] for choice in UserRole.choices], 
                default=UserRole.TENANT,
                description="User role (dropdown)",
            ),
            openapi.Parameter("first_name", openapi.IN_FORM, type=openapi.TYPE_STRING, required=True),
            openapi.Parameter("last_name", openapi.IN_FORM, type=openapi.TYPE_STRING, required=True),
            openapi.Parameter("email", openapi.IN_FORM, type=openapi.TYPE_STRING, required=True),
            openapi.Parameter("phone_number", openapi.IN_FORM, type=openapi.TYPE_STRING, required=True),
           
            openapi.Parameter("password", openapi.IN_FORM, type=openapi.TYPE_STRING, required=True),
            openapi.Parameter("password2", openapi.IN_FORM, type=openapi.TYPE_STRING, required=True),
        ],
        responses={
            200: openapi.Response(description="OTP sent"),
            409: "User already exists",
            400: "Validation error",
        },
    )
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]

        if User.objects.filter(email=email).exists():
            return Response({"error": "User already exists"}, status=status.HTTP_409_CONFLICT)

        #!========= Sent OTP
        #!========= Sent OTP
        try:
            otp = GENERATE_OTP()
            
            # Convert PhoneNumber to string for serialization/cache
            safe_data = serializer.validated_data.copy()
            if "phone_number" in safe_data:
                safe_data["phone_number"] = str(safe_data["phone_number"])
            
            SAVE_SIGNUP_DATA(email, otp, safe_data)
            SEND_OTP_EMAIL("Short time OTP to Registration at Catestial", email, otp)

        except Exception as e:
            raise Exception("There is an issue in OTP sending: " + str(e))



            
        return Response({"message": f"Short time OTP sent to {email}"}, status=status.HTTP_200_OK)


        
class ProfileRegisterVerifyOTPView(generics.GenericAPIView):
    serializer_class = OTPVerifySerializer
    permission_classes = [AllowAny]
    parser_classes = [MultiPartParser, FormParser]
    
    @swagger_auto_schema(
        operation_summary="Verify Signup OTP",
        operation_description="Verify OTP and create user profile.",
        tags=["Authentication"],
        manual_parameters=[
            openapi.Parameter("email", openapi.IN_FORM, type=openapi.TYPE_STRING, required=True),
            openapi.Parameter("otp", openapi.IN_FORM, type=openapi.TYPE_STRING, required=True),
        ],
        responses={
            201: openapi.Response(description="Profile created successfully"),
            400: "Invalid OTP / expired OTP",
            500: "Server error",
        },
    )
    def post(self, request):
        # -------------------- Validate request --------------------
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        #! Get email and OTP
        email = serializer.validated_data["email"]
        otp = serializer.validated_data["otp"]
        
        
        
        task = "register"

        # -------------------- Get OTP from cache --------------------
        cached_data = cache.get(f"{task}:{email}")
        
        #print_debug_message(f"cached_data: {cached_data}")
        
        if not cached_data:
            return Response(
                {"error": "OTP not found or expired"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        #! catching data
        data = json.loads(cached_data)

        # -------------------- Verify OTP --------------------
        if not MATCH_HASED_OTP(otp, data["otp"]):
            return Response(
                {"error": "Invalid OTP"},
                status=status.HTTP_400_BAD_REQUEST,
            )

            
            
        # -------------------- Create User & Profile --------------------
        try:
            with transaction.atomic():
                #! User creation & profile
                created_user = UserCreation(data)
                profile = ProfileCreation(data, created_user)

        except IntegrityError as e:
            return Response(
                {
                    "error": "User or profile already exists",
                    "details": str(e),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        except Exception as e:
            return Response(
                {
                    "error": "Something went wrong while creating the account",
                    "details": str(e),
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        # -------------------- Cleanup OTP --------------------
        cache.delete(f"{task}:{email}")

        # -------------------- Generate JWT --------------------
        refresh = RefreshToken.for_user(created_user)

        # -------------------- Response --------------------
        response_data = {
            "user": {
                "id": created_user.id,
                "email": created_user.email,
                
            },
            "profile": {
                "first_name": profile.first_name,
                "last_name" : profile.last_name, 
                "phone_number" : str(profile.phone_number)
                
                
            },
            "tokens": {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
            },
        }


        
        return custome_success_response(
            data_title="profile",
            data=response_data,
            message="Profile created successfully",
            status_code=status.HTTP_201_CREATED,
        )
        
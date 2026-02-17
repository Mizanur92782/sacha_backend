from django.urls import path, include
from rest_framework_simplejwt.views import TokenRefreshView
from rest_framework.routers import DefaultRouter
from authentication.view.forget_pass_view import PasswordForgetRequestView, PasswordForgetVerifyOTPView, ResetPasswordView
from authentication.view.logout_view import LogoutView
from authentication.view.loing_view import MyTokenObtainPairView
from authentication.view.password_change import ChangePasswordView
from authentication.view.signup_view import ProfileRegisterVerifyOTPView, RegisterRequestView



router = DefaultRouter()
#router.register(r'profile',CustomerProfileViewSet, basename='customer')


urlpatterns = [
    # ===================================
    # Auth Routes (JWT / Normal Login)
    # ===================================
    path('login/', MyTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('refresh_token/', TokenRefreshView.as_view(), name='token_refresh'),

    # ===================================
    # Registration with OTP
    # ===================================
    path("signup/", RegisterRequestView.as_view()),
    path("signup/verify-otp/", ProfileRegisterVerifyOTPView.as_view()),

    # ===================================
    # Password Reset
    # ===================================
    path("password_forget/request-otp/", PasswordForgetRequestView.as_view()),
    path("password_forget/verify-otp/", PasswordForgetVerifyOTPView.as_view()),
    path("password_reset/", ResetPasswordView.as_view()),
    path("change-password/", ChangePasswordView.as_view(), name="change-password"),
    
    #======================== customer profile
     #path('cutomer/', include(router.urls)),
     
]

from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework_simplejwt.authentication import JWTAuthentication
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from authentication.serializer.pass_change import ChangeProfilePasswordSerializer


class ChangePasswordView(generics.UpdateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    serializer_class = ChangeProfilePasswordSerializer
    parser_classes = [MultiPartParser, FormParser]

    def get_object(self):
        return self.request.user

    @swagger_auto_schema(
        operation_summary="Change Password",
        operation_description="Change password for authenticated user.",
        tags=["Authentication"],
        manual_parameters=[
            openapi.Parameter("new_password", openapi.IN_FORM, type=openapi.TYPE_STRING, required=True),
            openapi.Parameter("confirm_password", openapi.IN_FORM, type=openapi.TYPE_STRING, required=True),
        ],
        responses={
            200: openapi.Response(description="Password changed successfully"),
            400: "Validation error",
            401: "Unauthorized",
        },
    )
    def update(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)

        user = self.get_object()
        user.set_password(serializer.validated_data['new_password'])
        user.save()

        return Response({"detail": "Password changed successfully"})
        

from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["email"] = user.email
        token["user_id"] = user.id
        return token

    def validate(self, attrs):
        data = super().validate(attrs)

        data["user"] = {
            "id": self.user.id,
            "email": self.user.email,
        }

        # Check if the user is a superuser
        data["profile"] = {
            "first_name": self.user.profile.first_name,
            "last_name": self.user.profile.last_name,
            "phone_number": str(self.user.profile.phone_number),
        }

        return data
        
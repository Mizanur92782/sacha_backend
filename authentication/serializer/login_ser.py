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
        if self.user.is_superuser :
            data["role"] = "superuser"
        elif self.user.is_staff:
            data["role"] = "staff"
        # Otherwise, return customer profile safely
        elif hasattr(self.user, 'customer'):
            customer = self.user.customer
            data["role"] = "customer"
            data["profile"] = {
                "id": customer.id,
                "name": customer.name,
                "horoscope": customer.horoscope,
                "profile_image": customer.profile_image.url if customer.profile_image else None,
                "date_of_birth": customer.date_of_birth,
                "clock_period": customer.clock_period,
                "country": customer.country.id if customer.country else None,
                "city": customer.city.id if customer.city else None,
                "birth_place": customer.birth_place,
            }
        else:
            # User is not superuser but also has no customer
            data["profile"] = None

        return data
        
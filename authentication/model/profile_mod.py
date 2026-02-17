from django.db import models
from authentication.model.user_mod import User
from phonenumber_field.modelfields import PhoneNumberField
from authentication.utilities.choices import UserRole







#! ==================== customer =================
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.TENANT,
    )
    dp_image =  models.ImageField(upload_to='tenant_dp/',null=True,blank=True)
    first_name = models.CharField(max_length=20)
    last_name = models.CharField(max_length=20)
    phone_number = PhoneNumberField(unique=True)
    create_at = models.DateTimeField(auto_now_add=True)

    
    def __str__(self):
        return f"{self.first_name} {self.last_name}"
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

from django.db import models
from authentication.model.user_mod import User
from phonenumber_field.modelfields import PhoneNumberField
from tenant.app_utility.choices import ProfessionChoices


class TenantGuarantee(models.Model):
  user = models.ForeignKey(User, related_name="tenant_guarantee", on_delete=models.CASCADE)
  first_name = models.CharField(max_length=100)
  last_name = models.CharField(max_length=100)
  email = models.EmailField()
  phone_number = PhoneNumberField()
  professional_situation = models.CharField(max_length=100, choices=ProfessionChoices.choices, null=True, blank=True)
  net_income = models.IntegerField(default=0)
  
  def __str__(self):
    return f"{self.first_name} {self.last_name}"
    
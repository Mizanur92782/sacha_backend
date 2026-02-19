from django.db import models
from authentication.model.user_mod import User
from tenant.app_utility.choices import ProfessionChoices

class TenantFile(models.Model):
  user = models.ForeignKey(User,related_name="tenant_file",on_delete=models.CASCADE)
  profession = models.CharField(max_length=100,choices=ProfessionChoices.choices,null=True,blank=True)
  net_monthly_income  = models.IntegerField(default=0)
  about = models.TextField(null=True,blank=True)
  

  def __str__(self):
        return 

        
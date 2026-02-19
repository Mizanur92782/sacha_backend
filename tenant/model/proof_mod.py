from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class TenantDocument(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    identity_doc = models.FileField(
        upload_to='tenant_documents/identity/',
        null=True,
        blank=True
    )
    proof_income = models.FileField(
        upload_to='tenant_documents/income/',
        null=True,
        blank=True
    )
    proof_profession = models.FileField(
        upload_to='tenant_documents/profession/',
        null=True,
        blank=True
    )
    proof_address = models.FileField(
        upload_to='tenant_documents/address/',
        null=True,
        blank=True
    )
    payslip = models.FileField(
        upload_to='tenant_documents/payslip/',
        null=True,
        blank=True
    )
    text_notice = models.FileField(
        upload_to='tenant_documents/notice/',
        null=True,
        blank=True
    )
    
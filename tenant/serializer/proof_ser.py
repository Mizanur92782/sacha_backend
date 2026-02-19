from rest_framework import serializers
from tenant.model.proof_mod import TenantDocument


class TenantProofSerializer(serializers.ModelSerializer):
    user = serializers.HiddenField(default=serializers.CurrentUserDefault())

    identity_doc = serializers.FileField(required=False, allow_null=True)
    proof_income = serializers.FileField(required=False, allow_null=True)
    proof_profession = serializers.FileField(required=False, allow_null=True)
    proof_address = serializers.FileField(required=False, allow_null=True)
    payslip = serializers.FileField(required=False, allow_null=True)
    text_notice = serializers.FileField(required=False, allow_null=True)
    
    class Meta:
        model = TenantDocument
        fields = [
            'id',
            'user',
            'identity_doc',
            'proof_income',
            'proof_profession',
            'proof_address',
            'payslip',
            'text_notice'
        ]

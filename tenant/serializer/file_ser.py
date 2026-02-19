from rest_framework import serializers
from tenant.model.file_mod import TenantFile
from tenant.app_utility.choices import ProfessionChoices


class TenantFileSerializer(serializers.ModelSerializer):
    # Auto capture logged-in user (not required from frontend)
    user = serializers.HiddenField(default=serializers.CurrentUserDefault())

    profession = serializers.ChoiceField(choices=ProfessionChoices)
    net_monthly_income = serializers.IntegerField()
    about = serializers.CharField(
        required=False,
        allow_blank=True,
        allow_null=True
    )
    
    class Meta:
        model = TenantFile
        fields = [
            'id',
            'user',
            'profession',
            'net_monthly_income',
            'about'
        ]
        
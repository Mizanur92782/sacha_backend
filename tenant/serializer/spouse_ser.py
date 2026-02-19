from rest_framework import serializers
from tenant.model.spouse_mod import TenantSpouse
from tenant.app_utility.choices import ProfessionChoices


class TenantSpouseSerializer(serializers.ModelSerializer):
    user = serializers.HiddenField(default=serializers.CurrentUserDefault())

    first_name = serializers.CharField(max_length=100)
    last_name = serializers.CharField(max_length=100)
    email = serializers.EmailField()
    phone_number = serializers.CharField()
    professional_situation = serializers.ChoiceField(
        choices=ProfessionChoices,
        required=False,
        allow_blank=True,
        allow_null=True
    )
    net_income = serializers.IntegerField()
    
    class Meta:
        model = TenantSpouse
        fields = [
            'id',
            'user',
            'first_name',
            'last_name',
            'email',
            'phone_number',
            'professional_situation',
            'net_income'
        ]

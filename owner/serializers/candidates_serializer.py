# owner/serializers/candidates_serializer.py
from django.contrib.auth import get_user_model
from rest_framework import serializers

from owner.models import OwnerCandidateState, CandidateStatus, ContactChannel

User = get_user_model()


class OwnerCandidateStateSerializer(serializers.ModelSerializer):
    class Meta:
        model = OwnerCandidateState
        fields = [
            "id",
            "owner",
            "candidate",
            "status",
            "contacted_at",
            "contact_channel",
            "note",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "owner", "created_at", "updated_at", "contacted_at"]


class CandidateListItemSerializer(serializers.Serializer):
    """
    UI Tenant Directory list row:
    - candidate basic info + owner-specific status
    """
    candidate_id = serializers.IntegerField()
    email = serializers.EmailField()
    first_name = serializers.CharField(allow_blank=True, required=False)
    last_name = serializers.CharField(allow_blank=True, required=False)
    full_name = serializers.CharField(allow_blank=True, required=False)
    dp_image = serializers.CharField(allow_blank=True, required=False)

    status = serializers.ChoiceField(choices=CandidateStatus.choices)
    contacted_at = serializers.DateTimeField(allow_null=True)
    contact_channel = serializers.ChoiceField(choices=ContactChannel.choices, allow_null=True)

    # Optional UI fields (tenant side may provide later)
    professional_situation = serializers.CharField(allow_blank=True, required=False)

    def to_representation(self, instance):
        """
        instance will be dict built in service (merged tenant + state)
        """
        return super().to_representation(instance)


class CandidateContactActionSerializer(serializers.Serializer):
    channel = serializers.ChoiceField(choices=ContactChannel.choices, required=False, allow_null=True)
    note = serializers.CharField(required=False, allow_blank=True)

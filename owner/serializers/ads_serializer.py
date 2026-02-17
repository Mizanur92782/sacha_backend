# owner/serializers/ads_serializer.py

from rest_framework import serializers
from owner.models.ads_model import (
    Amenity,
    AdServiceTag,
    AdDraft,
    Ad,
    AdImage,
    AdStatus,
    AdStep,
)


# -----------------------------
# Master serializers
# -----------------------------

class AmenitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Amenity
        fields = ["id", "name", "slug", "is_active"]
        read_only_fields = ["id", "slug"]


class AdServiceTagSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdServiceTag
        fields = ["id", "name", "slug", "is_active"]
        read_only_fields = ["id", "slug"]


# -----------------------------
# Image serializer (upload)
# -----------------------------

class AdImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdImage
        fields = [
            "id",
            "draft",
            "ad",
            "image",
            "alt_text",
            "caption",
            "is_primary",
            "sort_order",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def validate(self, attrs):
        """
        Must attach image to exactly one target: draft OR ad.
        """
        draft = attrs.get("draft", getattr(self.instance, "draft", None))
        ad = attrs.get("ad", getattr(self.instance, "ad", None))

        if bool(draft) == bool(ad):
            raise serializers.ValidationError("Provide exactly one of: draft or ad.")
        return attrs


# -----------------------------
# Draft serializers
# -----------------------------

class AdDraftListSerializer(serializers.ModelSerializer):
    """
    For listing drafts quickly (My Ads Drafts)
    """
    class Meta:
        model = AdDraft
        fields = [
            "id",
            "status",
            "current_step",
            "title",
            "city",
            "postal_code",
            "rent",
            "monthly_charges",
            "available_from",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class AdDraftDetailSerializer(serializers.ModelSerializer):
    """
    Full draft detail for wizard populate.
    Includes nested tags/amenities/images.
    """
    service_tags = AdServiceTagSerializer(many=True, read_only=True)
    amenities = AmenitySerializer(many=True, read_only=True)
    images = AdImageSerializer(many=True, read_only=True)

    # write via IDs
    service_tag_ids = serializers.PrimaryKeyRelatedField(
        queryset=AdServiceTag.objects.filter(is_active=True),
        many=True,
        write_only=True,
        required=False,
        source="service_tags",
    )
    amenity_ids = serializers.PrimaryKeyRelatedField(
        queryset=Amenity.objects.filter(is_active=True),
        many=True,
        write_only=True,
        required=False,
        source="amenities",
    )

    class Meta:
        model = AdDraft
        fields = [
            "id",
            "owner",
            "status",
            "current_step",
            "step_info_completed",
            "step_details_completed",
            "step_photos_completed",
            "step_services_completed",

            # Step-1
            "title",
            "description",
            "address",
            "display_address",
            "show_exact_address",
            "city",
            "postal_code",
            "property_type",
            "rental_type",
            "available_from",
            "rent",
            "monthly_charges",
            "deposit",

            # Step-2
            "surface_sqm",
            "floor",
            "built_year",
            "rooms",
            "pieces",
            "dpe",
            "ghg",
            "furnished",
            "bedrooms",
            "bathrooms",
            "orientation",
            "latitude",
            "longitude",

            # Step-4
            "rent_guarantee_insurance",
            "service_tags",
            "amenities",
            "service_tag_ids",
            "amenity_ids",

            # images
            "images",

            # moderation
            "admin_note",

            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "owner",
            "status",
            "current_step",
            "step_info_completed",
            "step_details_completed",
            "step_photos_completed",
            "step_services_completed",
            "service_tags",
            "amenities",
            "images",
            "created_at",
            "updated_at",
        ]


# -----------------------------
# Step-wise update serializers
# -----------------------------

class AdDraftStep1Serializer(serializers.ModelSerializer):
    """
    Step-1: Information
    """
    class Meta:
        model = AdDraft
        fields = [
            "title",
            "description",
            "address",
            "display_address",
            "show_exact_address",
            "city",
            "postal_code",
            "property_type",
            "rental_type",
            "available_from",
            "rent",
            "monthly_charges",
            "deposit",
        ]

    def validate(self, attrs):
        # Basic required checks for step-1 (you can adjust)
        title = attrs.get("title", None)
        if title is not None and not title.strip():
            raise serializers.ValidationError({"title": "Title cannot be empty."})
        return attrs


class AdDraftStep2Serializer(serializers.ModelSerializer):
    """
    Step-2: Details
    """
    class Meta:
        model = AdDraft
        fields = [
            "surface_sqm",
            "floor",
            "built_year",
            "rooms",
            "pieces",
            "dpe",
            "ghg",
            "furnished",
            "bedrooms",
            "bathrooms",
            "orientation",
            "latitude",
            "longitude",
        ]


class AdDraftStep4Serializer(serializers.ModelSerializer):
    """
    Step-4: Services
    """
    service_tag_ids = serializers.PrimaryKeyRelatedField(
        queryset=AdServiceTag.objects.filter(is_active=True),
        many=True,
        required=False,
        source="service_tags",
    )
    amenity_ids = serializers.PrimaryKeyRelatedField(
        queryset=Amenity.objects.filter(is_active=True),
        many=True,
        required=False,
        source="amenities",
    )

    class Meta:
        model = AdDraft
        fields = [
            "rent_guarantee_insurance",
            "service_tag_ids",
            "amenity_ids",
        ]


# -----------------------------
# Create draft serializer
# -----------------------------

class AdDraftCreateSerializer(serializers.ModelSerializer):
    """
    Create a draft (usually before step updates).
    We do NOT allow owner from client; set it in view as request.user.
    """
    class Meta:
        model = AdDraft
        fields = ["id"]
        read_only_fields = ["id"]


# -----------------------------
# Ad serializers
# -----------------------------

class AdListSerializer(serializers.ModelSerializer):
    """
    For My Ads list / public listings (depending on view filter).
    Includes primary image + tags (read only).
    """
    service_tags = AdServiceTagSerializer(many=True, read_only=True)
    amenities = AmenitySerializer(many=True, read_only=True)
    images = AdImageSerializer(many=True, read_only=True)

    class Meta:
        model = Ad
        fields = [
            "id",
            "owner",
            "status",

            "title",
            "description",
            "display_address",
            "show_exact_address",
            "city",
            "postal_code",

            "property_type",
            "rental_type",
            "available_from",

            "rent",
            "monthly_charges",
            "deposit",

            "surface_sqm",
            "rooms",
            "pieces",
            "floor",
            "built_year",

            "dpe",
            "ghg",
            "furnished",
            "bedrooms",
            "bathrooms",
            "orientation",

            "rent_guarantee_insurance",
            "service_tags",
            "amenities",
            "images",

            "posted_at",
            "paused_at",
            "archived_at",

            "total_views",
            "total_applications",

            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class AdDetailSerializer(AdListSerializer):
    """
    Same as list but kept separate for future expansion.
    """
    pass


# -----------------------------
# Publish serializer (Draft -> Ad)
# -----------------------------

class AdPublishSerializer(serializers.Serializer):
    """
    Use in a publish action:
    - validates draft is ready
    - view/service creates Ad and copies data
    """
    draft_id = serializers.IntegerField()

    def validate_draft_id(self, value):
        try:
            draft = AdDraft.objects.get(id=value)
        except AdDraft.DoesNotExist:
            raise serializers.ValidationError("Draft not found.")
        if not draft.is_ready_to_post:
            raise serializers.ValidationError("Draft is not ready to post (complete all steps).")
        return value

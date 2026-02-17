from django.db import transaction
from django.db.models import F
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser

from owner.models.ads_model import (
    AdDraft,
    Ad,
    AdImage,
    AdStatus,
    AdStep,
)

from owner.serializers.ads_serializer import (
    AdDraftCreateSerializer,
    AdDraftListSerializer,
    AdDraftDetailSerializer,
    AdDraftStep1Serializer,
    AdDraftStep2Serializer,
    AdDraftStep4Serializer,
    AdImageSerializer,
    AdListSerializer,
    AdDetailSerializer,
)


# -------------------------
# Permissions
# -------------------------

class IsOwnerUser(IsAuthenticated):
    """
    Owner-only access (supports both: profile.role OR is_staff shortcut if needed)
    """
    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False

        # Staff can access for support/debug
        if request.user.is_staff:
            return True

        # If your project has profile.role
        role = getattr(getattr(request.user, "profile", None), "role", None)
        if role is None:
            # If no role system exists yet, allow authenticated (you can tighten later)
            return True

        return str(role).lower() in ["owner", "landlord"]


class IsStaffOnly(IsAuthenticated):
    def has_permission(self, request, view):
        return super().has_permission(request, view) and bool(request.user.is_staff)


# -------------------------
# Draft ViewSet (Owner)
# -------------------------

class AdDraftViewSet(viewsets.ModelViewSet):
    """
    /owner/ad-drafts/
    """
    permission_classes = [IsOwnerUser]
    parser_classes = [MultiPartParser, FormParser]

    def get_queryset(self):
        # owners only see their own drafts; staff can see all
        qs = AdDraft.objects.all().order_by("-updated_at")
        if self.request.user.is_staff:
            return qs
        return qs.filter(owner=self.request.user)

    def get_serializer_class(self):
        if self.action == "create":
            return AdDraftCreateSerializer
        if self.action in ["list"]:
            return AdDraftListSerializer
        if self.action in ["retrieve"]:
            return AdDraftDetailSerializer
        return AdDraftDetailSerializer

    def perform_create(self, serializer):
        # Create empty draft; step updates fill it
        serializer.save(owner=self.request.user)

    # -------- Step-wise updates --------

    @action(detail=True, methods=["patch"], url_path="step-1")
    def step_1(self, request, pk=None):
        draft = self.get_object()
        ser = AdDraftStep1Serializer(draft, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()

        # mark step completion + move step forward
        draft.step_info_completed = True
        draft.current_step = max(draft.current_step, AdStep.DETAILS)
        draft.save(update_fields=["step_info_completed", "current_step", "updated_at"])

        return Response(AdDraftDetailSerializer(draft).data)

    @action(detail=True, methods=["patch"], url_path="step-2")
    def step_2(self, request, pk=None):
        draft = self.get_object()
        ser = AdDraftStep2Serializer(draft, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()

        draft.step_details_completed = True
        draft.current_step = max(draft.current_step, AdStep.PHOTOS)
        draft.save(update_fields=["step_details_completed", "current_step", "updated_at"])

        return Response(AdDraftDetailSerializer(draft).data)

    @action(detail=True, methods=["patch"], url_path="step-4")
    def step_4(self, request, pk=None):
        draft = self.get_object()
        ser = AdDraftStep4Serializer(draft, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()

        draft.step_services_completed = True
        draft.current_step = max(draft.current_step, AdStep.COMPLETED)
        draft.save(update_fields=["step_services_completed", "current_step", "updated_at"])

        return Response(AdDraftDetailSerializer(draft).data)

    # -------- Images (Step-3) --------

    @action(detail=True, methods=["post"], url_path="images", parser_classes=[MultiPartParser, FormParser])
    def upload_image(self, request, pk=None):
        """
        POST /owner/ad-drafts/{id}/images/
        form-data: image, alt_text?, caption?, is_primary?, sort_order?
        """
        draft = self.get_object()

        payload = request.data.copy()
        payload["draft"] = str(draft.id)
        payload.pop("ad", None)

        ser = AdImageSerializer(data=payload)
        ser.is_valid(raise_exception=True)
        img = ser.save()

        # mark photos completed if at least 1 image exists
        if not draft.step_photos_completed and draft.images.exists():
            draft.step_photos_completed = True
            draft.current_step = max(draft.current_step, AdStep.SERVICES)
            draft.save(update_fields=["step_photos_completed", "current_step", "updated_at"])

        return Response(AdImageSerializer(img).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["delete"], url_path=r"images/(?P<image_id>\d+)")
    def delete_image(self, request, pk=None, image_id=None):
        draft = self.get_object()
        try:
            img = draft.images.get(id=image_id)
        except AdImage.DoesNotExist:
            return Response({"detail": "Image not found"}, status=status.HTTP_404_NOT_FOUND)

        img.delete()

        # if no images remain, set step_photos_completed False
        if not draft.images.exists():
            draft.step_photos_completed = False
            draft.current_step = min(draft.current_step, AdStep.PHOTOS)
            draft.save(update_fields=["step_photos_completed", "current_step", "updated_at"])

        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"], url_path=r"images/(?P<image_id>\d+)/primary")
    def set_primary_image(self, request, pk=None, image_id=None):
        draft = self.get_object()
        try:
            img = draft.images.get(id=image_id)
        except AdImage.DoesNotExist:
            return Response({"detail": "Image not found"}, status=status.HTTP_404_NOT_FOUND)

        img.is_primary = True
        img.save()
        return Response({"detail": "Primary image set"}, status=status.HTTP_200_OK)

    # -------- Publish (Draft -> Ad) --------

    @action(detail=True, methods=["post"], url_path="publish")
    def publish(self, request, pk=None):
        """
        Create final Ad from draft.
        Default status: PENDING (admin must approve to make it public).
        """
        draft = self.get_object()

        if not draft.is_ready_to_post:
            return Response(
                {"detail": "Draft is not ready. Complete Step-1, Step-2, upload photos, and Step-4."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            # create Ad (status PENDING)
            ad = Ad.objects.create(
                owner=draft.owner,
                status=AdStatus.PENDING,

                title=draft.title,
                description=draft.description,

                address=draft.address,
                display_address=draft.display_address,
                show_exact_address=draft.show_exact_address,

                city=draft.city,
                postal_code=draft.postal_code,

                property_type=draft.property_type,
                rental_type=draft.rental_type,
                available_from=draft.available_from,

                rent=draft.rent,
                monthly_charges=draft.monthly_charges,
                deposit=draft.deposit,

                surface_sqm=draft.surface_sqm,
                floor=draft.floor,
                built_year=draft.built_year,

                rooms=draft.rooms,
                pieces=draft.pieces,

                dpe=draft.dpe,
                ghg=draft.ghg,

                furnished=draft.furnished,
                bedrooms=draft.bedrooms,
                bathrooms=draft.bathrooms,
                orientation=draft.orientation,

                latitude=draft.latitude,
                longitude=draft.longitude,

                rent_guarantee_insurance=draft.rent_guarantee_insurance,
                admin_note=draft.admin_note,
            )

            # copy M2M
            ad.service_tags.set(draft.service_tags.all())
            ad.amenities.set(draft.amenities.all())

            # copy images: create new rows linked to Ad
            for img in draft.images.all().order_by("sort_order", "-created_at"):
                AdImage.objects.create(
                    ad=ad,
                    image=img.image,
                    alt_text=img.alt_text,
                    caption=img.caption,
                    is_primary=img.is_primary,
                    sort_order=img.sort_order,
                )

            # finalize draft
            draft.status = AdStatus.ARCHIVED
            draft.current_step = AdStep.COMPLETED
            draft.save(update_fields=["status", "current_step", "updated_at"])

        return Response(AdDetailSerializer(ad).data, status=status.HTTP_201_CREATED)


# -------------------------
# Owner Ads (Owner)
# -------------------------

class OwnerAdViewSet(viewsets.ReadOnlyModelViewSet):
    """
    /owner/ads/
    Owner sees ALL their ads (pending/active/paused/rejected/archived)
    """
    permission_classes = [IsOwnerUser]

    def get_queryset(self):
        qs = Ad.objects.all().order_by("-created_at")
        if self.request.user.is_staff:
            return qs
        return qs.filter(owner=self.request.user)

    def get_serializer_class(self):
        if self.action == "retrieve":
            return AdDetailSerializer
        return AdListSerializer

    @action(detail=True, methods=["post"], url_path="increment-view", permission_classes=[AllowAny])
    def increment_view(self, request, pk=None):
        """
        Optional: If you want to count views.
        This endpoint can be used on public detail page as well.
        """
        ad = self.get_object()
        Ad.objects.filter(pk=ad.pk).update(total_views=F("total_views") + 1)
        ad.refresh_from_db()
        return Response({"id": ad.id, "total_views": ad.total_views}, status=status.HTTP_200_OK)


# -------------------------
# Public Ads (Anyone)
# -------------------------

class PublicAdViewSet(viewsets.ReadOnlyModelViewSet):
    """
    /public/ads/
    Public can see only ACTIVE ads.
    """
    permission_classes = [AllowAny]

    def get_queryset(self):
        return Ad.objects.filter(status=AdStatus.ACTIVE).order_by("-posted_at", "-created_at")

    def get_serializer_class(self):
        if self.action == "retrieve":
            return AdDetailSerializer
        return AdListSerializer


# -------------------------
# Admin moderation (Staff)
# -------------------------

class AdminAdModerationViewSet(viewsets.GenericViewSet):
    """
    /admin/ads/{id}/approve/
    /admin/ads/{id}/reject/
    """
    permission_classes = [IsStaffOnly]
    queryset = Ad.objects.all().order_by("-created_at")
    serializer_class = AdDetailSerializer

    @action(detail=True, methods=["post"], url_path="approve")
    def approve(self, request, pk=None):
        ad = self.get_object()
        ad.status = AdStatus.ACTIVE
        ad.posted_at = ad.posted_at or timezone.now()
        ad.save(update_fields=["status", "posted_at", "updated_at"])
        return Response(AdDetailSerializer(ad).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"], url_path="reject")
    def reject(self, request, pk=None):
        ad = self.get_object()
        note = request.data.get("admin_note", "")
        ad.status = AdStatus.REJECTED
        if note:
            ad.admin_note = note
        ad.save(update_fields=["status", "admin_note", "updated_at"])
        return Response(AdDetailSerializer(ad).data, status=status.HTTP_200_OK)

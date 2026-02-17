# owner/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from owner.views.ads_views import (
    AdDraftViewSet,
    OwnerAdViewSet,
    PublicAdViewSet,
    AdminAdModerationViewSet,
)

from owner.views.candidates_views import CandidateViewSet

router = DefaultRouter()

# -----------------------
# Ads
# -----------------------
router.register(r"owner/ad-drafts", AdDraftViewSet, basename="owner-ad-drafts")
router.register(r"owner/ads", OwnerAdViewSet, basename="owner-ads")
router.register(r"public/ads", PublicAdViewSet, basename="public-ads")
router.register(r"admin/ads", AdminAdModerationViewSet, basename="admin-ads")

# -----------------------
# Tenant Directory (Owner)
# -----------------------
router.register(r"owner/candidates", CandidateViewSet, basename="owner-candidates")

urlpatterns = [
    path("", include(router.urls)),
]

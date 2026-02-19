from django.urls import path, include
from rest_framework.routers import DefaultRouter
from tenant.views import tenant_home
from tenant.view.fil_view import TenantFileViewSet
from tenant.view.proof_view import TenantProofViewSet
from tenant.view.guarantee_view import TenantGuaranteeViewSet
from tenant.view.spouse_view import TenantSpouseViewSet


app_name = "tenant"

router = DefaultRouter()
router.register(r'file', TenantFileViewSet, basename='tenant-file')
router.register(r'proof', TenantProofViewSet, basename='tenant-proof')
router.register(r'guarantee', TenantGuaranteeViewSet, basename='tenant-guarantee')
router.register(r'spouse', TenantSpouseViewSet, basename='tenant-spouse')

urlpatterns = [
    path("", tenant_home, name="home"),
    path('api/', include(router.urls)),
]

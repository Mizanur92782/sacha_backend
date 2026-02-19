from rest_framework import viewsets, mixins
from rest_framework.parsers import MultiPartParser, FormParser
from tenant.model.proof_mod import TenantDocument
from tenant.serializer.proof_ser import TenantProofSerializer
from pro_utilities.custom_responser import custome_success_response
from authentication.utilities.swg_doc import swagger_documentation
from pro_utilities.permissions import IsTenant


class TenantProofViewSet(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet
):
    serializer_class = TenantProofSerializer
    permission_classes = [IsTenant]
    parser_classes = [MultiPartParser, FormParser]

    def get_queryset(self):
        return TenantDocument.objects.filter(user=self.request.user)
        
    @swagger_documentation(title="Tenant Proof Creation", description="This API will create proof documents of a user")
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return custome_success_response(
            data_title="tenant_proof",
            data=serializer.data,
            message="Tenant Proof Create successfully"
        )
        
    @swagger_documentation(title="Tenant Proof Data", description="This API will Provides user proof documents")
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return custome_success_response(
            message="Tenant proof retrieved successfully.",
            data_title="tenant_proof",
            data=serializer.data
        )
      
    @swagger_documentation(title="Tenant Proof Update", description="This API will update the Tenant proof data")
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(
            instance,
            data=request.data,
            partial=partial
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return custome_success_response(
            message="Tenant proof updated successfully.",
            data_title="tenant_proof",
            data=serializer.data
        )

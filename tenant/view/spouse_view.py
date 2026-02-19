from rest_framework import viewsets, mixins
from rest_framework.parsers import MultiPartParser, FormParser
from tenant.model.spouse_mod import TenantSpouse
from tenant.serializer.spouse_ser import TenantSpouseSerializer
from pro_utilities.custom_responser import custome_success_response
from authentication.utilities.swg_doc import swagger_documentation
from pro_utilities.permissions import IsTenant


class TenantSpouseViewSet(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet
):
    serializer_class = TenantSpouseSerializer
    permission_classes = [IsTenant]
    parser_classes = [MultiPartParser, FormParser]

    def get_queryset(self):
        return TenantSpouse.objects.filter(user=self.request.user)
        
    @swagger_documentation(title="Tenant Spouse Creation", description="This API will create spouse data of a user")
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return custome_success_response(
            data_title="tenant_spouse",
            data=serializer.data,
            message="Tenant Spouse Create successfully"
        )
        
    @swagger_documentation(title="Tenant Spouse Data", description="This API will Provides user spouse data")
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return custome_success_response(
            message="Tenant spouse retrieved successfully.",
            data_title="tenant_spouse",
            data=serializer.data
        )
      
    @swagger_documentation(title="Tenant Spouse Update", description="This API will update the Tenant spouse data")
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
            message="Tenant spouse updated successfully.",
            data_title="tenant_spouse",
            data=serializer.data
        )

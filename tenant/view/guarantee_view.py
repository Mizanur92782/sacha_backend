from rest_framework import viewsets, mixins
from rest_framework.parsers import MultiPartParser, FormParser
from tenant.model.guarantess_mod import TenantGuarantee
from tenant.serializer.guarantee_ser import TenantGuaranteeSerializer
from pro_utilities.custom_responser import custome_success_response
from authentication.utilities.swg_doc import swagger_documentation
from pro_utilities.permissions import IsTenant


class TenantGuaranteeViewSet(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet
):
    serializer_class = TenantGuaranteeSerializer
    permission_classes = [IsTenant]
    parser_classes = [MultiPartParser, FormParser]

    def get_queryset(self):
        return TenantGuarantee.objects.filter(user=self.request.user)
        
    @swagger_documentation(title="Tenant Guarantee Creation", description="This API will create guarantee data of a user")
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return custome_success_response(
            data_title="tenant_guarantee",
            data=serializer.data,
            message="Tenant Guarantee Create successfully"
        )
        
    @swagger_documentation(title="Tenant Guarantee Data", description="This API will Provides user guarantee data")
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return custome_success_response(
            message="Tenant guarantee retrieved successfully.",
            data_title="tenant_guarantee",
            data=serializer.data
        )
      
    @swagger_documentation(title="Tenant Guarantee Update", description="This API will update the Tenant guarantee data")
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
            message="Tenant guarantee updated successfully.",
            data_title="tenant_guarantee",
            data=serializer.data
        )

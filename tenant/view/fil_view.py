from rest_framework import status, viewsets, mixins, permissions
import rest_framework.decorators
import rest_framework.parsers
from rest_framework.response import Response
from tenant.model.file_mod import TenantFile
from tenant.serializer.file_ser import TenantFileSerializer
from pro_utilities.custom_responser import custome_success_response
from sacha.settings import DATABASES
from authentication.utilities.swg_doc import swagger_documentation
from pro_utilities.permissions import IsTenant
from rest_framework.parsers import MultiPartParser,FormParser

class TenantFileViewSet(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet
):
    serializer_class = TenantFileSerializer
    permission_classes = [IsTenant]
    parser_classes=[MultiPartParser,FormParser]

    def get_queryset(self):
        # User can only access their own TenantFile
        return TenantFile.objects.filter(user=self.request.user)
        
    @swagger_documentation(title="Tenannt Creation",description="This API will create files data of a user")
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()  # user auto captured from HiddenField
        return custome_success_response(
          data_title="tenant_file",
          data= serializer.data,
          message="Tenant File Create successfully"
           
        )
        
        
        
    @swagger_documentation(title="Tenannt Files Data",description="This API will Proviedes user files")
    def list(self, request, *args, **kwargs):
      queryset = self.get_queryset()
      serializer = self.get_serializer(queryset, many=True)
      return custome_success_response(
          
          message= "Tenant files retrieved successfully.",
          data_title="tenant_file",
          data= serializer.data
     )
      
      
     
      
    # UPDATE (PUT / PATCH)
    @swagger_documentation(title="Tenannt Files updata",description="This API will update the Tanent file data")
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
          
          message= "Tenant files updated successfully.",
          data_title="tenant_file",
          data= serializer.data
     )
          
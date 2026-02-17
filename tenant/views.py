from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response

from authentication.utilities.swg_doc import swagger_documentation

@swagger_documentation(
    method="get",
    title="Tenant Home",
    description="Health check endpoint for tenant app.",
    
)
@api_view(["GET"])
@parser_classes([MultiPartParser, FormParser])
def tenant_home(request):
    return Response({"message": "Tenant app is working"})


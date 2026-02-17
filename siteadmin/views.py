from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema


@swagger_auto_schema(
    method="get",
    operation_summary="Site Admin Home",
    operation_description="Health check endpoint for site admin app.",
    tags=["Site Admin"],
    responses={200: "Siteadmin app is working"},
)
@api_view(["GET"])
@parser_classes([MultiPartParser, FormParser])
def siteadmin_home(request):
    return Response({"message": "Siteadmin app is working"})

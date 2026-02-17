from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema


@swagger_auto_schema(
    method="get",
    operation_summary="Owner Home",
    operation_description="Health check endpoint for owner app.",
    tags=["Owner"],
    responses={200: "Owner app is working"},
)
@api_view(["GET"])
@parser_classes([MultiPartParser, FormParser])
def owner_home(request):
    return Response({"message": "Owner app is working"})

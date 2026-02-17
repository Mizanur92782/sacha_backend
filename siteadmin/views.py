from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response

from authentication.utilities.swg_doc import swagger_documentation



@api_view(["GET"])
@parser_classes([MultiPartParser, FormParser])
def siteadmin_home(request):
    return Response({"message": "Siteadmin app is working"})


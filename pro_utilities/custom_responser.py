from rest_framework.response import Response
from rest_framework import status



def custome_success_response(
    self, data_title="data", data=None, message="Success", status_code=status.HTTP_200_OK
):
    return Response(
        {"success": True,"message": message, data_title: data,"error": False, },
        status=status_code,
    )
    
def custom_error_response( self,message="Error", status_code=status.HTTP_400_BAD_REQUEST):
    return Response(
        {"error": True,"message": message, "data": None,"success": False,},
        status=status_code,
    )
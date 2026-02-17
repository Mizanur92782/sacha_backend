from rest_framework.permissions import BasePermission
from authentication.utilities.choices import UserRole

class IsAdmin(BasePermission):
  
    def has_permission(self, request, view):
        return bool(
            request.user and 
            request.user.is_authenticated and 
            request.user.profile.role==UserRole.Admin
        )
        
        
        
        
class IsTenant(BasePermission):
  
    def has_permission(self, request, view):
        return bool(
            request.user and 
            request.user.is_authenticated and 
            request.user.profile.role==UserRole.TENANT
        )
        
        
        
        
class IsOwner(BasePermission):
  
    def has_permission(self, request, view):
        return bool(
            request.user and 
            request.user.is_authenticated and 
            request.user.profile.role==UserRole.OWNER
        )
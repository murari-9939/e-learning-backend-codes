# # permissions.py
# from rest_framework import permissions

# class RolePermission(permissions.BasePermission):
#     """
#     Allow access only to users with specified roles.
#     Usage: @permission_classes([RolePermission])
#            and set `required_roles` attribute in view
#     """
#     def has_permission(self, request, view):
#         # If user is not authenticated
#         if not request.user:
#             return False

#         # Get roles allowed for this view
#         required_roles = getattr(view, 'required_roles', [])
#         if not required_roles:  # no restriction
#             return True

#         return getattr(request.user, "role", None) in required_roles

# permissions.py
# permissions.py
# permissions.py


# class RolePermission(permissions.BasePermission):
#     def has_permission(self, request, view):
#         # Must be authenticated
#         if not getattr(request.user, "is_authenticated", False):
#             return False

#         required_roles = getattr(view, 'required_roles', [])
#         if not required_roles:  # no restriction
#             return True

#         return getattr(request.user, "role", None) in required_roles
# from rest_framework.permissions import BasePermission

# class RolePermission(BasePermission):
#     def has_permission(self, request, view):
#         if not getattr(request.user, "is_authenticated", False):
#             return False

#         user_role = str(getattr(request.user, "role", "")).strip().lower()
#         required_roles = getattr(view, "required_roles", [])

#         # If a single string, convert to list
#         if isinstance(required_roles, str):
#             required_roles = [required_roles]

#         # Ensure all comparison is lowercase
#         required_roles_lower = [r.strip().lower() for r in required_roles]

#         return user_role in required_roles_lower

# from rest_framework.permissions import BasePermission
from rest_framework.permissions import BasePermission, SAFE_METHODS
class IsAdminUser(BasePermission):
    """
    Allows access only to users with role Admin or SuperAdmin
    """
    def has_permission(self, request, view):
        return getattr(request.user, "is_authenticated", False) and getattr(request.user, "role", "").lower() in ["admin", "superadmin"]

class IsRegularUser(BasePermission):
    """
    Allows access only to users with role User
    """
    def has_permission(self, request, view):
        return getattr(request.user, "is_authenticated", False) and getattr(request.user, "role", "").lower() == "user"

# class IsAuthenticatedOrReadOnlyCustom(BasePermission):
#     """
#     Allow safe methods (GET, HEAD, OPTIONS) for anyone.
#     Require authentication for other methods.
#     """
#     def has_permission(self, request, view):
#         if request.method in SAFE_METHODS:
#             return True
#         return getattr(request.user, "is_authenticated", False)
# from rest_framework.views import APIView
# from rest_framework.response import Response

# class ExampleView(APIView):
#     permission_classes = [IsAuthenticatedOrReadOnly]

#     def get(self, request, format=None):
#         return Response({'status': 'request was permitted'})

#     def post(self, request, format=None):
#         return Response({'status': 'POST request permitted only for authenticated users'})
# authentication.py
# import jwt
# from django.conf import settings
# from rest_framework import authentication, exceptions
# from django.db import connection

# class JWTAuthentication(authentication.BaseAuthentication):
#     def authenticate(self, request):
#         token = request.COOKIES.get('access_token')
#         if not token:
#             return None  # no authentication attempted

#         try:
#             payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
#             user_id = payload.get("user_id")

#             # Fetch user from database directly with raw SQL
#             with connection.cursor() as cursor:
#                 cursor.execute("SELECT Employee_id, username, email, phone_number, role FROM CustomUser WHERE Employee_id=%s", [user_id])
#                 row = cursor.fetchone()
#                 if not row:
#                     raise exceptions.AuthenticationFailed("User not found")

#             user = type("UserObject", (object,), {})()  # simple object to hold user data
#             user.Employee_id, user.username, user.email, user.phone_number, user.role = row

#             return (user, token)
#         except jwt.ExpiredSignatureError:
#             raise exceptions.AuthenticationFailed("Token expired")
#         except jwt.InvalidTokenError:
#             raise exceptions.AuthenticationFailed("Invalid token")
import jwt
from django.conf import settings
from rest_framework import authentication, exceptions
from django.db import connection

# class JWTAuthentication(authentication.BaseAuthentication):
#     def authenticate(self, request):
#         # Get token from Authorization header
#         auth_header = request.headers.get("Authorization")
#         if not auth_header or not auth_header.startswith("Bearer "):
#             return None

#         token = auth_header.split(" ")[1]

#         try:
#             payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
#             user_id = payload.get("user_id")

#             # Raw SQL to fetch user
#             with connection.cursor() as cursor:
#                 cursor.execute("""
#                     SELECT Employee_id, username, email, phone_number, role
#                     FROM CustomUser
#                     WHERE Employee_id=%s
#                 """, [user_id])
#                 row = cursor.fetchone()

#             if not row:
#                 raise exceptions.AuthenticationFailed("User not found")

#             # Create simple user object
#             user = type("UserObject", (object,), {})()
#             user.Employee_id, user.username, user.email, user.phone_number, user.role = row
#             user.is_authenticated = True
#             user.id = user.Employee_id
#             user.pk = user.Employee_id

#             return (user, token)

#         except jwt.ExpiredSignatureError:
#             raise exceptions.AuthenticationFailed("Token expired")
#         except jwt.InvalidTokenError:
#             raise exceptions.AuthenticationFailed("Invalid token")
class JWTAuthentication(authentication.BaseAuthentication):
    def authenticate(self, request):
        token = request.COOKIES.get("access_token")  # read cookie
        if not token:
            return None  # No token found → DRF returns 401

        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
            user_id = payload.get("user_id")

            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT Employee_id, username, email, phone_number, role FROM CustomUser WHERE Employee_id=%s",
                    [user_id],
                )
                row = cursor.fetchone()

            if not row:
                raise exceptions.AuthenticationFailed("User not found")

            user = type("UserObject", (object,), {})()
            user.Employee_id, user.username, user.email, user.phone_number, user.role = row
            user.is_authenticated = True
            user.id = user.Employee_id
            user.pk = user.Employee_id

            return (user, token)

        except jwt.ExpiredSignatureError:
            raise exceptions.AuthenticationFailed("Token expired")
        except jwt.InvalidTokenError:
            raise exceptions.AuthenticationFailed("Invalid token")

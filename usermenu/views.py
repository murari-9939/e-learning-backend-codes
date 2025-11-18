from django.http import JsonResponse
from django.shortcuts import render

# Create your views here.
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.db import connection
from django.contrib.auth.hashers import make_password
import uuid

from .serializers import RegisterSerializer,LoginSerializer
from django.contrib.auth.hashers import make_password, check_password

from drf_yasg.utils import swagger_auto_schema  
from rest_framework_simplejwt.tokens import RefreshToken
import datetime
from django.utils.crypto import get_random_string
from rest_framework import status
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework.decorators import api_view, authentication_classes,permission_classes
from .authentication import JWTAuthentication
from rest_framework.permissions import IsAuthenticated
from .authentication import JWTAuthentication
# from .permissions import RolePermission
# from rest_framework.decorators import api_view, permission_classes
from rest_framework.decorators import api_view
from rest_framework.permissions import AllowAny
from .permissions import IsAdminUser, IsRegularUser
from django.core.paginator import Paginator
# from .permissions import RolePermission, role_required
# from yourapp.permissions import RolePermission
# from .serializers import RegisterSerializer
# @api_view(['POST'])
# def register(request):
#     username = request.data.get('username')
#     password = request.data.get('password')
#     email = request.data.get('email')
#     phone_number = request.data.get('phone_number')
#     role = request.data.get('role', 'User')

#     if not all([username, password, email]):
#         return Response({"error": "Username, password, and email are required"}, status=400)

#     hashed_password = make_password(password)
#     user_id = str(uuid.uuid4())

#     with connection.cursor() as cursor:
#         cursor.execute("SELECT COUNT(*) FROM CustomUser WHERE username = %s OR email = %s", [username, email])
#         exists = cursor.fetchone()[0]
#         if exists > 0:
#             return Response({"error": "Username or email already exists"}, status=400)

#         cursor.execute("""
#             INSERT INTO CustomUser (id, username, password, email, phone_number, role)
#             VALUES (%s, %s, %s, %s, %s, %s)
#         """, [user_id, username, hashed_password, email, phone_number, role])

#     return Response({"message": f"{role} registered successfully!"})

@swagger_auto_schema(method='post', request_body=RegisterSerializer)
@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        data = serializer.validated_data
        username = data['username']
        password = make_password(data['password'])
        email = data['email']
        phone_number = data.get('phone_number', '')
        role = data.get('role', 'User')

        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM CustomUser WHERE username=%s OR email=%s", [username, email])
            if cursor.fetchone()[0] > 0:
                return Response({"error": "User already exists"}, status=400)

            cursor.execute("""
                INSERT INTO CustomUser (username, password, email, phone_number, role)
                VALUES (%s, %s, %s, %s, %s)
            """, [username, password, email, phone_number, role])

        return Response({"message": f"{role} registered successfully"})
    return Response(serializer.errors, status=400)

@swagger_auto_schema(method='post', request_body=LoginSerializer)
@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        username = serializer.validated_data['username']
        password = serializer.validated_data['password']

        with connection.cursor() as cursor:
            # 1️⃣ Fetch user
              # 1️⃣ Fetch user by Employee_id
            cursor.execute("SELECT Employee_id, password, role FROM CustomUser WHERE username=%s", [username])
            row = cursor.fetchone()
            if not row:
                return Response({"error": "Invalid username or password"}, status=401)

            employee_id, hashed_password, role = row
            if not check_password(password, hashed_password):
                return Response({"error": "Invalid username or password"}, status=401)

            # 2️⃣ Generate tokens manually
            refresh = RefreshToken()
            refresh.set_exp(lifetime=datetime.timedelta(days=7))
            refresh['user_id'] = str(employee_id)
            refresh['role'] = role

            access_token = str(refresh.access_token)
            refresh_token = str(refresh)

            # 3️⃣ Save refresh token in UserToken table
            cursor.execute("""
                INSERT INTO UserToken (user_id, access_token, refresh_token, expired_at)
                VALUES (%s, %s, %s, DATEADD(day, 7, GETDATE()))
            """, [employee_id, access_token, refresh_token])

        # 4️⃣ Return response with cookies (outside 'with' is fine)

        response = Response({
            "message": "Login successful",
            "access_token": access_token,
            "refresh_token": refresh_token,
            "role": role
        })
   






        response.set_cookie('access_token', access_token, httponly=True,
                            
                             secure=False , 
                                      samesite='Lax',  # important for cross-origin requests       # True if using HTTPS in production
                             max_age=30*60)
      

        response.set_cookie('refresh_token', refresh_token, httponly=True, max_age=7*24*60*60)

    return response

    return Response(serializer.errors, status=400)
@swagger_auto_schema(method='post', request_body=None)
@api_view(['POST'])
@permission_classes([AllowAny])
def refresh_token(request):
    refresh_token = request.COOKIES.get('refresh_token') or request.data.get('refresh_token')
    if not refresh_token:
        return Response({"error": "Refresh token not provided"}, status=400)

    try:
        refresh = RefreshToken(refresh_token)
        access_token = str(refresh.access_token)
        return Response({"access_token": access_token})
    except Exception as e:
        return Response({"error": "Invalid or expired refresh token"}, status=401)
    
@api_view(['POST'])
@permission_classes([AllowAny])
def logout(request):
    # Get refresh token from cookie or request body
    refresh_token_str = request.COOKIES.get('refresh_token') or request.data.get('refresh_token')

    if refresh_token_str:
        # Delete refresh token from database
        with connection.cursor() as cursor:
            cursor.execute("DELETE FROM UserToken WHERE refresh_token=%s", [refresh_token_str])

    # Prepare response
    response = Response({"message": "Logged out successfully"})

    # Delete cookies
    response.delete_cookie('access_token')
    response.delete_cookie('refresh_token')

    return response


@api_view(['POST'])
@permission_classes([AllowAny])
def forgot_password(request):
    email = request.data.get('email')
    if not email:
        return Response({"error": "Email is required"}, status=400)

    with connection.cursor() as cursor:
        cursor.execute("SELECT id FROM CustomUser WHERE email=%s", [email])
        row = cursor.fetchone()
        if not row:
            return Response({"error": "Email not found"}, status=404)

        user_id = row[0]
        # Generate a random token (for demo purposes)
        reset_token = get_random_string(50)

        # Save token in DB (you can create a ForgotPassword table)
        cursor.execute("""
            INSERT INTO ForgotPassword (user_id, token, created_at, expired_at)
            VALUES (%s, %s, GETDATE(), DATEADD(hour, 1, GETDATE()))
        """, [user_id, reset_token])

        # TODO: Send reset_token via email to the user
        # You can use Django Email or any email service

    return Response({"message": "Password reset link sent to your email", "token": reset_token})
@api_view(['POST'])
@permission_classes([AllowAny])
def reset_password(request):
    token = request.data.get('token')
    new_password = request.data.get('new_password')

    if not token or not new_password:
        return Response({"error": "Token and new password are required"}, status=400)

    with connection.cursor() as cursor:
        # Verify token
        cursor.execute("""
            SELECT user_id FROM ForgotPassword
            WHERE token=%s AND expired_at > GETDATE()
        """, [token])
        row = cursor.fetchone()
        if not row:
            return Response({"error": "Invalid or expired token"}, status=400)

        user_id = row[0]
        hashed_password = make_password(new_password)

        # Update password
        cursor.execute("""
            UPDATE CustomUser
            SET password=%s
            WHERE id=%s
        """, [hashed_password, user_id])

        # Optionally, delete the token after use
        cursor.execute("DELETE FROM ForgotPassword WHERE token=%s", [token])

    return Response({"message": "Password reset successfully"})

@api_view(['GET'])
@permission_classes([AllowAny])
def check_auth(request):
    token = request.COOKIES.get('access_token')
    if not token:
        return Response({"error": "Not authenticated"}, status=status.HTTP_401_UNAUTHORIZED)

    try:
        # Validate access token
        payload = AccessToken(token)
        user_id = payload.get('user_id')
        role = payload.get('role')

        if not user_id or not role:
            return Response({"error": "Invalid token payload"}, status=status.HTTP_401_UNAUTHORIZED)

        # Optional: confirm user exists in DB
        with connection.cursor() as cursor:
            cursor.execute("SELECT username FROM CustomUser WHERE Employee_id=%s", [user_id])
            row = cursor.fetchone()
            if not row:
                return Response({"error": "User not found"}, status=status.HTTP_401_UNAUTHORIZED)

        # Return user info
        return Response({
            "user_id": user_id,
            "role": role,
            "username": row[0]
        })

    except Exception:
        return Response({"error": "Invalid or expired token"}, status=status.HTTP_401_UNAUTHORIZED)
@api_view(["GET"])
# @authentication_classes([JWTAuthentication])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])

def get_employee_view(request):
    user = request.user
    if not user or not hasattr(user, "Employee_id"):
        return Response({"error": "Not authenticated"}, status=401)

    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT Employee_id, username, email, phone_number, role FROM CustomUser WHERE Employee_id=%s",
            [user.Employee_id]
        )
        row = cursor.fetchone()

    if not row:
        return Response({"error": "Record not found"}, status=404)

    employee_data = {
        "employee_id": row[0],
        "username": row[1],
        "email": row[2],
        "phone_number": row[3],
        "role": row[4],
    }

    return Response(employee_data)

# @api_view(["GET"])
# def get_employee_view(request):
#     try:
#         with connection.cursor() as cursor:
#             cursor.execute("SELECT * FROM employee")
#             rows = cursor.fetchall()  # fetch all rows

#             # Optional: fetch column names to return structured JSON
#             columns = [col[0] for col in cursor.description]

#             data = [dict(zip(columns, row)) for row in rows]

#         return Response({"employees": data})

#     except Exception as e:
#         return Response({"error": str(e)}, status=500)
@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def home_get(request):
    return Response({
        "message": f"Hello {request.user.username}, you are authenticated!"
    })


# Authenticated users only
# @api_view(['GET'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([RolePermission])
# def home_user(request):
#     home_user.required_roles = ['User', 'Admin', 'SuperAdmin']  # allowed roles
#     return Response({"message": f"Hello {request.user.username}, you are a user"})

# # Admin only
# @api_view(['GET'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([RolePermission])
# def home_Admin(request):
#     home_Admin.required_roles = ['Admin', 'SuperAdmin']
#     return Response({"message": f"Hello {request.user.username}, you are an admin"})
# @api_view(['GET'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([RolePermission])
# def home_admin(request):
#     return Response({"message": f"Hello {request.user.username}, you are an Admin!"})

# # Set required_roles outside the view function
# home_admin.required_roles = ["Admin", "SuperAdmin"]


# @api_view(['GET'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([RolePermission])
# def home_user(request):
#     return Response({"message": f"Hello {request.user.username}, you are a User!"})

# # Set required_roles outside the view function
# home_user.required_roles = ["User"]

# @api_view(['GET'])
# @permission_classes([IsAuthenticated])
# def home_admin(request):
#     # You can access user info
#     return Response({"message": f"Hello {request.user.username}, you are authenticated!"})


# @api_view(['GET'])
# @permission_classes([IsAuthenticated, RolePermission])
# def home_admin(request):
#     return Response({"message": f"Hello {request.user.username}, you are an Admin!"})

# home_admin.required_roles = ["Admin", "SuperAdmin"]

# @api_view(["GET"])
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated])
# def home_admin(request):
#     # Role check manually since IsAuthenticated only checks if request.user exists
#     if getattr(request.user, "role", None) not in ["Admin", "SuperAdmin"]:
#         return Response({"detail": "You do not have permission"}, status=403)
#     return Response({"message": f"Hello {request.user.username}, you are an Admin!"})

# @api_view(["GET"])
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated])
# def home_user(request):
#     if getattr(request.user, "role", None) != "User":
#         return Response({"detail": "You do not have permission"}, status=403)
#     return Response({"message": f"Hello {request.user.username}, you are a User!"})

# Admin-only API
@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAdminUser])
def home_admin(request):
    return Response({"message": f"Hello {request.user.username}, you are an Admin!"})

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsRegularUser])
def home_user(request):
    return Response({"message": f"Hello {request.user.username}, you are a User!"})










# retriving  instrctuin

@api_view(['GET'])

@permission_classes([AllowAny])
def get_instructors_ui(request):
    # Get page and page_size from query parameters
    page = int(request.GET.get('page', 1))
    page_size = int(request.GET.get('page_size', 10))

    # Fetch all active instructors using raw SQL
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT Employee_id, Username, Role, Email, Phone_Number, ImageUrl
            FROM CustomUser
            WHERE Role = 'Instructor' AND IsActive = 1
            ORDER BY Employee_id
        """)
        columns = [col[0] for col in cursor.description]
        results = [dict(zip(columns, row)) for row in cursor.fetchall()]

    # Use Django Paginator
    paginator = Paginator(results, page_size)
    current_page = paginator.get_page(page)

    # Map fields for UI
    ui_results = [
        {
            "id": r["Employee_id"],
            "name": r["Username"],
            "role": r["Role"],
            "email": r["Email"],
            "phone": r["Phone_Number"],
            "image": r["ImageUrl"]
        }
        for r in current_page.object_list
    ]

    return JsonResponse({
        "page": current_page.number,
        "page_size": page_size,
        "total_pages": paginator.num_pages,
        "total_items": paginator.count,
        "has_next": current_page.has_next(),
        "has_previous": current_page.has_previous(),
        "instructors": ui_results
    })



@api_view(['GET'])
@permission_classes([AllowAny])
def get_testimonials_ui(request):
    # Get pagination params
    page = int(request.GET.get('page', 1))
    page_size = int(request.GET.get('page_size', 10))

    # Fetch all active testimonials
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT   TestimonialID, Name, ImageUrl, Message, Rating
            FROM Testimonials
            WHERE IsActive = 1
            ORDER BY   TestimonialID DESC
        """)
        columns = [col[0] for col in cursor.description]
        results = [dict(zip(columns, row)) for row in cursor.fetchall()]

    # Pagination
    paginator = Paginator(results, page_size)
    current_page = paginator.get_page(page)

    # Format for UI
    ui_results = [
        {
            "id": r["TestimonialID"],
            "name": r["Name"],
            "image": r["ImageUrl"],
            "message": r["Message"],
            "rating": r["Rating"]
        }
        for r in current_page.object_list
    ]

    # Final JSON response
    return JsonResponse({
        "page": current_page.number,
        "page_size": page_size,
        "total_pages": paginator.num_pages,
        "total_items": paginator.count,
        "has_next": current_page.has_next(),
        "has_previous": current_page.has_previous(),
        "testimonials": ui_results
    })
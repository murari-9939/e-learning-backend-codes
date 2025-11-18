from django.urls import path 
from . import views
from .views import check_auth, get_employee_view, get_testimonials_ui, home_get, logout, register, login, refresh_token,home_user,home_admin
urlpatterns = [
    path('register/', views.register, name='register'),
      path('login/', login, name='login'),
    path('refresh-token/', refresh_token, name='refresh_token'),
      path('logout/', logout, name='logout'),
          path('check-auth/', check_auth, name='check_auth'),  # GET -> verify token from cookie
          path('employees/', get_employee_view, name='get_employee_view'),
          path('home/', home_get, name='home_get'),           # accessible to any authenticated user
    path('home/user/', home_user, name='home_user'),    # accessible only to users with role 'User'
    path('home/admin/', home_admin, name='home_admin'),#
      # Paginated instructor API
    path('instructors-ui/', views.get_instructors_ui, name='get_instructors_ui'),
        path("testimonials-ui/", get_testimonials_ui, name="get_testimonials_ui"),

]

# from django.contrib import admin
# from django.urls import path, include
# from rest_framework import permissions
# from drf_yasg.views import get_schema_view
# from drf_yasg import openapi

# schema_view = get_schema_view(
#    openapi.Info(
#       title="Code API",
#       default_version='v1',
#       description="API for code sharing website",
#    ),
#    public=True,
#    permission_classes=[permissions.AllowAny],
# )

# urlpatterns = [
#     path('admin/', admin.site.urls),
#  path('', include('interviewcodes.urls')),
#   # Usermenu APIs
#     path('', include('usermenu.urls')),
#     # Root path shows Swagger by default
#     path('', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),

#     # Optional: Redoc if needed
#     path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),

#     # Include app API endpoints
# ]
from django.contrib import admin
from django.urls import path, include
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

schema_view = get_schema_view(
   openapi.Info(
      title="My API List",
      default_version='v1',
      description="All APIs in one place",
   ),
   public=True,
   permission_classes=[permissions.AllowAny],
)

urlpatterns = [
    path('admin/', admin.site.urls),

    # ✅ Swagger & Redoc docs
    path('', schema_view.with_ui('swagger', cache_timeout=0), name='swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='redoc'),
#  path('', include('interviewcodes.urls')),
#   # Usermenu APIs
#     path('', include('usermenu.urls')),
    # ✅ Your APIs
    path('user/', include('interviewcodes.urls')),
    path('codes/', include('usermenu.urls')),
]



from django.urls import path


from django.urls import path
from . import views

# urlpatterns = [
#     path('', views.home, name='home'),  # root path
# ]

urlpatterns = [
    path('home/', views.home, name='home'),  # endpoint /api/home/
]
from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response

# Home API view
@api_view(['GET'])
def home(request):
    return Response({
        "message": "Welcome to the Code Sharing API!"
    })


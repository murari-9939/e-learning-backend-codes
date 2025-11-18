from rest_framework import serializers

from rest_framework import serializers

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=50)
    password = serializers.CharField(max_length=128, write_only=True)
class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=50)
    password = serializers.CharField(max_length=128)
    email = serializers.EmailField()
    phone_number = serializers.CharField(max_length=15, required=False)
    role = serializers.CharField(max_length=20, default='User')

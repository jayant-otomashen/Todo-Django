from rest_framework import serializers
from .models import CustomUser,Todo,Role

class RegisterSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100)
    email = serializers.EmailField()
    phone = serializers.CharField(max_length=15)
    password = serializers.CharField(write_only=True)
    role = serializers.CharField(default='user')

    def create(self, validated_data):
        role_name = validated_data.pop('role', 'user')

        try:
            role = Role.objects.get(name=role_name)
        except Role.DoesNotExist:
            raise serializers.ValidationError("Invalid role")

        user = CustomUser(
            role=role,
            **validated_data
        )
        user.set_password(validated_data['password'])
        user.save()
        return user

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class TodoSerializer(serializers.ModelSerializer):

    class Meta:
        model = Todo
        fields = ['id', 'title', 'completed', 'user']
        read_only_fields = ['id']

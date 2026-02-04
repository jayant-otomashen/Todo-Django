from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import logout


from .models import Todo, CustomUser
from .serializers import (
    RegisterSerializer,
    LoginSerializer,
    TodoSerializer
)
from .jwt_utils import decode_jwt, generate_jwt
from .permissions import has_permission

def get_user_from_request(request):
    auth = request.headers.get('Authorization')
    if not auth:
        return None

    try:
        token = auth.split(' ')[1]
    except IndexError:
        return None

    return decode_jwt(token)


class RegisterUserAPI(APIView):

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)

        if serializer.is_valid():
            user = serializer.save()
            return Response(
                {
                    "message": "User registered",
                    "role": user.role.name
                },
                status=status.HTTP_201_CREATED
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class LoginUserAPI(APIView):

    def post(self, request):
        serializer = LoginSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        email = serializer.validated_data['email']
        password = serializer.validated_data['password']

        try:
            user = CustomUser.objects.get(email=email)
        except CustomUser.DoesNotExist:
            return Response({'error': 'Invalid credentials'}, status=401)

        if not user.check_password(password):
            return Response({'error': 'Invalid credentials'}, status=401)

        token = generate_jwt(user.id)

        return Response({'token': token})


class LogoutUserAPI(APIView):

    def post(self, request):
        logout(request)
        return Response({'message': 'Logged out'})


class TodoListAPI(APIView):

    def get(self, request):
        user = get_user_from_request(request)
        if not user:
            return Response({"error": "Unauthorized"}, status=401)


        if not has_permission(user, 'todo_read'):
            return Response({'error': 'Forbidden'}, status=403)

        todos = (
            Todo.objects.all()
            if user.role.name == 'admin'
            else Todo.objects.filter(user=user)
        )

        serializer = TodoSerializer(todos, many=True)
        return Response(serializer.data)

    def post(self, request):
        user = get_user_from_request(request)
        if not user:
            return Response({"error": "Unauthorized"}, status=401)

        if not has_permission(user, 'todo_create'):
            return Response({'error': 'Forbidden'}, status=403)

        data = request.data.copy()

        if user.role.name == 'admin' and 'user_id' in data:
            data['user'] = data['user_id']
        else:
            data['user'] = user.id

        serializer = TodoSerializer(data=data)

        if serializer.is_valid():
            todo = serializer.save()
            return Response(
                {
                    'message': 'Todo created',
                    'todo_id': todo.id
                },
                status=201
            )

        return Response(serializer.errors, status=400)

class TodoDetailAPI(APIView):

    def get_object(self, user, todo_id):
        return (
            Todo.objects.get(id=todo_id)
            if user.role.name == 'admin'
            else Todo.objects.get(id=todo_id, user=user)
        )

    def put(self, request, todo_id):
        user = get_user_from_request(request)
        if not user:
            return Response({"error": "Unauthorized"}, status=401)

        if not has_permission(user, 'todo_update'):
            return Response({'error': 'Forbidden'}, status=403)

        try:
            todo = self.get_object(user, todo_id)
        except Todo.DoesNotExist:
            return Response({'error': 'Not found'}, status=404)

        serializer = TodoSerializer(todo, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'Updated'})

        return Response(serializer.errors, status=400)

    def delete(self, request, todo_id):
        user = get_user_from_request(request)
        if not user:
            return Response({"error": "Unauthorized"}, status=401)

        if not has_permission(user, 'todo_delete'):
            return Response({'error': 'Forbidden'}, status=403)

        try:
            todo = self.get_object(user, todo_id)
        except Todo.DoesNotExist:
            return Response({'error': 'Not found'}, status=404)

        todo.delete()
        return Response({'message': 'Deleted'})

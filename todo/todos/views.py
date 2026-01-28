from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from django.contrib.auth import logout


from .models import Todo

from .models import CustomUser
from .jwt_utils import generate_jwt

from .permissions import has_permission
from todos.models import Role



@csrf_exempt
def register_user(request):
    if request.method == 'POST':
        data = json.loads(request.body)

        role_name = data.get('role', 'user')

        try:
            role = Role.objects.get(name=role_name)
        except Role.DoesNotExist:
            return JsonResponse(
                {'error': 'Invalid role'},
                status=400
            )

        user = CustomUser(
            name=data['name'],
            email=data['email'],
            phone=data['phone'],
            role= role
        )
        user.set_password(data['password'])
        user.save()

        return JsonResponse(
            {'message': 'User registered',
             'role' : user.role.name
            })


@csrf_exempt
def login_user(request):
    if request.method == 'POST':
        data = json.loads(request.body)

        try:
            user = CustomUser.objects.get(email=data['email'])
        except CustomUser.DoesNotExist:
            return JsonResponse({'error': 'Invalid credentials'}, status=401)

        if not user.check_password(data['password']):
            return JsonResponse({'error': 'Invalid credentials'}, status=401)

        token = generate_jwt(user.id)

        return JsonResponse({
            'token': token
        })
    


@csrf_exempt
def logout_user(request):
    if request.method == 'POST':
        logout(request)
        return JsonResponse({'message': 'Logged out'})



@csrf_exempt
def todo_list(request):

    user = request.user

    #READ
    if request.method == 'GET':
        if not has_permission(user,'todo_read'):
            return JsonResponse({'error': 'Forbidden'}, status=403)
        
        todos = (
            Todo.objects.all()
            if user.role.name == 'admin'
            else Todo.objects.filter(user=user)
        )
        
        return JsonResponse(
            list(todos.values()),
            safe=False
            )
    
    #CREATE
    elif request.method == 'POST':

        if not has_permission(user, 'todo_create'):
            return JsonResponse({'error': 'Forbidden'}, status=403)

        data = json.loads(request.body)
        
        target_user = user

        if user.role.name == 'admin' and 'user_id' in data:
            target_user = CustomUser.objects.get(id=data['user_id'])

        todo = Todo.objects.create(
            user=user,
            title=data['title']
        )

        return JsonResponse({'message': 'Todo created','todo_id': todo.id},status= 200)



@csrf_exempt
def todo_detail(request, todo_id):
    user = request.user

    try:
        todo = (
            Todo.objects.get(id=todo_id)
            if user.role.name == 'admin'
            else Todo.objects.get(id=todo_id, user=user)
        )
    except Todo.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)

    if request.method == 'PUT':
        if not has_permission(user, 'todo_update'):
            return JsonResponse({'error': 'Forbidden'}, status=403)

        data = json.loads(request.body)
        todo.title = data.get('title', todo.title)
        todo.completed = data.get('completed', todo.completed)
        todo.save()

        return JsonResponse({'message': 'Updated'})

    elif request.method == 'DELETE':
        if not has_permission(user, 'todo_delete'):
            return JsonResponse({'error': 'Forbidden'}, status=403)

        todo.delete()
        return JsonResponse({'message': 'Deleted'})

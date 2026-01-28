from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from django.contrib.auth import logout


from .models import Todo

from .models import CustomUser
from .jwt_utils import generate_jwt

from .permissions import require_auth,is_admin



@csrf_exempt
def register_user(request):
    if request.method == 'POST':
        data = json.loads(request.body)

        role = data.get('role','user')

        if role not in ['admin','user']:
            return JsonResponse(
                {'error': "Invalid Role"},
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
             'role' : user.role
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
    auth_error = require_auth(request)
    if auth_error:
        return auth_error

    user = request.user

    #READ
    if request.method == 'GET':
        if is_admin(user):
            todos = Todo.objects.all()
        else:
            todos = Todo.objects.filter(user=user)
        
        return JsonResponse(
            list(todos.values()),
            safe=False
            )
    
    #CREATE
    elif request.method == 'POST':
        data = json.loads(request.body)

        if is_admin(user):
            target_user_id = data.get('user_id')
            if not target_user_id:
                return JsonResponse(
                    {'error': 'user_id required for admin'},
                    status=400
                )

            try:
                target_user = CustomUser.objects.get(id=target_user_id)
            except CustomUser.DoesNotExist:
                return JsonResponse(
                    {'error': 'Target user not found'},
                    status=404
                )
        else:
            target_user = user

        todo = Todo.objects.create(
            user=user,
            title=data['title']
        )

        return JsonResponse({'message': 'Todo created','todo_id': todo.id})



@csrf_exempt
def todo_detail(request, todo_id):
    auth_error = require_auth(request)
    if auth_error:
         return auth_error
   
    user = request.user

    try:
        if is_admin(user):
            todo = Todo.objects.get(id=todo_id)
        else:
            todo = Todo.objects.get(id=todo_id, user=request.user)
    
    
    except Todo.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)


    #UPDATE
    if request.method == 'PUT':
        data = json.loads(request.body)
        todo.title = data.get('title', todo.title)
        todo.completed = data.get('completed', todo.completed)
        todo.save()
        return JsonResponse({'message': 'Updated'})
    

    #DELETE(ONLY ADMIN)
    elif request.method == 'DELETE':
        if not is_admin(user):
            return JsonResponse(
                {'error': 'Permission Denied'},
                status = 403
            )
        todo.delete()
        return JsonResponse({'message': 'Deleted'})

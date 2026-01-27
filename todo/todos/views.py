from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from django.contrib.auth import logout


from .models import Todo

from .models import CustomUser
from .jwt_utils import generate_jwt



@csrf_exempt
def register_user(request):
    if request.method == 'POST':
        data = json.loads(request.body)

        user = CustomUser(
            name=data['name'],
            email=data['email'],
            phone=data['phone']
        )
        user.set_password(data['password'])
        user.save()

        return JsonResponse({'message': 'User registered'})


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
def todo_list(request):
    if request.user is None:
        return JsonResponse({'error': 'Auth required'}, status=401)

    user = request.user

    if request.method == 'GET':
        todos = Todo.objects.filter(user=user)
        return JsonResponse(list(todos.values()), safe=False)

    elif request.method == 'POST':
        data = json.loads(request.body)

        todo = Todo.objects.create(
            user=user,
            title=data['title']
        )

        return JsonResponse({'message': 'Todo created'})



@csrf_exempt
def todo_detail(request, todo_id):
    if request.user is None:
        return JsonResponse({'error': 'Auth required'}, status=401)

    try:
        todo = Todo.objects.get(id=todo_id, user=request.user)
    except Todo.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)

    if request.method == 'PUT':
        data = json.loads(request.body)
        todo.title = data.get('title', todo.title)
        todo.completed = data.get('completed', todo.completed)
        todo.save()
        return JsonResponse({'message': 'Updated'})

    elif request.method == 'DELETE':
        todo.delete()
        return JsonResponse({'message': 'Deleted'})

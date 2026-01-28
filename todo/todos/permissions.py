from django.http import JsonResponse

def require_auth(request):
    if request.user is None:
        return JsonResponse(
            {'error': 'Authentication required'},
            status= 401
        )
    return None

def is_admin(user):
    return user.role == 'admin'
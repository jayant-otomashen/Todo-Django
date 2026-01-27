from django.http import JsonResponse
from .models import CustomUser
from .jwt_utils import decode_jwt

class JWTAuthenticationMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.user = None

        auth_header = request.headers.get('Authorization')

        if auth_header and auth_header.startswith('Bearer '):
            token = auth_header.split(' ')[1]
            payload = decode_jwt(token)

            if payload:
                try:
                    user = CustomUser.objects.get(id=payload['user_id'])
                    request.user = user
                except CustomUser.DoesNotExist:
                    pass

        return self.get_response(request)

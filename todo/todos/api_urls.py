from django.urls import path
from .api_views import (
    RegisterUserAPI,
    LoginUserAPI,
    LogoutUserAPI,
    TodoListAPI,
    TodoDetailAPI
)

urlpatterns = [
    path('register/', RegisterUserAPI.as_view()),
    path('login/', LoginUserAPI.as_view()),
    path('logout/', LogoutUserAPI.as_view()),
    path('todos/', TodoListAPI.as_view()),
    path('todos/<int:todo_id>/', TodoDetailAPI.as_view()),
]

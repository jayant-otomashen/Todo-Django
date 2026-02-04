# todo/urls.py
from django.urls import path, include

urlpatterns = [
    path('api/', include('todos.api_urls')),
]

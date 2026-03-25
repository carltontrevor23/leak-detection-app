from django.urls import path
from . import views

urlpatterns = [
    path('test/', views.api_test_view, name='api_test'),
]

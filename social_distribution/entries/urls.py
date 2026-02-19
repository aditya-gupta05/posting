from django.urls import path
from . import views

app_name = 'entries'
urlpatterns = [
    path('', views.stream, name='stream'),
    path('create/', views.entry_create, name='create'),
    path('entries/<uuid:serial>/', views.entry_detail, name='detail'),
    path('entries/<uuid:serial>/edit/', views.entry_edit, name='edit'),
    path('entries/<uuid:serial>/delete/', views.entry_delete, name='delete'),
]
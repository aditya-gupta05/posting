from django.urls import path
from . import views

app_name = 'authors'
urlpatterns = [
    path('search/', views.author_search, name='search'),
    path('profile/', views.my_profile, name='my_profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('<uuid:serial>/', views.author_profile, name='profile'),
    path('<uuid:serial>/follow/', views.toggle_follow, name='follow'),
]
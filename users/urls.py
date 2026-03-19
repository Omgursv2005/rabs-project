from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('manage/', views.manage_users, name='manage_users'),
    path('manage/<int:pk>/toggle/', views.toggle_user_status, name='toggle_user_status'),
]

from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Authentication
    path('signup/', views.signup, name='signup'),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    
    # Main pages
    path('dashboard/', views.dashboard, name='dashboard'),
    path('create-room/', views.create_room, name='create_room'),
    path('join-room/', views.join_room, name='join_room'),
    path('room/<str:room_code>/', views.room_detail, name='room_detail'),
    path('clear-rooms/', views.clear_all_rooms, name='clear_all_rooms'),
    
    # Quiz actions
    path('room/<str:room_code>/start-quiz/', views.start_quiz, name='start_quiz'),
    path('room/<str:room_code>/submit-answer/', views.submit_answer, name='submit_answer'),
    path('room/<str:room_code>/complete-quiz/', views.complete_quiz, name='complete_quiz'),
    
    # API endpoints
    path('api/room/<str:room_code>/', views.room_api, name='room_api'),
    path('api/room/<str:room_code>/questions/', views.questions_api, name='questions_api'),
]
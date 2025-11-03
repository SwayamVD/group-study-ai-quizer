from django.contrib import admin
from .models import Room, Question, UserAnswer, ChatMessage

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ['room_code', 'topic', 'created_by', 'created_at', 'is_active', 'quiz_started', 'quiz_completed']
    list_filter = ['is_active', 'quiz_started', 'quiz_completed', 'created_at']
    search_fields = ['room_code', 'topic', 'created_by__username']
    readonly_fields = ['room_code', 'created_at']

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['room', 'order', 'question_text', 'correct_answer']
    list_filter = ['room', 'correct_answer']
    search_fields = ['question_text', 'room__topic']

@admin.register(UserAnswer)
class UserAnswerAdmin(admin.ModelAdmin):
    list_display = ['user', 'question', 'selected_option', 'is_correct', 'answered_at']
    list_filter = ['is_correct', 'selected_option', 'answered_at']
    search_fields = ['user__username', 'question__question_text']

@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ['room', 'user', 'message', 'timestamp']
    list_filter = ['room', 'timestamp']
    search_fields = ['user__username', 'message', 'room__topic']

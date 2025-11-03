from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Count, Q
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
import json

from .models import Room, Question, UserAnswer, ChatMessage
from .gemini_service import GeminiQuizGenerator

def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'home.html')

def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}!')
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})

@login_required
def dashboard(request):
    user_rooms = Room.objects.filter(
        Q(created_by=request.user) | Q(members=request.user)
    ).distinct().order_by('-created_at')
    
    return render(request, 'dashboard.html', {
        'user_rooms': user_rooms
    })

@login_required
@csrf_exempt
def clear_all_rooms(request):
    if request.method == 'POST':
        # Only allow users to clear rooms they created or are members of
        user_rooms = Room.objects.filter(
            Q(created_by=request.user) | Q(members=request.user)
        ).distinct()
        
        count = user_rooms.count()
        user_rooms.delete()
        
        # Only show toast for important actions like clearing rooms
        messages.success(request, f'Successfully cleared {count} room{"s" if count != 1 else ""}')
        return JsonResponse({'success': True, 'count': count})
    
    return JsonResponse({'error': 'Invalid request'}, status=400)

@login_required
def create_room(request):
    if request.method == 'POST':
        topic = request.POST.get('topic')
        if topic:
            room = Room.objects.create(
                topic=topic,
                created_by=request.user
            )
            room.members.add(request.user)
            return redirect('room_detail', room_code=room.room_code)
    
    return render(request, 'create_room.html')

@login_required
def join_room(request):
    if request.method == 'POST':
        room_code = request.POST.get('room_code', '').upper()
        try:
            room = Room.objects.get(room_code=room_code, is_active=True)
            room.members.add(request.user)
            return redirect('room_detail', room_code=room.room_code)
        except Room.DoesNotExist:
            messages.error(request, 'Room not found or inactive')
    
    return render(request, 'join_room.html')

@login_required
def room_detail(request, room_code):
    room = get_object_or_404(Room, room_code=room_code, is_active=True)
    
    # Check if user is a member
    if not room.members.filter(id=request.user.id).exists():
        messages.error(request, 'You are not a member of this room')
        return redirect('dashboard')
    
    # Get chat messages
    messages_list = ChatMessage.objects.filter(room=room).order_by('timestamp')
    
    # Get quiz questions if quiz started
    questions = Question.objects.filter(room=room).order_by('order')
    
    # Get user's answers
    user_answers = UserAnswer.objects.filter(
        user=request.user,
        question__room=room
    ).values_list('question_id', 'selected_option')
    user_answers_dict = dict(user_answers)
    
    # Calculate leaderboard
    leaderboard = []
    if room.quiz_completed:
        for member in room.members.all():
            correct_answers = UserAnswer.objects.filter(
                user=member,
                question__room=room,
                is_correct=True
            ).count()
            total_questions = questions.count()
            accuracy = (correct_answers / total_questions * 100) if total_questions > 0 else 0
            
            leaderboard.append({
                'username': member.username,
                'score': correct_answers,
                'total': total_questions,
                'accuracy': round(accuracy, 1)
            })
        
        leaderboard.sort(key=lambda x: x['score'], reverse=True)
    
    context = {
        'room': room,
        'messages': messages_list,
        'questions': questions,
        'user_answers': user_answers_dict,
        'leaderboard': leaderboard,
        'is_creator': room.created_by == request.user
    }
    
    return render(request, 'room_detail.html', context)

@login_required
@csrf_exempt
def start_quiz(request, room_code):
    if request.method == 'POST':
        room = get_object_or_404(Room, room_code=room_code, created_by=request.user)
        
        if room.quiz_started:
            return JsonResponse({'error': 'Quiz already started'}, status=400)
        
        # Generate questions using Gemini
        generator = GeminiQuizGenerator()
        questions_data = generator.generate_quiz(room.topic, 5)
        
        # Save questions to database
        for i, q_data in enumerate(questions_data):
            Question.objects.create(
                room=room,
                question_text=q_data['question'],
                option_a=q_data['options'][0],
                option_b=q_data['options'][1],
                option_c=q_data['options'][2],
                option_d=q_data['options'][3],
                correct_answer=q_data['correct_answer'],
                order=i + 1
            )
        
        room.quiz_started = True
        room.save()
        
        return JsonResponse({'success': True, 'message': 'Quiz started!'})
    
    return JsonResponse({'error': 'Invalid request'}, status=400)

@login_required
@csrf_exempt
def submit_answer(request, room_code):
    if request.method == 'POST':
        room = get_object_or_404(Room, room_code=room_code)
        
        if not room.members.filter(id=request.user.id).exists():
            return JsonResponse({'error': 'Not a member'}, status=403)
        
        data = json.loads(request.body)
        question_id = data.get('question_id')
        selected_option = data.get('selected_option')
        
        question = get_object_or_404(Question, id=question_id, room=room)
        
        # Check if already answered
        if UserAnswer.objects.filter(user=request.user, question=question).exists():
            return JsonResponse({'error': 'Already answered'}, status=400)
        
        is_correct = selected_option == question.correct_answer
        
        UserAnswer.objects.create(
            user=request.user,
            question=question,
            selected_option=selected_option,
            is_correct=is_correct
        )
        
        # Trigger leaderboard update via WebSocket
        from channels.layers import get_channel_layer
        from asgiref.sync import async_to_sync
        
        channel_layer = get_channel_layer()
        room_group_name = f'room_{room_code}'
        
        # Send leaderboard update signal
        async_to_sync(channel_layer.group_send)(
            room_group_name,
            {
                'type': 'leaderboard_update',
                'trigger': 'answer_submitted',
                'user': request.user.username
            }
        )
        
        return JsonResponse({
            'success': True,
            'is_correct': is_correct,
            'correct_answer': question.correct_answer
        })
    
    return JsonResponse({'error': 'Invalid request'}, status=400)

@login_required
@csrf_exempt
def complete_quiz(request, room_code):
    if request.method == 'POST':
        room = get_object_or_404(Room, room_code=room_code, created_by=request.user)
        room.quiz_completed = True
        room.save()
        return JsonResponse({'success': True})
    
    return JsonResponse({'error': 'Invalid request'}, status=400)

# API Views
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def room_api(request, room_code):
    room = get_object_or_404(Room, room_code=room_code)
    
    if not room.members.filter(id=request.user.id).exists():
        return Response({'error': 'Not a member'}, status=403)
    
    data = {
        'room_code': room.room_code,
        'topic': room.topic,
        'quiz_started': room.quiz_started,
        'quiz_completed': room.quiz_completed,
        'members_count': room.members.count()
    }
    
    return Response(data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def questions_api(request, room_code):
    room = get_object_or_404(Room, room_code=room_code)
    
    if not room.members.filter(id=request.user.id).exists():
        return Response({'error': 'Not a member'}, status=403)
    
    questions = Question.objects.filter(room=room).order_by('order')
    data = []
    
    for question in questions:
        data.append({
            'id': question.id,
            'question_text': question.question_text,
            'options': {
                'A': question.option_a,
                'B': question.option_b,
                'C': question.option_c,
                'D': question.option_d
            },
            'order': question.order
        })
    
    return Response(data)
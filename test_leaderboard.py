#!/usr/bin/env python3
"""
Test script to verify the dynamic leaderboard functionality
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from core.models import Room, Question, UserAnswer

def test_leaderboard():
    print("🧪 Testing Dynamic Leaderboard Functionality")
    print("=" * 50)
    
    # Create test users
    user1, _ = User.objects.get_or_create(username='testuser1', defaults={'email': 'test1@example.com'})
    user2, _ = User.objects.get_or_create(username='testuser2', defaults={'email': 'test2@example.com'})
    
    # Create test room
    room, _ = Room.objects.get_or_create(
        topic='Test Topic',
        defaults={'created_by': user1, 'quiz_started': True}
    )
    room.members.add(user1, user2)
    
    # Create test questions
    for i in range(3):
        Question.objects.get_or_create(
            room=room,
            order=i+1,
            defaults={
                'question_text': f'Test Question {i+1}?',
                'option_a': 'Option A',
                'option_b': 'Option B', 
                'option_c': 'Option C',
                'option_d': 'Option D',
                'correct_answer': 'A'
            }
        )
    
    questions = Question.objects.filter(room=room)
    
    # Simulate user1 answering correctly
    for i, question in enumerate(questions[:2]):  # Answer 2 out of 3
        UserAnswer.objects.get_or_create(
            user=user1,
            question=question,
            defaults={
                'selected_option': 'A',  # Correct answer
                'is_correct': True
            }
        )
    
    # Simulate user2 answering (1 correct, 1 incorrect)
    UserAnswer.objects.get_or_create(
        user=user2,
        question=questions[0],
        defaults={
            'selected_option': 'A',  # Correct
            'is_correct': True
        }
    )
    
    UserAnswer.objects.get_or_create(
        user=user2,
        question=questions[1],
        defaults={
            'selected_option': 'B',  # Incorrect
            'is_correct': False
        }
    )
    
    print(f"✅ Test room created: {room.room_code}")
    print(f"✅ {questions.count()} questions created")
    print(f"✅ User answers simulated")
    
    # Test leaderboard calculation
    total_questions = questions.count()
    
    for user in [user1, user2]:
        correct_answers = UserAnswer.objects.filter(
            user=user,
            question__room=room,
            is_correct=True
        ).count()
        
        total_answers = UserAnswer.objects.filter(
            user=user,
            question__room=room
        ).count()
        
        accuracy = (correct_answers / total_answers * 100) if total_answers > 0 else 0
        progress = (total_answers / total_questions * 100) if total_questions > 0 else 0
        
        print(f"📊 {user.username}: {correct_answers}/{total_questions} correct, {accuracy:.1f}% accuracy, {progress:.1f}% progress")
    
    print(f"\n🎯 Test room code: {room.room_code}")
    print("🌐 Start the server and visit this room to see live leaderboard updates!")
    print("💡 Try answering questions to see real-time ranking changes")

if __name__ == "__main__":
    test_leaderboard()
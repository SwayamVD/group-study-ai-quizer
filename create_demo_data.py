#!/usr/bin/env python3
"""
Create demo data for AI Study Room
Run this after setting up the application to create sample rooms and users for testing.
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from core.models import Room, Question, ChatMessage

def create_demo_data():
    print("🎭 Creating demo data for AI Study Room...")
    
    # Create demo users
    users = []
    for i, username in enumerate(['alice', 'bob', 'charlie'], 1):
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                'email': f'{username}@example.com',
                'first_name': username.capitalize()
            }
        )
        if created:
            user.set_password('demo123')
            user.save()
            print(f"✅ Created user: {username}")
        else:
            print(f"👤 User {username} already exists")
        users.append(user)
    
    # Create demo rooms
    room_topics = [
        "Python Programming Basics",
        "World War II History", 
        "Calculus and Derivatives",
        "Machine Learning Fundamentals"
    ]
    
    rooms = []
    for i, topic in enumerate(room_topics):
        room, created = Room.objects.get_or_create(
            topic=topic,
            defaults={
                'created_by': users[i % len(users)],
                'is_active': True
            }
        )
        if created:
            # Add members to room
            room.members.add(room.created_by)
            for user in users[:2]:  # Add first 2 users to each room
                room.members.add(user)
            print(f"🏠 Created room: {room.room_code} - {topic}")
        else:
            print(f"🏠 Room for '{topic}' already exists")
        rooms.append(room)
    
    # Create sample chat messages
    sample_messages = [
        "Hey everyone! Ready to study?",
        "I'm excited about this topic!",
        "Can someone explain the first concept?",
        "Let's start with the basics",
        "This is really helpful, thanks!"
    ]
    
    for room in rooms[:2]:  # Add messages to first 2 rooms
        for i, message_text in enumerate(sample_messages):
            user = users[i % len(users)]
            message, created = ChatMessage.objects.get_or_create(
                room=room,
                user=user,
                message=message_text
            )
            if created:
                print(f"💬 Added message to {room.room_code}")
    
    print("\n🎉 Demo data created successfully!")
    print("\n📊 Summary:")
    print(f"👥 Users: {User.objects.count()}")
    print(f"🏠 Rooms: {Room.objects.count()}")
    print(f"💬 Messages: {ChatMessage.objects.count()}")
    
    print("\n🔑 Demo Login Credentials:")
    print("Username: alice, Password: demo123")
    print("Username: bob, Password: demo123") 
    print("Username: charlie, Password: demo123")
    
    print(f"\n🏠 Sample Room Codes:")
    for room in Room.objects.all()[:3]:
        print(f"- {room.room_code}: {room.topic}")

if __name__ == "__main__":
    create_demo_data()
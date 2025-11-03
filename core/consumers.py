import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth.models import User
from .models import Room, ChatMessage

class RoomConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_code = self.scope['url_route']['kwargs']['room_code']
        self.room_group_name = f'room_{self.room_code}'

        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        message_type = text_data_json.get('type', 'chat_message')
        
        if message_type == 'chat_message':
            message = text_data_json['message']
            username = text_data_json['username']
            
            # Save message to database
            await self.save_message(username, message)
            
            # Send message to room group
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'chat_message',
                    'message': message,
                    'username': username,
                    'timestamp': text_data_json.get('timestamp', '')
                }
            )
        elif message_type == 'quiz_update':
            # Handle quiz updates (start quiz, next question, etc.)
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'quiz_update',
                    'data': text_data_json.get('data', {})
                }
            )
        elif message_type == 'leaderboard_update':
            # Handle leaderboard updates
            leaderboard_data = await self.get_leaderboard_data()
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'leaderboard_update',
                    'leaderboard': leaderboard_data
                }
            )

    async def chat_message(self, event):
        message = event['message']
        username = event['username']
        timestamp = event['timestamp']

        # Send message to WebSocket
        await self.send(text_data=json.dumps({
            'type': 'chat_message',
            'message': message,
            'username': username,
            'timestamp': timestamp
        }))

    async def quiz_update(self, event):
        # Send quiz update to WebSocket
        await self.send(text_data=json.dumps({
            'type': 'quiz_update',
            'data': event['data']
        }))

    async def leaderboard_update(self, event):
        # Get fresh leaderboard data and send to WebSocket
        leaderboard_data = await self.get_leaderboard_data()
        await self.send(text_data=json.dumps({
            'type': 'leaderboard_update',
            'leaderboard': leaderboard_data
        }))

    @database_sync_to_async
    def save_message(self, username, message):
        try:
            user = User.objects.get(username=username)
            room = Room.objects.get(room_code=self.room_code)
            ChatMessage.objects.create(
                room=room,
                user=user,
                message=message
            )
        except (User.DoesNotExist, Room.DoesNotExist):
            pass

    @database_sync_to_async
    def get_leaderboard_data(self):
        try:
            from .models import UserAnswer, Question
            room = Room.objects.get(room_code=self.room_code)
            
            # Get all questions for this room
            questions = Question.objects.filter(room=room)
            total_questions = questions.count()
            
            if total_questions == 0:
                return []
            
            leaderboard = []
            for member in room.members.all():
                # Count correct answers for this user
                correct_answers = UserAnswer.objects.filter(
                    user=member,
                    question__room=room,
                    is_correct=True
                ).count()
                
                # Count total answers for this user
                total_answers = UserAnswer.objects.filter(
                    user=member,
                    question__room=room
                ).count()
                
                accuracy = (correct_answers / total_answers * 100) if total_answers > 0 else 0
                
                leaderboard.append({
                    'username': member.username,
                    'score': correct_answers,
                    'total_answered': total_answers,
                    'total_questions': total_questions,
                    'accuracy': round(accuracy, 1),
                    'progress': round((total_answers / total_questions * 100), 1) if total_questions > 0 else 0
                })
            
            # Sort by score (descending), then by accuracy (descending)
            leaderboard.sort(key=lambda x: (x['score'], x['accuracy']), reverse=True)
            
            return leaderboard
            
        except Exception as e:
            print(f"Error getting leaderboard data: {e}")
            return []
# AI Study Room - Virtual Group Study with AI Quiz Master

A Django web application that enables collaborative learning through virtual study rooms with real-time chat and AI-generated quizzes.

## Features

- **User Authentication**: Sign up, login, logout with Django's built-in auth
- **Study Rooms**: Create and join rooms with unique codes
- **Real-time Chat**: WebSocket-powered chat using Django Channels
- **AI Quiz Master**: Generate quizzes using Google Gemini API
- **Leaderboards**: Track scores and compete with friends
- **Responsive UI**: Clean Bootstrap-based interface

## Quick Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Gemini API
1. Get your Gemini API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Update `GEMINI_API_KEY` in `config/settings.py`:
```python
GEMINI_API_KEY = 'your-actual-gemini-api-key-here'
```

### 3. Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Create Superuser
```bash
python manage.py createsuperuser
```

### 5. Start Development Server
```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000` to access the application.

## Usage

### Creating a Study Room
1. Sign up or login
2. Click "Create Room" from dashboard
3. Enter a study topic (e.g., "Python Programming", "World History")
4. Share the generated room code with friends

### Joining a Room
1. Get a room code from a friend
2. Click "Join Room" and enter the code
3. Start chatting and learning together

### Starting a Quiz
1. Room creator can click "Start Quiz" 
2. AI generates 5 questions based on the room topic
3. All members answer individually
4. View results on the leaderboard

## Technical Stack

- **Backend**: Django 5.2.7, Django Channels, Django REST Framework
- **Database**: SQLite (development)
- **WebSockets**: Django Channels with in-memory channel layer
- **AI**: Google Gemini API for quiz generation
- **Frontend**: Bootstrap 5, vanilla JavaScript
- **Real-time**: WebSocket connections for chat and quiz updates

## Project Structure

```
├── config/                 # Django settings and configuration
├── core/                   # Main application
│   ├── models.py          # Database models (Room, Question, etc.)
│   ├── views.py           # Views and API endpoints
│   ├── consumers.py       # WebSocket consumers
│   ├── gemini_service.py  # AI quiz generation
│   └── templatetags/      # Custom template filters
├── templates/             # HTML templates
├── static/               # CSS and static files
└── requirements.txt      # Python dependencies
```

## Models

- **Room**: Study rooms with topics and member management
- **Question**: AI-generated quiz questions
- **UserAnswer**: Individual user responses
- **ChatMessage**: Real-time chat messages

## API Endpoints

- `GET /api/room/<code>/` - Room information
- `GET /api/room/<code>/questions/` - Quiz questions
- `POST /room/<code>/start-quiz/` - Start quiz (creator only)
- `POST /room/<code>/submit-answer/` - Submit quiz answer
- `POST /room/<code>/complete-quiz/` - Complete quiz (creator only)

## Development Notes

- WebSocket connections use `ws://` for development
- For production, configure Redis for channel layers
- Add proper error handling for Gemini API failures
- Consider rate limiting for API calls

## Hackathon Ready! 🚀

This application is designed for hackathon presentations with:
- Complete user flow from signup to quiz completion
- Real-time features that demo well
- AI integration that's impressive but simple
- Clean, professional UI
- Easy setup and deployment

Perfect for showcasing collaborative learning, real-time web technologies, and AI integration!
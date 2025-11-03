import json
import requests
from django.conf import settings

class GeminiQuizGenerator:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.base_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"

    def generate_quiz(self, topic, num_questions=5):
        """Generate quiz questions using Gemini API"""
        
        prompt = f"""Generate {num_questions} multiple-choice questions on the topic: "{topic}". 
        
        Return ONLY a valid JSON array with this exact format:
        [
            {{
                "question": "Question text here?",
                "options": ["Option A", "Option B", "Option C", "Option D"],
                "correct_answer": "A"
            }}
        ]
        
        Requirements:
        - Each question should be clear and educational
        - Options should be plausible but only one correct
        - correct_answer should be "A", "B", "C", or "D"
        - No additional text, just the JSON array"""

        payload = {
            "contents": [{
                "parts": [{
                    "text": prompt
                }]
            }]
        }

        try:
            response = requests.post(
                f"{self.base_url}?key={self.api_key}",
                headers={'Content-Type': 'application/json'},
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                generated_text = result['candidates'][0]['content']['parts'][0]['text']
                
                # Clean up the response to extract JSON
                generated_text = generated_text.strip()
                if generated_text.startswith('```json'):
                    generated_text = generated_text[7:]
                if generated_text.endswith('```'):
                    generated_text = generated_text[:-3]
                
                questions = json.loads(generated_text)
                return questions
            else:
                print(f"Gemini API Error: {response.status_code} - {response.text}")
                return self.get_fallback_questions(topic)
                
        except Exception as e:
            print(f"Error generating quiz: {str(e)}")
            return self.get_fallback_questions(topic)

    def get_fallback_questions(self, topic):
        """Fallback questions when API fails"""
        return [
            {
                "question": f"What is a key concept related to {topic}?",
                "options": ["Concept A", "Concept B", "Concept C", "Concept D"],
                "correct_answer": "A"
            },
            {
                "question": f"Which of the following best describes {topic}?",
                "options": ["Description A", "Description B", "Description C", "Description D"],
                "correct_answer": "B"
            },
            {
                "question": f"What is an important application of {topic}?",
                "options": ["Application A", "Application B", "Application C", "Application D"],
                "correct_answer": "C"
            },
            {
                "question": f"Which principle is fundamental to {topic}?",
                "options": ["Principle A", "Principle B", "Principle C", "Principle D"],
                "correct_answer": "D"
            },
            {
                "question": f"How does {topic} relate to modern technology?",
                "options": ["Relation A", "Relation B", "Relation C", "Relation D"],
                "correct_answer": "A"
            }
        ]
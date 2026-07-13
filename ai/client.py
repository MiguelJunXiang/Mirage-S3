"""DeepSeek AI client"""
from openai import OpenAI
from config.settings import Config

class DeepSeekClient:
    """Client for DeepSeek API"""
    
    def __init__(self):
        self.config = Config.from_env()
        self.client = OpenAI(
            api_key=self.config.deepseek_api_key,
            base_url="https://api.deepseek.com/v1",
        )
    
    def generate(self, system: str, user: str, temperature: float = 0.1, max_tokens: int = 500) -> str:
        """Generate response from AI"""
        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user}
                ],
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"DEBUG: AI Error: {str(e)}")  # Debug line
            raise Exception(f"AI generation failed: {str(e)}")
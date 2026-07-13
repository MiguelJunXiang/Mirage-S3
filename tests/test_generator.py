"""AI command generation"""
from ai.client import DeepSeekClient
from config.prompts import SYSTEM_PROMPT, build_ai_prompt
import re

class CommandGenerator:
    def __init__(self):
        self.client = DeepSeekClient()
    
    async def generate(self, task: str) -> str:
        """Generate command from natural language"""
        try:
            response = self.client.generate(
                system=SYSTEM_PROMPT,
                user=build_ai_prompt(task)
            )
            
            # Clean response
            command = self._clean_response(response)
            return command
        except Exception as e:
            return f"echo 'Error: {str(e)}'"
    
    def _clean_response(self, response: str) -> str:
        """Clean AI response"""
        cleaned = response.strip()
        cleaned = re.sub(r'^```bash\s*', '', cleaned)
        cleaned = re.sub(r'^```\s*', '', cleaned)
        cleaned = re.sub(r'\s*```$', '', cleaned)
        cleaned = re.sub(r'^#!.*\n', '', cleaned)
        return cleaned
"""AI command generation"""
import re
from ai.client import DeepSeekClient
from config.prompts import SYSTEM_PROMPT, build_ai_prompt

class CommandGenerator:
    """Generate S3-safe commands using AI"""
    
    def __init__(self):
        self.client = DeepSeekClient()
    
    async def generate(self, task: str) -> str:
        """Generate command from natural language task"""
        try:
            response = self.client.generate(
                system=SYSTEM_PROMPT,
                user=build_ai_prompt(task)
            )
            
            # Clean the response
            command = self._clean_response(response)
            return command
            
        except Exception as e:
            return f"echo 'Error generating command: {str(e)}'"
    
    def _clean_response(self, response: str) -> str:
        """Clean AI response by removing markdown and extra formatting"""
        cleaned = response.strip()
        
        # Remove markdown code blocks
        cleaned = re.sub(r'^```bash\s*', '', cleaned)
        cleaned = re.sub(r'^```\s*', '', cleaned)
        cleaned = re.sub(r'\s*```$', '', cleaned)
        
        # Remove shebang lines
        cleaned = re.sub(r'^#!.*\n', '', cleaned)
        
        # Remove explanatory text that might be included
        lines = cleaned.split('\n')
        cleaned_lines = []
        for line in lines:
            # Keep lines that look like commands (start with command or common bash constructs)
            if line.strip() and not line.strip().startswith('#') or line.strip().startswith('#!'):
                cleaned_lines.append(line)
            elif line.strip().startswith('#') and 'echo' in line:
                # Keep comment lines that might be part of the script
                cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines) if cleaned_lines else cleaned
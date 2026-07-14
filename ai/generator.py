"""AI command generation with file operations"""
import re
from ai.client import DeepSeekClient
from config.prompts import SYSTEM_PROMPT, build_ai_prompt

class CommandGenerator:
    """Generate S3-safe commands using AI"""
    
    def __init__(self, workspace=None):
        self.client = DeepSeekClient()
        self.workspace = workspace
    
    def set_workspace(self, workspace):
        """Set workspace for file operations"""
        self.workspace = workspace
    
    async def generate(self, task: str) -> str:
        """Generate command from natural language task"""
        try:
            response = self.client.generate(
                system=SYSTEM_PROMPT,
                user=build_ai_prompt(task)
            )
            
            # Clean the response
            command = self._clean_response(response)
            
            # Fix common issues
            command = self._fix_command(command)
            
            # Make it compatible with the environment
            command = self._ensure_compatibility(command)
            
            return command
            
        except Exception as e:
            return f"echo 'Error generating command: {str(e)}'"
    
    def _clean_response(self, response: str) -> str:
        """Clean AI response"""
        cleaned = response.strip()
        
        # Remove markdown code blocks
        cleaned = re.sub(r'^```bash\s*', '', cleaned)
        cleaned = re.sub(r'^```\s*', '', cleaned)
        cleaned = re.sub(r'\s*```$', '', cleaned)
        
        # Remove shebang lines
        cleaned = re.sub(r'^#!.*\n', '', cleaned)
        
        # Remove trailing backslashes
        cleaned = re.sub(r'\\\s*$', '', cleaned)
        
        # Remove explanatory text
        lines = cleaned.split('\n')
        cleaned_lines = []
        for line in lines:
            if line.strip() and (not line.strip().startswith('#') or line.strip().startswith('#!')):
                cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines) if cleaned_lines else cleaned
    
    def _fix_command(self, command: str) -> str:
        """Fix common command issues"""
        # Fix while loop syntax: "while read f do" -> "while read f; do"
        command = re.sub(r'while\s+read\s+(\w+)\s+do', r'while read \1; do', command)
        
        # Fix "done &&" -> "; done &&"
        command = re.sub(r'done\s*&&', r'; done &&', command)
        
        # Fix missing semicolon before done: "command done" -> "command; done"
        command = re.sub(r'([^;])\s+done\s*$', r'\1; done', command)
        
        # Remove trailing backslashes
        command = re.sub(r'\\\s*$', '', command)
        
        # Fix multiple spaces
        command = re.sub(r'\s+', ' ', command)
        
        return command
    
    def _ensure_compatibility(self, command: str) -> str:
        """Ensure command is compatible with the environment"""
        # Convert find -exec to xargs
        if 'find' in command and '-exec' in command:
            if 'grep' in command:
                match = re.search(r'find\s+([^\s]+)\s+-name\s+"([^"]+)"\s+-exec\s+grep\s+([^;]+);', command)
                if match:
                    path = match.group(1)
                    pattern = match.group(2)
                    grep_args = match.group(3).strip()
                    return f"grep -r {grep_args} {path} --include='{pattern}' 2>/dev/null"
            
            command = command.replace('-exec', '| xargs')
            command = command.replace('{}', '')
            command = command.replace(';', '')
        
        # Convert sed -i to sed with temp file (if sed -i is used)
        if 'sed -i' in command:
            # This is more complex - for now, just warn
            pass
        
        return command
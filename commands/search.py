"""Search commands"""
from commands.base import Command

class SearchCommand(Command):
    """Search for content in files"""
    
    def execute(self, pattern: str, path: str = "/s3/") -> str:
        """Search for pattern in path"""
        if not path.startswith('/s3/'):
            path = f"/s3/{path}"
        
        # Escape single quotes in pattern
        pattern = pattern.replace("'", "'\\''")
        
        return f"grep -r --color=always '{pattern}' {path} 2>/dev/null || echo '🔍 No matches found'"
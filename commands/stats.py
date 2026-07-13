"""Statistics commands"""
from commands.base import Command

class StatsCommand(Command):
    """Generate statistics about S3 storage"""
    
    def execute(self, path: str = "/s3/") -> str:
        """Generate stats for the given path"""
        if not path.startswith('/s3/'):
            path = f"/s3/{path}"
        
        commands = [
            f"echo '📊 Statistics for: {path}'",
            f"echo '─────────────────────────────'",
            f"echo '📁 Total files: $(find {path} -type f 2>/dev/null | wc -l)'",
            f"echo '📊 Total size: $(du -sh {path} 2>/dev/null || echo \"N/A\")'",
            f"echo '📁 File types:'",
            f"find {path} -type f 2>/dev/null | sed 's/.*\\.//' | sort | uniq -c | sort -rn | head -10 | sed 's/^/  /'"
        ]
        return " && ".join(commands)
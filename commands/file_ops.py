"""File operation commands"""
from commands.base import Command

class ListCommand(Command):
    """List files command"""
    def execute(self, path: str = "/s3/"):
        if not path.startswith('/s3/'):
            path = f"/s3/{path}"
        return f"ls -lah {path}"

class ReadCommand(Command):
    """Read file command"""
    def execute(self, path: str):
        if not path.startswith('/s3/'):
            path = f"/s3/{path}"
        return f"cat {path}"

class WriteCommand(Command):
    """Write file command"""
    def execute(self, path: str, content: str):
        if not path.startswith('/s3/'):
            path = f"/s3/{path}"
        # Escape single quotes in content
        content = content.replace("'", "'\\''")
        return f"echo '{content}' > {path}"

class DeleteCommand(Command):
    """Delete file command"""
    def execute(self, path: str):
        if not path.startswith('/s3/'):
            path = f"/s3/{path}"
        return f"rm -f {path}"

class MoveCommand(Command):
    """Move/rename file command"""
    def execute(self, old: str, new: str):
        if not old.startswith('/s3/'):
            old = f"/s3/{old}"
        if not new.startswith('/s3/'):
            new = f"/s3/{new}"
        return f"mv {old} {new}"
"""Base command class"""

class Command:
    """Base class for all commands"""
    
    def __init__(self, workspace=None):
        self.workspace = workspace
    
    def execute(self, *args, **kwargs):
        """Execute the command"""
        raise NotImplementedError("Subclasses must implement execute()")
    
    def to_string(self) -> str:
        """Convert command to string"""
        raise NotImplementedError("Subclasses must implement to_string()")
"""User input handling"""

class InputHandler:
    """Handles all user input with validation"""
    
    @staticmethod
    def get_choice(prompt: str = "👉 Choice (0-8): ") -> str:
        """Get menu choice"""
        return input(prompt).strip()
    
    @staticmethod
    def get_input(prompt: str, default: str = None) -> str:
        """Get user input with optional default"""
        if default:
            prompt = f"{prompt} (default {default}): "
        value = input(prompt).strip()
        return value if value else default
    
    @staticmethod
    def get_yes_no(prompt: str) -> bool:
        """Get yes/no confirmation"""
        response = input(f"{prompt} (y/n): ").strip().lower()
        return response == 'y'
    
    @staticmethod
    def get_confirmation(prompt: str, confirm_word: str = "yes") -> bool:
        """Get confirmation with specific word"""
        response = input(f"{prompt}? ({confirm_word}/no): ").strip().lower()
        return response == confirm_word
    
    @staticmethod
    def get_path(prompt: str) -> str:
        """Get a path and ensure it starts with /s3/"""
        path = input(prompt).strip()
        if path and not path.startswith('/s3/'):
            path = f"/s3/{path}"
        return path
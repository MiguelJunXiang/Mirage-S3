"""Console output formatting"""

class Printer:
    """Handles all console output with colors and formatting"""
    
    @staticmethod
    def header(title: str):
        """Print a header"""
        print("\n" + "="*60)
        print(f"🚀 {title}")
        print("="*60)
    
    @staticmethod
    def menu():
        """Print main menu"""
        print("\n" + "="*60)
        print("📋 MENU:")
        print("  1. 📋 List files")
        print("  2. 🤖 AI Command (natural language)")
        print("  3. 📖 Read file")
        print("  4. ✏️ Write file")
        print("  5. 🗑️ Delete file")
        print("  6. 🔄 Rename/Move")
        print("  7. 📊 Statistics")
        print("  8. 🔍 Search")
        print("  0. ❌ Exit")
        print("-"*60)
    
    @staticmethod
    def success(message: str):
        """Print success message"""
        print(f"✅ {message}")
    
    @staticmethod
    def error(message: str):
        """Print error message"""
        print(f"❌ {message}")
    
    @staticmethod
    def info(message: str):
        """Print info message"""
        print(f"ℹ️ {message}")
    
    @staticmethod
    def warning(message: str):
        """Print warning message"""
        print(f"⚠️ {message}")
    
    @staticmethod
    def command_preview(cmd: str, is_multi: bool = False):
        """Preview command before execution"""
        if is_multi:
            print(f"\n📝 Script:")
            lines = cmd.split('\n')
            for i, line in enumerate(lines[:5]):
                print(f"  {line}")
            if len(lines) > 5:
                print(f"  ... ({len(lines) - 5} more lines)")
        else:
            print(f"\n📝 Command: {cmd}")
    
    @staticmethod
    def result(output: str):
        """Print command result"""
        if output:
            print(f"\n📊 Result:\n{output}")
        else:
            print("\n✅ Done")
    
    @staticmethod
    def executing():
        """Print executing status"""
        print(f"\n🚀 Executing...")
    
    @staticmethod
    def connection_success():
        """Print connection success"""
        print("✅ Connected to Qiniu")
    
    @staticmethod
    def connection_failed(error: str):
        """Print connection failure"""
        print(f"❌ Connection failed: {error}")
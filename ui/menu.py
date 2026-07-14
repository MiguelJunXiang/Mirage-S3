"""Menu system for S3 File Manager"""
import sys
from typing import Optional
import re
from ui.printer import Printer
from ui.input_handler import InputHandler
from core.executor import CommandExecutor
from ai.generator import CommandGenerator
from commands.analytics_command import AnalyticsCommands
from commands.command_inspector import CommandInspector
from commands.memory_commands import MemoryCommands

class Menu:
    """Main menu interface"""
    
    def __init__(self, workspace):
        self.workspace = workspace
        self.printer = Printer()
        self.input = InputHandler()
        self.executor = CommandExecutor(workspace)
        self.ai_generator = CommandGenerator()
        self.ai_generator.set_workspace(workspace)
        self.analytics = AnalyticsCommands(workspace)
        self.memory = MemoryCommands(workspace)
        self.inspector = CommandInspector()
        
        # Add new special commands
        self.special_commands = {
            'inspect': self._handle_inspect,
            'triggers': self._handle_show_triggers,
            'debug': self._handle_debug_mode
        }
        
        self.debug_mode = False
    
    async def run(self):
        """Run the main menu loop"""
        self.printer.header("S3 FILE MANAGER")
        self._show_welcome()
        
        while True:
            try:
                user_input = self.input.get_input("📝 > ")
                
                if not user_input:
                    continue
                
                should_continue = await self.process_command(user_input)
                
                if not should_continue:
                    break
                    
            except KeyboardInterrupt:
                self.printer.info("\nGoodbye!")
                break
            except EOFError:
                self.printer.info("\nGoodbye!")
                break
            except Exception as e:
                self.printer.error(f"Error: {str(e)}")
                continue
    
    async def process_command(self, command: str) -> bool:
        """Process user input command"""
        command = command.strip()
        
        if not command:
            return True
        
        # Exit commands
        if command.lower() in ['exit', 'quit', 'q', 'bye']:
            self.printer.info("Goodbye! 👋")
            return False
        
        # Help commands
        if command.lower() in ['help', '?', 'h']:
            self._show_help()
            return True
        
        # ==== SPECIAL COMMANDS ====
        # Check for special commands like inspect, triggers, debug
        for cmd, handler in self.special_commands.items():
            if command.lower().startswith(cmd):
                await handler(command)
                return True
        
        # ==== Check for Memory commands ====
        memory_keywords = ['save memory', 'list memories', 'archive all', 
                          'summarize cloud', 'search.*=', 'memory summary']
        if any(re.search(kw, command.lower()) for kw in memory_keywords):
            result = await self.memory.execute(command)
            print(result)
            return True
        
        # ==== Check for JSON operations ====
        if self._is_json_operation(command):
            return await self._process_ai_command(command)
        
        # ==== Analytics commands ====
        if self._is_analytics_command(command):
            self.printer.info("📊 Running analytics...")
            try:
                result = await self.analytics.execute(command)
                print(result)
                return True
            except Exception as e:
                self.printer.error(f"Analytics error: {str(e)}")
                return True
        
        # ==== AI command generation ====
        if self._is_ai_command(command):
            return await self._process_ai_command(command)
        
        # ==== Direct shell command ====
        if self._is_direct_command(command):
            success, output = await self.executor.execute(command)
            if success:
                print(output if output else "✅ Done")
            else:
                self.printer.error(output)
            return True
        
        # Unknown command
        self.printer.warning("Unknown command. Type 'help' for available commands.")
        return True
    
    # ============ SPECIAL COMMAND HANDLERS ============
    
    async def _handle_inspect(self, command: str):
        """Handle inspect command"""
        # Extract the command to inspect
        parts = command.split(' ', 1)
        if len(parts) < 2:
            print("❌ Usage: inspect <command>")
            print("   Example: inspect ls -la /s3/")
            return
        
        cmd_to_inspect = parts[1]
        result = self.inspector.explain(cmd_to_inspect)
        print(result)
    
    async def _handle_show_triggers(self, command: str):
        """Show all trigger keywords"""
        result = self.inspector.show_all_triggers()
        print(result)
    
    async def _handle_debug_mode(self, command: str):
        """Toggle debug mode"""
        self.debug_mode = not self.debug_mode
        status = "ON" if self.debug_mode else "OFF"
        print(f"🐛 Debug mode: {status}")
        if self.debug_mode:
            print("ℹ️ Commands will show inspection before execution")
    
    # ============ COMMAND DETECTION ============
    
    def _is_analytics_command(self, command: str) -> bool:
        """Check if command is an analytics request"""
        command_lower = command.lower()
        analytics_keywords = ['summary', 'overview', 'status', 'stats',
                              'duplicate', 'duplicates', 'copies',
                              'cleanup', 'unused', 'old', 'analyze',
                              'storage', 'insight', 'report']
        return any(keyword in command_lower for keyword in analytics_keywords)
    
    def _is_ai_command(self, command: str) -> bool:
        """Check if command should be handled by AI"""
        command_lower = command.lower()
        ai_keywords = ['find', 'list', 'delete', 'move', 'copy', 'create', 
                       'show', 'download', 'upload', 'search', 'make', 
                       'remove', 'rename', 'mkdir', 'rmdir', 'cat', 
                       'head', 'tail', 'grep', 'sort', 'uniq', 
                       'summarize', 'analyze', 'read', 'write', 'edit',
                       'modify', 'update', 'view', 'add', 'change', 'set']
        return any(keyword in command_lower for keyword in ai_keywords)
    
    def _is_json_operation(self, command: str) -> bool:
        """Check if command involves JSON operations"""
        command_lower = command.lower()
        has_json_file = re.search(r'[^\s]+\.json', command_lower)
        if not has_json_file:
            return False
        
        op_keywords = ['add', 'remove', 'delete', 'update', 'change', 'set', 'edit', 'modify']
        return any(kw in command_lower for kw in op_keywords)
    
    def _is_direct_command(self, command: str) -> bool:
        """Check if command is a direct shell command"""
        return True
    
    # ============ COMMAND PROCESSORS ============
    
    async def _process_ai_command(self, command: str) -> bool:
        """Process an AI command"""
        # If debug mode is on, show inspection
        if self.debug_mode:
            inspection = self.inspector.explain(command)
            print(inspection)
            if not self.input.get_yes_no("Continue with AI processing"):
                return True
        
        self.printer.info("🤖 Generating command with AI...")
        try:
            generated = await self.ai_generator.generate(command)
            
            self.printer.command_preview(generated)
            
            if self.input.get_yes_no("Execute this command"):
                success, output = await self.executor.execute(generated, confirm=False)
                if success:
                    print(output if output else "✅ Command executed successfully")
                else:
                    self.printer.error(output)
        except Exception as e:
            self.printer.error(f"AI error: {str(e)}")
        return True
    
    # ============ UI HELPERS ============
    
    def _show_welcome(self):
        """Show welcome message"""
        print("""
💡 Try these commands:
  • "inspect: ls -la /s3/" - See what triggers a command
  • "triggers" - Show all trigger keywords
  • "debug" - Toggle debug mode
  • "Show summary" - Storage analytics
  • "ai: List all PDF files" - Explicit AI command
  • "ls -la /s3/" - Direct shell command
  • "help" - Show full help menu
""")
    
    def _show_help(self):
        """Show comprehensive help menu"""
        help_text = """
╔══════════════════════════════════════════════════════════════╗
║                    AVAILABLE COMMANDS                       ║
╚══════════════════════════════════════════════════════════════╝

🔍 COMMAND INSPECTION (NEW!)
  ────────────────────────────────────────────────────────────
  • "inspect: <command>" - See what triggers the command
  • "triggers" - Show all trigger keywords
  • "debug" - Toggle debug mode

🤖 AI COMMANDS
  ────────────────────────────────────────────────────────────
  • Direct: "ai: List all JSON files"
  • Natural: "Find all PDF files"
  • Natural: "Delete old log files"
  • Natural: "Analyze file: config.json"

📊 ANALYTICS COMMANDS
  ────────────────────────────────────────────────────────────
  • "Show summary" - Storage overview
  • "Find duplicates" - Find duplicate files
  • "Cleanup" - Cleanup suggestions
  • "Analyze file: data.csv" - File analysis

📚 MEMORY COMMANDS (NEW!)
  ────────────────────────────────────────────────────────────
  • "save memory <id>: <content>" - Save a memory
  • "list memories" - List all memories
  • "archive all" - Archive to cloud (JSONL)
  • "summarize cloud" - AI-summarize cloud memories
  • "search key=value" - Search memories

💻 DIRECT SHELL COMMANDS
  ────────────────────────────────────────────────────────────
  • "ls -la /s3/" - List files
  • "cat /s3/file.txt" - View file
  • "find /s3/ -name '*.pdf'" - Search

💡 TIP: Use "inspect: <command>" to see how your command will be handled!
"""
        print(help_text)
"""User interface menu system"""
from ui.printer import Printer
from ui.input_handler import InputHandler
from core.executor import CommandExecutor
from core.workspace import S3Workspace
from ai.generator import CommandGenerator
from commands.file_ops import ListCommand, ReadCommand, WriteCommand, DeleteCommand, MoveCommand
from commands.stats import StatsCommand
from commands.search import SearchCommand

class Menu:
    """Main menu system"""
    
    def __init__(self, workspace: S3Workspace):
        self.workspace = workspace
        self.executor = CommandExecutor(workspace)
        self.generator = CommandGenerator()
        self.printer = Printer()
        self.input = InputHandler()
        self.running = True
    
    async def run(self):
        """Main menu loop"""
        self.printer.header("S3 FILE MANAGER")
        
        while self.running:
            self.printer.menu()
            choice = self.input.get_choice()
            await self._handle_choice(choice)
    
    async def _handle_choice(self, choice: str):
        """Handle menu choices"""
        handlers = {
            '0': self._exit,
            '1': self._list_files,
            '2': self._ai_command,
            '3': self._read_file,
            '4': self._write_file,
            '5': self._delete_file,
            '6': self._rename_file,
            '7': self._show_stats,
            '8': self._search_files
        }
        
        handler = handlers.get(choice)
        if handler:
            await handler()
        else:
            self.printer.error("Invalid choice")
        
        if self.running and choice != '0':
            input("\n⏎ Press Enter...")
    
    async def _list_files(self):
        """List files in S3"""
        path = self.input.get_input("Path", "/s3/")
        if not path:
            path = "/s3/"
        cmd = ListCommand().execute(path)
        result = await self.executor.quick_execute(cmd)
        self.printer.result(result)
    
    async def _ai_command(self):
        """Generate and execute AI command"""
        task = self.input.get_input("🎯 What to do? (natural language): ")
        if not task:
            return
        
        self.printer.info("Generating command...")
        cmd = await self.generator.generate(task)
        
        if not cmd or cmd.startswith("echo 'Error"):
            self.printer.error("Failed to generate command")
            return
        
        success, result = await self.executor.execute(cmd)
        if success:
            self.printer.result(result)
        else:
            self.printer.error(result)
    
    async def _read_file(self):
        """Read a file"""
        path = self.input.get_path("📖 File path: ")
        if not path:
            return
        cmd = ReadCommand().execute(path)
        result = await self.executor.quick_execute(cmd)
        self.printer.result(result)
    
    async def _write_file(self):
        """Write content to a file"""
        path = self.input.get_path("📝 File path: ")
        if not path:
            return
        content = self.input.get_input("📝 Content: ")
        if not content:
            self.printer.warning("No content provided")
            return
        cmd = WriteCommand().execute(path, content)
        result = await self.executor.quick_execute(cmd)
        self.printer.result(result)
    
    async def _delete_file(self):
        """Delete a file"""
        path = self.input.get_path("🗑️ File path: ")
        if not path:
            return
        
        if not self.input.get_confirmation(f"Delete {path}", "yes"):
            self.printer.info("Cancelled")
            return
        
        cmd = DeleteCommand().execute(path)
        result = await self.executor.quick_execute(cmd)
        self.printer.result(result)
    
    async def _rename_file(self):
        """Rename/move a file"""
        old = self.input.get_path("Current path: ")
        if not old:
            return
        new = self.input.get_path("New path: ")
        if not new:
            return
        
        cmd = MoveCommand().execute(old, new)
        result = await self.executor.quick_execute(cmd)
        self.printer.result(result)
    
    async def _show_stats(self):
        """Show statistics"""
        path = self.input.get_input("Path", "/s3/")
        if not path:
            path = "/s3/"
        cmd = StatsCommand().execute(path)
        result = await self.executor.quick_execute(cmd)
        self.printer.result(result)
    
    async def _search_files(self):
        """Search for content"""
        pattern = self.input.get_input("🔍 Search term: ")
        if not pattern:
            return
        path = self.input.get_input("Path", "/s3/")
        if not path:
            path = "/s3/"
        cmd = SearchCommand().execute(pattern, path)
        result = await self.executor.quick_execute(cmd)
        self.printer.result(result)
    
    async def _exit(self):
        """Exit the application"""
        self.printer.info("Goodbye!")
        self.running = False
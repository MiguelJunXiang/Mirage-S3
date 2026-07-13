"""Command execution logic"""
from core.validator import CommandValidator
from ui.printer import Printer
from ui.input_handler import InputHandler

class CommandExecutor:
    """Executes validated commands"""
    
    def __init__(self, workspace):
        self.workspace = workspace
        self.validator = CommandValidator()
        self.printer = Printer()
        self.input = InputHandler()
    
    async def execute(self, cmd: str, confirm: bool = True) -> tuple[bool, str]:
        """Execute a command after validation"""
        
        # Validate first
        valid, msg = self.validator.validate(cmd)
        if not valid:
            return False, msg
        
        # Show preview
        is_multi = '\n' in cmd
        self.printer.command_preview(cmd, is_multi)
        
        # Confirm
        if confirm and not self.input.get_yes_no("Execute"):
            return False, "❌ Cancelled"
        
        try:
            self.printer.executing()
            
            # Prepare command for execution
            if is_multi:
                escaped = cmd.replace("'", "'\\''")
                full_cmd = f"bash -c '{escaped}'"
            else:
                full_cmd = cmd
            
            # Execute
            result = await self.workspace.execute(full_cmd)
            
            output = result.stdout.decode('utf-8', errors='ignore') if result.stdout else ""
            error = result.stderr.decode('utf-8', errors='ignore') if result.stderr else ""
            
            if error:
                return False, f"⚠️ Error: {error}\nOutput: {output[:500]}"
            
            return True, output if output else "✅ Done"
            
        except Exception as e:
            return False, f"❌ Failed: {str(e)}"
    
    async def quick_execute(self, cmd: str) -> str:
        """Execute a command without AI generation"""
        self.printer.command_preview(cmd)
        
        if not self.input.get_yes_no("Execute"):
            return "❌ Cancelled"
        
        try:
            result = await self.workspace.execute(cmd)
            output = result.stdout.decode('utf-8', errors='ignore') if result.stdout else ""
            error = result.stderr.decode('utf-8', errors='ignore') if result.stderr else ""
            
            if error:
                return f"⚠️ Error: {error}"
            
            return output if output else "✅ Done"
            
        except Exception as e:
            return f"❌ Failed: {str(e)}"
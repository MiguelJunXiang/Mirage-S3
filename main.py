"""Main entry point for S3 File Manager"""
import asyncio
import sys
from core.workspace import S3Workspace
from ui.menu import Menu
from ui.printer import Printer

async def main():
    printer = Printer()
    
    try:
        printer.header("INITIALIZING S3 FILE MANAGER")
        printer.info("Connecting to Qiniu...")
        
        workspace = S3Workspace()
        workspace.connect()  # Fast sync connection
        printer.connection_success()
        
        # Run menu
        menu = Menu(workspace)
        await menu.run()
        
    except KeyboardInterrupt:
        printer.info("Goodbye!")
        sys.exit(0)
    except Exception as e:
        printer.error(f"Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
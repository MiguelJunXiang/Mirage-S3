"""Memory management commands"""
import json
import re
from memory.memory_manager import MemoryManager
from ui.printer import Printer

class MemoryCommands:
    """Handle memory-related commands"""
    
    def __init__(self, workspace):
        self.workspace = workspace
        self.memory = MemoryManager(workspace)
        self.printer = Printer()
    
    async def execute(self, command: str) -> str:
        """Execute a memory command"""
        command_lower = command.lower()
        
        if 'save memory' in command_lower:
            return await self._save_memory(command)
        
        elif 'list memories' in command_lower:
            return await self._list_memories()
        
        elif 'archive all' in command_lower or 'upload all' in command_lower:
            return await self._archive_all()
        
        elif 'summarize cloud' in command_lower or 'summarize memories' in command_lower:
            return await self._summarize_cloud()
        
        elif 'search' in command_lower:
            return await self._search_memories(command)
        
        elif 'memory summary' in command_lower:
            return await self._memory_summary()
        
        else:
            return self._show_help()
    
    async def _save_memory(self, command: str) -> str:
        """Save a memory"""
        # Extract memory ID and content
        match = re.search(r'(?:save memory|memory)\s+(\S+)\s+(?:with|:)\s+(.+)', command, re.IGNORECASE)
        if not match:
            # Try alternative format: "save memory id content"
            match = re.search(r'save memory\s+(\S+)\s+(.+)', command, re.IGNORECASE)
            if not match:
                return "❌ Usage: 'save memory <id>: <content>' or 'save memory <id> <content>'"
        
        memory_id = match.group(1)
        content = match.group(2)
        
        # Try to parse as JSON
        try:
            data = json.loads(content)
        except:
            data = {'content': content}
        
        if await self.memory.save_local_memory(memory_id, data):
            return f"✅ Memory saved: {memory_id}"
        else:
            return "❌ Failed to save memory"
    
    async def _list_memories(self) -> str:
        """List all memories"""
        memories = await self.memory.list_local_memories()
        if not memories:
            return "📭 No memories found"
        
        return f"📚 Local memories:\n  • " + "\n  • ".join(memories)
    
    async def _archive_all(self) -> str:
        """Archive all local memories to cloud"""
        count = await self.memory.append_all_to_cloud()
        return f"☁️ Archived {count} memories to cloud"
    
    async def _summarize_cloud(self) -> str:
        """Summarize cloud memories"""
        memories = await self.memory.read_cloud_memories(limit=100)
        if not memories:
            return "📭 No cloud memories found"
        
        summary = await self.memory.generate_summary(memories)
        
        # Use AI for detailed summary if available
        try:
            from ai.generator import CommandGenerator
            ai = CommandGenerator()
            ai.set_workspace(self.workspace)
            
            prompt = f"""
Summarize these memories for a human:

{json.dumps(summary, indent=2)}

Provide a concise, insightful summary of what's stored.
"""
            
            response = ai.client.generate(
                system="You are a memory summarization expert.",
                user=prompt,
                temperature=0.3,
                max_tokens=500
            )
            return response
        except:
            # Fallback to basic summary
            return f"""
📊 Memory Summary:
- Total: {summary['total_memories']}
- Fields: {', '.join(summary['keys'])}
- Sample: {json.dumps(summary['sample_memories'][0] if summary['sample_memories'] else {}, indent=2)}
"""
    
    async def _search_memories(self, command: str) -> str:
        """Search memories"""
        match = re.search(r'search\s+(\w+)\s*=\s*(.+)', command, re.IGNORECASE)
        if not match:
            return "❌ Usage: 'search key=value'"
        
        key = match.group(1)
        value = match.group(2).strip()
        
        # Try to parse value as JSON type
        try:
            value = json.loads(value)
        except:
            pass  # Keep as string
        
        # Search local
        local_results = await self.memory.search_local(key, value)
        
        # Search cloud
        cloud_results = await self.memory.search_cloud(key, value)
        
        output = f"🔍 Found {len(local_results)} local, {len(cloud_results)} cloud\n"
        
        if local_results:
            output += "\n📁 LOCAL:\n"
            for r in local_results[:5]:
                output += f"  • {r.get('_id', 'unknown')}: {json.dumps(r, indent=2)[:100]}...\n"
        
        if cloud_results:
            output += "\n☁️ CLOUD:\n"
            for r in cloud_results[:5]:
                output += f"  • {r.get('_id', 'unknown')}: {json.dumps(r, indent=2)[:100]}...\n"
        
        return output
    
    async def _memory_summary(self) -> str:
        """Generate memory summary report"""
        return await self.memory.generate_summary_report()
    
    def _show_help(self) -> str:
        """Show memory commands help"""
        return """
📚 MEMORY COMMANDS:

  • "save memory <id>: <content>"
    → Save a local memory
    
  • "save memory <id> <content>"
    → Save a local memory (alternative format)

  • "list memories"
    → List all local memories

  • "archive all"
    → Archive all local memories to cloud (JSONL)

  • "summarize cloud"
    → AI-summarize cloud memories

  • "search key=value"
    → Search for memories

  • "memory summary"
    → Generate memory summary report
"""
"""Memory manager for JSON-based local memory and JSONL cloud storage"""
import json
import os
from typing import Dict, Any, List, Optional, Generator
from datetime import datetime
from pathlib import Path

# Import JSONLHandler - make sure this file exists
try:
    from utils.jsonl_handler import JSONLHandler
except ImportError:
    # Fallback if jsonl_handler doesn't exist yet
    class JSONLHandler:
        def __init__(self, workspace):
            self.workspace = workspace
        
        async def read_jsonl(self, file_path: str) -> List[Dict[str, Any]]:
            return []
        
        async def write_jsonl(self, file_path: str, objects: List[Dict[str, Any]], mode: str = 'w') -> bool:
            return True
        
        async def append_jsonl(self, file_path: str, obj: Dict[str, Any]) -> bool:
            return True
        
        async def search_jsonl(self, file_path: str, key: str, value: Any) -> List[Dict[str, Any]]:
            return []

class MemoryManager:
    """Manages local memory (JSON) and cloud memory (JSONL)"""
    
    def __init__(self, workspace):
        self.workspace = workspace
        self.jsonl = JSONLHandler(workspace)
        self.local_memory_dir = '/s3/memories/'
        self.cloud_memory_file = '/s3/memory_archive.jsonl'
    
    # ============ LOCAL MEMORY (JSON) ============
    
    async def save_local_memory(self, memory_id: str, data: Dict[str, Any]) -> bool:
        """Save a single memory as a JSON file"""
        file_path = f"{self.local_memory_dir}{memory_id}.json"
        
        try:
            # Add metadata
            data['_id'] = memory_id
            data['_timestamp'] = datetime.now().isoformat()
            data['_saved_at'] = datetime.now().isoformat()
            
            # Ensure directory exists
            await self.workspace.execute(f"mkdir -p {self.local_memory_dir} 2>/dev/null")
            
            # Write JSON
            content = json.dumps(data, indent=2)
            # Escape content for shell
            escaped_content = content.replace("'", "'\\''")
            await self.workspace.execute(f"echo '{escaped_content}' > /{file_path.lstrip('/')}")
            
            return True
            
        except Exception as e:
            print(f"Error saving memory: {e}")
            return False
    
    async def read_local_memory(self, memory_id: str) -> Optional[Dict[str, Any]]:
        """Read a single local memory JSON file"""
        file_path = f"{self.local_memory_dir}{memory_id}.json"
        file_path = file_path.lstrip('/')
        if not file_path.startswith('s3/'):
            file_path = f's3/{file_path}'
        
        try:
            result = await self.workspace.execute(f"cat /{file_path} 2>/dev/null")
            if not result.stdout:
                return None
            
            content = result.stdout.decode('utf-8', errors='ignore')
            return json.loads(content)
            
        except Exception as e:
            print(f"Error reading memory: {e}")
            return None
    
    async def list_local_memories(self) -> List[str]:
        """List all local memory IDs"""
        try:
            result = await self.workspace.execute(f"ls {self.local_memory_dir}*.json 2>/dev/null")
            if not result.stdout:
                return []
            
            files = result.stdout.decode().strip().split('\n')
            memory_ids = []
            for f in files:
                if f:
                    # Extract ID from filename
                    memory_id = f.replace(self.local_memory_dir, '').replace('.json', '')
                    memory_ids.append(memory_id)
            
            return memory_ids
            
        except Exception as e:
            print(f"Error listing memories: {e}")
            return []
    
    async def delete_local_memory(self, memory_id: str) -> bool:
        """Delete a local memory JSON file"""
        file_path = f"{self.local_memory_dir}{memory_id}.json"
        file_path = file_path.lstrip('/')
        if not file_path.startswith('s3/'):
            file_path = f's3/{file_path}'
        
        try:
            await self.workspace.execute(f"rm -f /{file_path}")
            return True
        except:
            return False
    
    # ============ CLOUD MEMORY (JSONL) ============
    
    async def append_to_cloud(self, memory: Dict[str, Any]) -> bool:
        """Append a memory to the cloud JSONL file"""
        # Add metadata if not present
        if '_timestamp' not in memory:
            memory['_timestamp'] = datetime.now().isoformat()
        if '_id' not in memory:
            memory['_id'] = f"mem_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        return await self.jsonl.append_jsonl(self.cloud_memory_file, memory)
    
    async def append_local_memory_to_cloud(self, memory_id: str) -> bool:
        """Read a local memory and append it to cloud JSONL"""
        memory = await self.read_local_memory(memory_id)
        if not memory:
            return False
        
        # Add cloud metadata
        memory['_cloud_timestamp'] = datetime.now().isoformat()
        memory['_source'] = memory_id
        
        return await self.append_to_cloud(memory)
    
    async def append_all_to_cloud(self) -> int:
        """Append all local memories to cloud JSONL"""
        memory_ids = await self.list_local_memories()
        count = 0
        
        for memory_id in memory_ids:
            if await self.append_local_memory_to_cloud(memory_id):
                count += 1
        
        return count
    
    async def read_cloud_memories(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """Read memories from cloud JSONL file"""
        memories = await self.jsonl.read_jsonl(self.cloud_memory_file)
        if limit:
            return memories[-limit:]  # Get latest
        return memories
    
    async def search_cloud(self, key: str, value: Any) -> List[Dict[str, Any]]:
        """Search cloud memories by key-value pair"""
        return await self.jsonl.search_jsonl(self.cloud_memory_file, key, value)
    
    async def search_local(self, key: str, value: Any) -> List[Dict[str, Any]]:
        """Search local memories by key-value pair"""
        memory_ids = await self.list_local_memories()
        results = []
        
        for memory_id in memory_ids:
            memory = await self.read_local_memory(memory_id)
            if memory and memory.get(key) == value:
                results.append(memory)
        
        return results
    
    # ============ SUMMARY ============
    
    async def generate_summary(self, memories: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate a summary of memories for AI"""
        if not memories:
            return {'error': 'No memories to summarize'}
        
        summary = {
            'total_memories': len(memories),
            'date_range': {
                'oldest': memories[0].get('_timestamp', 'unknown'),
                'newest': memories[-1].get('_timestamp', 'unknown')
            },
            'keys': set(),
            'key_counts': {},
            'memory_types': {},
            'sample_memories': memories[:5]
        }
        
        # Analyze keys
        for memory in memories:
            for key in memory.keys():
                if key.startswith('_'):
                    continue
                summary['keys'].add(key)
                summary['key_counts'][key] = summary['key_counts'].get(key, 0) + 1
        
        summary['keys'] = list(summary['keys'])
        
        return summary
    
    async def generate_summary_report(self) -> str:
        """Generate a human-readable summary report"""
        cloud_memories = await self.read_cloud_memories()
        local_memories = await self.list_local_memories()
        
        report = f"""
╔══════════════════════════════════════════════════════════════╗
║                    MEMORY SUMMARY REPORT                    ║
╚══════════════════════════════════════════════════════════════╝

📊 LOCAL MEMORIES (JSON)
  • Total: {len(local_memories)}
  • Location: {self.local_memory_dir}

☁️ CLOUD MEMORIES (JSONL)
  • Total: {len(cloud_memories)}
  • Location: {self.cloud_memory_file}

📈 SUMMARY
  • Total Memories: {len(local_memories) + len(cloud_memories)}
  • Cloud Archived: {len(cloud_memories)}
  • Pending Archive: {len(local_memories)}

💡 COMMANDS:
  • "Summarize cloud memories" - Get AI summary
  • "Archive all memories" - Move local to cloud
  • "Search memory: key=value" - Find memories
"""
        return report
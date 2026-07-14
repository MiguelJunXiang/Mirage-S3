"""JSONL (JSON Lines) handler for memory storage"""
import json
from typing import Dict, Any, List, Optional

class JSONLHandler:
    """Handles reading and writing JSONL files"""
    
    def __init__(self, workspace):
        self.workspace = workspace
    
    async def read_jsonl(self, file_path: str) -> List[Dict[str, Any]]:
        """Read a JSONL file and return list of objects"""
        file_path = file_path.lstrip('/')
        if not file_path.startswith('s3/'):
            file_path = f's3/{file_path}'
        
        try:
            result = await self.workspace.execute(f"cat /{file_path} 2>/dev/null")
            if not result.stdout:
                return []
            
            content = result.stdout.decode('utf-8', errors='ignore')
            objects = []
            
            for line in content.split('\n'):
                line = line.strip()
                if line:
                    try:
                        obj = json.loads(line)
                        objects.append(obj)
                    except json.JSONDecodeError:
                        continue
            
            return objects
            
        except Exception as e:
            print(f"Error reading JSONL: {e}")
            return []
    
    async def write_jsonl(self, file_path: str, objects: List[Dict[str, Any]], mode: str = 'w') -> bool:
        """Write objects to a JSONL file"""
        file_path = file_path.lstrip('/')
        if not file_path.startswith('s3/'):
            file_path = f's3/{file_path}'
        
        try:
            lines = [json.dumps(obj) for obj in objects]
            content = '\n'.join(lines)
            escaped_content = content.replace("'", "'\\''")
            
            if mode == 'w':
                await self.workspace.execute(f"echo '{escaped_content}' > /{file_path}")
            else:
                await self.workspace.execute(f"echo '{escaped_content}' >> /{file_path}")
            
            return True
            
        except Exception as e:
            print(f"Error writing JSONL: {e}")
            return False
    
    async def append_jsonl(self, file_path: str, obj: Dict[str, Any]) -> bool:
        """Append a single object to a JSONL file"""
        return await self.write_jsonl(file_path, [obj], mode='a')
    
    async def search_jsonl(self, file_path: str, key: str, value: Any) -> List[Dict[str, Any]]:
        """Search for objects in JSONL by key-value pair"""
        objects = await self.read_jsonl(file_path)
        return [obj for obj in objects if obj.get(key) == value]
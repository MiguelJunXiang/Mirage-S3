"""AI-powered file operations for S3 storage with JSONL support"""
import json
import re
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
from utils.jsonl_handler import JSONLHandler

class FileOperations:
    """Handles AI-powered file operations on S3 storage"""
    
    def __init__(self, workspace, ai_client):
        self.workspace = workspace
        self.ai = ai_client
        self.jsonl = JSONLHandler(workspace)
        self.max_read_size = 100 * 1024 * 1024
    
    # ... existing methods ...
    
    # ============ JSONL OPERATIONS ============
    
    async def read_jsonl_file(self, file_path: str) -> List[Dict[str, Any]]:
        """Read a JSONL file"""
        return await self.jsonl.read_jsonl(file_path)
    
    async def write_jsonl_file(self, file_path: str, objects: List[Dict[str, Any]]) -> bool:
        """Write objects to a JSONL file"""
        return await self.jsonl.write_jsonl(file_path, objects)
    
    async def append_to_jsonl(self, file_path: str, obj: Dict[str, Any]) -> bool:
        """Append to a JSONL file"""
        return await self.jsonl.append_jsonl(file_path, obj)
    
    async def summarize_jsonl(self, file_path: str) -> str:
        """AI-powered summarization of JSONL file"""
        objects = await self.jsonl.read_jsonl(file_path)
        
        if not objects:
            return "📭 No data found in JSONL file"
        
        # Create summary
        summary = {
            'total_entries': len(objects),
            'keys': set(),
            'types': {},
            'sample': objects[:3]
        }
        
        for obj in objects:
            for key, value in obj.items():
                summary['keys'].add(key)
                obj_type = type(value).__name__
                summary['types'][key] = summary['types'].get(key, set())
                summary['types'][key].add(obj_type)
        
        summary['keys'] = list(summary['keys'])
        summary['types'] = {k: list(v) for k, v in summary['types'].items()}
        
        # Use AI for better summary
        prompt = f"""
Summarize this JSONL data:

Total entries: {summary['total_entries']}
Fields: {', '.join(summary['keys'])}
Field types: {json.dumps(summary['types'], indent=2)}

Sample data:
{json.dumps(summary['sample'], indent=2)}

Provide:
1. What this data represents
2. Key insights
3. Data quality observations
4. Any patterns or trends
"""
        
        try:
            response = self.ai.generate(
                system="You are a data analyst. Provide clear, structured summaries.",
                user=prompt,
                temperature=0.3,
                max_tokens=500
            )
            
            return response
            
        except Exception as e:
            # Fallback to basic summary
            return f"""
📊 JSONL SUMMARY

Total: {summary['total_entries']}
Fields: {', '.join(summary['keys'])}
Sample: {json.dumps(summary['sample'], indent=2)}
"""
"""Storage analytics and insights module"""
from typing import Dict, List, Any, Tuple
from collections import defaultdict
from datetime import datetime, timedelta
import os
import json
import re

class StorageInsights:
    """Provides intelligent storage analysis for S3 buckets"""
    
    def __init__(self, workspace):
        self.workspace = workspace
        self._cache = {}
    
    async def get_bucket_summary(self) -> Dict[str, Any]:
        """Generate comprehensive bucket statistics"""
        summary = {
            'total_files': 0,
            'total_size_bytes': 0,
            'file_types': defaultdict(int),
            'size_distribution': {
                'small': 0,      # < 1MB
                'medium': 0,     # 1-100MB
                'large': 0,      # 100MB-1GB
                'huge': 0        # > 1GB
            },
            'oldest_file': None,
            'newest_file': None,
            'file_age_distribution': defaultdict(int),
            'storage_cost_estimate': 0.0
        }
        
        try:
            # List all files using ls -la
            result = await self.workspace.execute("ls -la /s3/ 2>/dev/null || echo 'total 0'")
            
            if result.stdout:
                lines = result.stdout.decode('utf-8', errors='ignore').split('\n')
                
                for line in lines:
                    if not line.strip() or line.startswith('total'):
                        continue
                    
                    # Parse ls -la output
                    parts = line.split()
                    if len(parts) < 9:
                        continue
                    
                    # Check if it's a directory
                    permissions = parts[0]
                    if permissions.startswith('d'):
                        continue
                    
                    try:
                        size = int(parts[4])
                    except ValueError:
                        continue
                    
                    filename = ' '.join(parts[8:])
                    
                    if filename in ['.', '..', '']:
                        continue
                    
                    summary['total_files'] += 1
                    summary['total_size_bytes'] += size
                    
                    # File type analysis
                    file_ext = os.path.splitext(filename)[1].lower()
                    summary['file_types'][file_ext] += 1
                    
                    # Size distribution
                    if size < 1024 * 1024:  # < 1MB
                        summary['size_distribution']['small'] += 1
                    elif size < 100 * 1024 * 1024:  # 1-100MB
                        summary['size_distribution']['medium'] += 1
                    elif size < 1024 * 1024 * 1024:  # 100MB-1GB
                        summary['size_distribution']['large'] += 1
                    else:
                        summary['size_distribution']['huge'] += 1
                    
        except Exception as e:
            # If there's an error, return empty summary with error info
            summary['error'] = str(e)
        
        # Convert defaultdicts to regular dicts
        summary['file_types'] = dict(summary['file_types'])
        summary['file_age_distribution'] = dict(summary['file_age_distribution'])
        
        # Estimate cost ($0.023 per GB per month - adjust as needed)
        summary['storage_cost_estimate'] = round(
            (summary['total_size_bytes'] / (1024**3)) * 0.023, 2
        )
        
        return summary
    
    async def find_duplicates(self) -> List[Dict[str, Any]]:
        """Find potential duplicate files by size"""
        size_map = defaultdict(list)
        duplicates = []
        
        try:
            # Get all files with sizes
            result = await self.workspace.execute("ls -la /s3/ 2>/dev/null || echo 'total 0'")
            
            if not result.stdout:
                return []
            
            lines = result.stdout.decode('utf-8', errors='ignore').split('\n')
            
            for line in lines:
                if not line.strip() or line.startswith('total'):
                    continue
                
                parts = line.split()
                if len(parts) < 9:
                    continue
                
                permissions = parts[0]
                if permissions.startswith('d'):
                    continue
                
                try:
                    size = int(parts[4])
                except ValueError:
                    continue
                
                filename = ' '.join(parts[8:])
                
                if filename in ['.', '..', '']:
                    continue
                
                size_map[size].append(filename)
            
            # Find groups with multiple files of same size
            for size, files in size_map.items():
                if len(files) > 1:
                    duplicates.append({
                        'size': size,
                        'size_human': self._format_size(size),
                        'files': files,
                        'possible_duplicates': len(files)
                    })
                    
        except Exception as e:
            # Return empty on error
            pass
        
        # Sort by size (largest first)
        duplicates.sort(key=lambda x: x['size'], reverse=True)
        return duplicates
    
    async def get_unused_files(self, days_threshold: int = 90) -> List[Dict[str, Any]]:
        """Find files not modified in X days"""
        unused_files = []
        
        try:
            # Use find command to get files older than threshold
            # Using -printf for portable output
            result = await self.workspace.execute(
                f"find /s3/ -type f -mtime +{days_threshold} -printf '%p|%s|%t\\n' 2>/dev/null || echo ''"
            )
            
            if result.stdout:
                content = result.stdout.decode('utf-8', errors='ignore')
                
                for line in content.split('\n'):
                    if line.strip():
                        parts = line.split('|')
                        if len(parts) >= 2:
                            name = parts[0].replace('/s3/', '', 1)
                            # If name starts with '/', remove it
                            if name.startswith('/'):
                                name = name[1:]
                            
                            try:
                                size = int(parts[1])
                            except ValueError:
                                size = 0
                            
                            unused_files.append({
                                'name': name,
                                'size': size,
                                'last_modified': parts[2] if len(parts) > 2 else 'Unknown'
                            })
        except Exception as e:
            # If find command fails, try alternative approach with ls
            try:
                result = await self.workspace.execute("ls -la /s3/ 2>/dev/null || echo 'total 0'")
                if result.stdout:
                    # Parse ls output and filter by date (simplified)
                    # This is a fallback - actual implementation would need better date parsing
                    pass
            except:
                pass
        
        return unused_files
    
    async def analyze_file(self, file_path: str) -> Dict[str, Any]:
        """Analyze a specific file"""
        # Clean file path
        file_path = file_path.lstrip('/')
        if not file_path.startswith('s3/'):
            file_path = f's3/{file_path}'
        
        try:
            # Get file info first
            info_result = await self.workspace.execute(f"ls -la /{file_path} 2>/dev/null")
            if not info_result.stdout:
                return {'error': f'Could not find file: {file_path}'}
            
            # Read file content (limited to prevent memory issues)
            result = await self.workspace.execute(f"cat /{file_path} 2>/dev/null | head -c 10000")
            if not result.stdout:
                return {'error': 'Could not read file content'}
            
            content = result.stdout.decode('utf-8', errors='ignore')
            
            ext = os.path.splitext(file_path)[1].lower()
            
            analysis = {
                'file_path': file_path,
                'size_bytes': len(content),
                'size_human': self._format_size(len(content)),
                'extension': ext or 'no_extension',
                'line_count': len(content.split('\n'))
            }
            
            # Type-specific analysis (only for small files)
            if len(content) < 100000:  # Only analyze files under 100KB
                if ext == '.csv':
                    analysis.update(self._analyze_csv(content))
                elif ext == '.json':
                    analysis.update(self._analyze_json(content))
                elif ext in ['.txt', '.log', '.md']:
                    analysis.update(self._analyze_text(content))
                else:
                    analysis['file_type'] = 'binary'
            else:
                analysis['file_type'] = 'large_file'
                analysis['message'] = 'File too large for detailed analysis'
            
            return analysis
            
        except Exception as e:
            return {'error': f'Failed to analyze file: {str(e)}'}
    
    def _analyze_csv(self, content: str) -> Dict[str, Any]:
        """Analyze CSV content"""
        try:
            lines = [l for l in content.split('\n') if l.strip()]
            if not lines:
                return {'error': 'Empty file'}
            
            # Try to detect delimiter
            first_line = lines[0]
            if ',' in first_line:
                delimiter = ','
            elif ';' in first_line:
                delimiter = ';'
            elif '\t' in first_line:
                delimiter = '\t'
            else:
                delimiter = ','
            
            sample = [line.split(delimiter) for line in lines[:5]]
            
            return {
                'file_type': 'csv',
                'row_count': len(lines),
                'columns': len(sample[0]) if sample else 0,
                'delimiter': delimiter,
                'sample_data': sample[:3]
            }
        except Exception as e:
            return {'error': f'CSV analysis failed: {str(e)}'}
    
    def _analyze_json(self, content: str) -> Dict[str, Any]:
        """Analyze JSON content"""
        try:
            data = json.loads(content)
            json_type = 'array' if isinstance(data, list) else 'object'
            
            keys = []
            if isinstance(data, dict):
                keys = list(data.keys())
            elif isinstance(data, list) and data and isinstance(data[0], dict):
                keys = list(data[0].keys())
            
            return {
                'file_type': 'json',
                'json_type': json_type,
                'keys': keys[:10],  # Limit to first 10 keys
                'items_count': len(data) if isinstance(data, (list, dict)) else 1
            }
        except Exception as e:
            return {'error': f'JSON analysis failed: {str(e)}'}
    
    def _analyze_text(self, content: str) -> Dict[str, Any]:
        """Analyze text file"""
        words = content.split()
        
        return {
            'file_type': 'text',
            'word_count': len(words),
            'char_count': len(content),
            'unique_words': len(set(words)),
            'preview': content[:500] + ('...' if len(content) > 500 else '')
        }
    
    def _format_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format"""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024**2:
            return f"{size_bytes/1024:.1f} KB"
        elif size_bytes < 1024**3:
            return f"{size_bytes/1024**2:.1f} MB"
        elif size_bytes < 1024**4:
            return f"{size_bytes/1024**3:.2f} GB"
        else:
            return f"{size_bytes/1024**4:.2f} TB"
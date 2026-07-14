"""Analytics commands for natural language interaction"""
from typing import Tuple
from analytics.insights import StorageInsights
from ui.printer import Printer
from ui.input_handler import InputHandler

class AnalyticsCommands:
    """Handle natural language analytics commands"""
    
    def __init__(self, workspace):
        self.workspace = workspace
        self.insights = StorageInsights(workspace)
        self.printer = Printer()
        self.input = InputHandler()
    
    async def execute(self, command: str) -> str:
        """Execute an analytics command"""
        command_lower = command.lower()
        
        if any(word in command_lower for word in ['summary', 'overview', 'status', 'stats']):
            return await self._show_summary()
        elif any(word in command_lower for word in ['duplicate', 'duplicated', 'copy']):
            return await self._find_duplicates()
        elif any(word in command_lower for word in ['cleanup', 'unused', 'old']):
            return await self._suggest_cleanup(command)
        elif 'analyze' in command_lower and 'file' in command_lower:
            return await self._analyze_file(command)
        else:
            return self._show_help()
    
    async def _show_summary(self) -> str:
        """Generate and display bucket summary"""
        self.printer.info("📊 Analyzing storage...")
        
        summary = await self.insights.get_bucket_summary()
        
        output = f"""
╔══════════════════════════════════════════════════════════════╗
║                   📊 STORAGE INSIGHTS                       ║
╚══════════════════════════════════════════════════════════════╝

📈 OVERVIEW
  • Total Files: {summary['total_files']:,}
  • Total Size: {self._format_size(summary['total_size_bytes'])}
  • Estimated Monthly Cost: ${summary['storage_cost_estimate']:.2f}

📁 FILE TYPES
{self._format_file_types(summary['file_types'])}

📏 SIZE DISTRIBUTION
  • Small (<1MB): {summary['size_distribution']['small']:,}
  • Medium (1-100MB): {summary['size_distribution']['medium']:,}
  • Large (100MB-1GB): {summary['size_distribution']['large']:,}
  • Huge (>1GB): {summary['size_distribution']['huge']:,}

💾 POTENTIAL SAVINGS
  • Duplicate files: {len(await self.insights.find_duplicates())} groups found
  • Run 'Find duplicates' command for details
"""
        return output
    
    async def _find_duplicates(self) -> str:
        """Find and display duplicate files"""
        self.printer.info("🔍 Scanning for duplicate files...")
        
        duplicates = await self.insights.find_duplicates()
        
        if not duplicates:
            return "🎉 No duplicate files found!"
        
        output = f"""
╔══════════════════════════════════════════════════════════════╗
║                  📦 DUPLICATE FILES FOUND                  ║
╚══════════════════════════════════════════════════════════════╝

Found {len(duplicates)} potential duplicate groups:

"""
        total_savings = 0
        for i, dup_group in enumerate(duplicates[:10], 1):
            output += f"Group #{i}: {dup_group['size_human']} "
            output += f"({dup_group['possible_duplicates']} possible copies)\n"
            for file in dup_group['files'][:3]:
                output += f"  • {file}\n"
            if len(dup_group['files']) > 3:
                output += f"  ... and {len(dup_group['files']) - 3} more\n"
            output += "\n"
            total_savings += dup_group['size'] * (dup_group['possible_duplicates'] - 1)
        
        output += f"💾 Potential savings: {self._format_size(total_savings)}\n"
        output += f"📌 Use 'cleanup' command for removal suggestions"
        
        return output
    
    async def _suggest_cleanup(self, command: str) -> str:
        """Suggest files for cleanup"""
        # Extract days threshold if specified
        days = 90
        if 'day' in command:
            import re
            match = re.search(r'(\d+)\s*days?', command)
            if match:
                days = int(match.group(1))
        
        self.printer.info(f"🗑️ Finding files unused for {days}+ days...")
        
        unused_files = await self.insights.get_unused_files(days)
        
        if not unused_files:
            return f"🎉 No files have been unused for {days} days or more!"
        
        total_size = sum(file['size'] for file in unused_files)
        
        output = f"""
╔══════════════════════════════════════════════════════════════╗
║               🗑️ CLEANUP RECOMMENDATIONS                    ║
╚══════════════════════════════════════════════════════════════╝

📊 SUMMARY
  • Files unused for {days}+ days: {len(unused_files):,}
  • Total size: {self._format_size(total_size)}
  • Monthly cost impact: ${(total_size / (1024**3)) * 0.023:.2f}

🔍 LARGEST UNUSED FILES (Top 10):
"""
        sorted_files = sorted(unused_files, key=lambda x: x['size'], reverse=True)
        for file in sorted_files[:10]:
            output += f"  • {file['name']} ({self._format_size(file['size'])}) - {file.get('last_modified', 'Unknown date')}\n"
        
        if len(unused_files) > 10:
            output += f"\n  ... and {len(unused_files) - 10} more files"
        
        output += f"""

💡 RECOMMENDATIONS:
  1. Review and delete files you no longer need
  2. Archive important but unused files to cheaper storage
  3. Consider lifecycle policies for automatic cleanup
  4. Use command: find /s3/ -type f -mtime +{days} -delete (carefully!)
"""
        return output
    
    async def _analyze_file(self, command: str) -> str:
        """Analyze a specific file"""
        # Extract filename from command
        import re
        match = re.search(r'(?:file|analyze)\s+[\'"]?([^\s\'"]+)', command)
        if not match:
            return "❌ Please specify a file to analyze.\nExample: 'Analyze file: data.csv'"
        
        filename = match.group(1)
        
        self.printer.info(f"🔍 Analyzing {filename}...")
        
        analysis = await self.insights.analyze_file(filename)
        
        if 'error' in analysis:
            return f"❌ {analysis['error']}"
        
        output = f"""
╔══════════════════════════════════════════════════════════════╗
║                 🔍 FILE ANALYSIS: {filename}               ║
╚══════════════════════════════════════════════════════════════╝

📄 BASIC INFO
  • Size: {analysis.get('size_human', 'Unknown')}
  • Type: {analysis.get('file_type', 'Unknown')}
  • Lines: {analysis.get('line_count', 'N/A')}
"""
        
        # Add type-specific analysis
        if analysis.get('file_type') == 'csv':
            output += f"""
📊 CSV ANALYSIS
  • Rows: {analysis.get('row_count', 0):,}
  • Columns: {analysis.get('columns', 0)}
  • Sample data:
"""
            for row in analysis.get('sample_data', [])[:3]:
                output += f"    {row}\n"
        
        elif analysis.get('file_type') == 'json':
            output += f"""
📊 JSON ANALYSIS
  • Type: {analysis.get('json_type', 'Unknown')}
  • Keys: {', '.join(analysis.get('keys', [])[:5])}
"""
        
        elif analysis.get('file_type') == 'text':
            output += f"""
📊 TEXT ANALYSIS
  • Words: {analysis.get('word_count', 0):,}
  • Characters: {analysis.get('char_count', 0):,}
  • Unique words: {analysis.get('unique_words', 0):,}
  • Preview:
  {analysis.get('preview', '')}
"""
        
        return output
    
    def _show_help(self) -> str:
        """Show available analytics commands"""
        return """
╔══════════════════════════════════════════════════════════════╗
║           📊 ANALYTICS COMMANDS HELP                       ║
╚══════════════════════════════════════════════════════════════╝

Try these natural language commands:

📈 SUMMARY & STATISTICS
  • "Show me a summary of my bucket"
  • "What's the storage status?"
  • "Show storage overview"

🔍 DUPLICATE FINDING
  • "Find duplicate files"
  • "Are there any duplicate files?"

🗑️ CLEANUP SUGGESTIONS
  • "What files should I delete?"
  • "Show unused files"
  • "Find files older than 90 days"

📄 FILE ANALYSIS
  • "Analyze file: data.csv"
  • "Show details of file.json"

💡 Examples:
  • "Show summary" - Quick overview
  • "Find duplicates in my bucket" - Find duplicates
  • "Cleanup files older than 60 days" - Cleanup suggestions
  • "Analyze file: report.txt" - Analyze a specific file
"""
    
    def _format_file_types(self, file_types: dict) -> str:
        """Format file type statistics"""
        if not file_types:
            return "  No files found"
        
        sorted_types = sorted(file_types.items(), key=lambda x: x[1], reverse=True)[:10]
        return '\n'.join([f"  • {ext or 'no extension'}: {count:,} files" 
                         for ext, count in sorted_types])
    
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
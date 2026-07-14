"""Command inspector - shows which keywords trigger which actions"""
from typing import Dict, List, Tuple, Optional
import re

class CommandInspector:
    """Inspect commands to see what triggers them"""
    
    def __init__(self):
        self.ai_keywords = {
            'file_operations': [
                'find', 'list', 'delete', 'move', 'copy', 'create', 'show',
                'download', 'upload', 'search', 'make', 'remove', 'rename',
                'mkdir', 'rmdir', 'cat', 'head', 'tail', 'grep', 'sort',
                'uniq', 'summarize', 'analyze', 'read', 'write', 'edit',
                'modify', 'update', 'view', 'add', 'change', 'set'
            ],
            'json_operations': [
                '.json', 'add.*json', 'remove.*json', 'update.*json',
                'json.*add', 'json.*remove', 'json.*update'
            ],
            'memory_operations': [
                'save memory', 'list memories', 'archive all',
                'summarize cloud', 'search.*=', 'memory summary'
            ]
        }
        
        self.analytics_keywords = {
            'summary': ['summary', 'overview', 'status', 'stats', 'insight'],
            'duplicates': ['duplicate', 'duplicates', 'copies'],
            'cleanup': ['cleanup', 'unused', 'old'],
            'analysis': ['analyze', 'file analysis']
        }
        
        self.shell_commands = [
            'ls', 'cat', 'head', 'tail', 'wc', 'grep', 'find', 'sort',
            'uniq', 'touch', 'mkdir', 'rmdir', 'rm', 'mv', 'cp', 'ln',
            'echo', 'printf', 'date', 'file', 'stat', 'du', 'df',
            'basename', 'dirname', 'realpath', 'tr', 'cut', 'paste',
            'sed', 'awk', 'tee', 'xargs', 'chmod', 'chown'
        ]
        
        self.special_prefixes = {
            'ai': 'Force AI processing',
            'ai:': 'Force AI processing',
            '!': 'Force shell command (bypass AI)',
            '!ai': 'Force AI processing',
            'analytics': 'Force analytics processing',
            'stats': 'Force analytics processing'
        }
    
    def inspect(self, command: str) -> Dict[str, any]:
        """Inspect a command and return what triggers it"""
        command = command.strip()
        if not command:
            return {'empty': True, 'message': 'Empty command'}
        
        result = {
            'command': command,
            'trigger_type': 'unknown',
            'triggered_by': [],
            'matched_keywords': [],
            'suggested_action': None,
            'explanation': ''
        }
        
        # Check for special prefixes first
        for prefix, description in self.special_prefixes.items():
            if command.lower().startswith(prefix):
                result['trigger_type'] = 'special_prefix'
                result['matched_keywords'] = [prefix]
                result['suggested_action'] = prefix
                result['explanation'] = description
                
                # Extract the actual command
                actual = command[len(prefix):].strip()
                if actual:
                    result['actual_command'] = actual
                
                return result
        
        # Check for analytics keywords
        for category, keywords in self.analytics_keywords.items():
            for keyword in keywords:
                if keyword in command.lower():
                    result['trigger_type'] = 'analytics'
                    result['triggered_by'].append(category)
                    result['matched_keywords'].append(keyword)
                    result['suggested_action'] = f'analytics_{category}'
                    result['explanation'] = f'Matched analytics keyword: "{keyword}"'
        
        # Check for AI keywords
        for category, keywords in self.ai_keywords.items():
            for keyword in keywords:
                # Handle special cases like regex patterns
                if '.' in keyword or '*' in keyword:
                    # Regex pattern
                    if re.search(keyword, command.lower()):
                        result['trigger_type'] = 'ai'
                        result['triggered_by'].append(category)
                        result['matched_keywords'].append(keyword)
                        result['suggested_action'] = f'ai_{category}'
                        result['explanation'] = f'Matched AI pattern: "{keyword}"'
                else:
                    if keyword in command.lower():
                        result['trigger_type'] = 'ai'
                        result['triggered_by'].append(category)
                        result['matched_keywords'].append(keyword)
                        result['suggested_action'] = f'ai_{category}'
                        result['explanation'] = f'Matched AI keyword: "{keyword}"'
        
        # Check for shell commands (if no other trigger found)
        if result['trigger_type'] == 'unknown':
            # Check if it starts with a shell command
            first_word = command.split()[0] if command.split() else ''
            if first_word in self.shell_commands:
                result['trigger_type'] = 'shell'
                result['matched_keywords'] = [first_word]
                result['suggested_action'] = 'direct_shell'
                result['explanation'] = f'Direct shell command: "{first_word}"'
            
            # Check for S3 path
            elif '/s3/' in command:
                result['trigger_type'] = 'shell'
                result['suggested_action'] = 'direct_shell'
                result['explanation'] = 'Operation on S3 path'
        
        return result
    
    def explain(self, command: str) -> str:
        """Get a human-readable explanation of the command inspection"""
        result = self.inspect(command)
        
        if result.get('empty'):
            return "Empty command"
        
        output = f"""
╔══════════════════════════════════════════════════════════════╗
║                    COMMAND INSPECTOR                        ║
╚══════════════════════════════════════════════════════════════╝

📝 Command: {result['command']}

🔍 Detection:
  • Type: {result['trigger_type'].upper()}
  • Action: {result['suggested_action']}
  • Explanation: {result['explanation']}

📋 Matched Keywords:
"""
        if result['matched_keywords']:
            for kw in result['matched_keywords']:
                output += f"  • {kw}\n"
        else:
            output += "  • No specific keywords matched\n"
        
        if result['triggered_by']:
            output += f"\n🏷️ Categories: {', '.join(result['triggered_by'])}\n"
        
        if 'actual_command' in result:
            output += f"\n📌 Actual command: {result['actual_command']}\n"
        
        output += f"""
💡 Will be handled by: {result['suggested_action']}

ℹ️ To change behavior:
  • Force AI: prefix with "ai:" 
  • Force shell: prefix with "!"
  • Force analytics: prefix with "analytics"
"""
        return output
    
    def show_all_triggers(self) -> str:
        """Show all trigger keywords"""
        output = """
╔══════════════════════════════════════════════════════════════╗
║                 ALL TRIGGER KEYWORDS                        ║
╚══════════════════════════════════════════════════════════════╝

🤖 AI COMMAND TRIGGERS
─────────────────────────────────────────────────────────────
"""
        
        for category, keywords in self.ai_keywords.items():
            output += f"\n📁 {category.upper().replace('_', ' ')}:\n"
            # Display keywords in groups of 5
            for i in range(0, len(keywords), 5):
                group = keywords[i:i+5]
                output += f"  • " + "  ".join(group) + "\n"
        
        output += """
📊 ANALYTICS TRIGGERS
─────────────────────────────────────────────────────────────
"""
        for category, keywords in self.analytics_keywords.items():
            output += f"\n📁 {category.upper()}:\n"
            output += f"  • " + "  ".join(keywords) + "\n"
        
        output += """
⚡ SPECIAL PREFIXES
─────────────────────────────────────────────────────────────
"""
        for prefix, description in self.special_prefixes.items():
            output += f"  • '{prefix}' → {description}\n"
        
        output += """
💻 SHELL COMMANDS (Direct execution)
─────────────────────────────────────────────────────────────
"""
        # Show shell commands in groups of 10
        for i in range(0, len(self.shell_commands), 10):
            group = self.shell_commands[i:i+10]
            output += f"  • " + "  ".join(group) + "\n"
        
        output += """

💡 TIP: Use "inspect: <command>" to see how a specific command will be handled!
"""
        return output
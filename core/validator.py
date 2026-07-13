"""Command validation"""
from typing import Tuple
from utils.constants import ALLOWED_COMMANDS, FORBIDDEN_PATTERNS
import re

class CommandValidator:
    @staticmethod
    def validate(cmd: str) -> Tuple[bool, str]:
        """Validate command for S3 safety"""
        if not cmd or not cmd.strip():
            return False, "Empty command"
        
        # Check forbidden patterns
        for pattern in FORBIDDEN_PATTERNS:
            if re.search(pattern, cmd):
                return False, f"❌ Forbidden pattern: {pattern}"
        
        # Validate allowed commands
        lines = cmd.split('\n')
        for line in lines:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            # Extract command
            first_word = line.split()[0] if line.split() else ""
            if '=' in first_word:
                continue
            
            if first_word and first_word not in ALLOWED_COMMANDS:
                if first_word not in ['for', 'if', 'then', 'else', 'fi', 'do', 'done', 'while']:
                    return False, f"❌ '{first_word}' not allowed"
        
        # Check S3 paths
        if '/s3/' not in cmd and 'ls' not in cmd and 'echo' not in cmd:
            safe_cmds = ['date', 'seq', 'printf', 'basename', 'dirname']
            first_cmd = cmd.split()[0] if cmd.split() else ""
            if first_cmd not in safe_cmds:
                return False, "❌ Must use /s3/ paths"
        
        return True, "✅ Validated"
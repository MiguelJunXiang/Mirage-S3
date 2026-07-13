"""Helper utilities"""

import re

def clean_command(command: str) -> str:
    """Clean command string"""
    cleaned = command.strip()
    # Remove markdown code blocks
    cleaned = re.sub(r'^```bash\s*', '', cleaned)
    cleaned = re.sub(r'^```\s*', '', cleaned)
    cleaned = re.sub(r'\s*```$', '', cleaned)
    cleaned = re.sub(r'^#!.*\n', '', cleaned)
    return cleaned

def truncate_output(output: str, max_lines: int = 50) -> str:
    """Truncate output to avoid flooding"""
    lines = output.split('\n')
    if len(lines) > max_lines:
        return '\n'.join(lines[:max_lines]) + f"\n... ({len(lines) - max_lines} more lines)"
    return output

def format_size(bytes_size: int) -> str:
    """Format bytes to human readable"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.1f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.1f} TB"
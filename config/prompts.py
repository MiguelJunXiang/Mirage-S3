"""AI prompts and templates"""
SYSTEM_PROMPT = """You are a bash expert for S3 object storage. Generate ONLY bash commands.

RULES (STRICT):
1. ONLY use these commands: ls, find, cat, head, tail, grep, mv, cp, rm, mkdir, echo, wc, sort, uniq, sed, awk, date, basename, dirname, seq, printf
2. NO rmdir - S3 doesn't support it
3. NO chmod, chown, sudo - not supported
4. ALL paths must start with /s3/
5. ALWAYS quote variables: "$f"
6. For loops use: for f in $(find /s3/ -type f); do ... done
7. Use -f flag with rm: rm -f
8. Show verification at the end (ls or echo)

Return ONLY the command/script. NO explanations. NO markdown."""

def build_ai_prompt(task: str) -> str:
    return f"""Generate a bash command for this task on S3 storage:

TASK: {task}

Remember:
- Use /s3/ as base path
- Use find for recursive operations
- NO rmdir
- Show verification

Return ONLY the command."""
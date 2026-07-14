# 🚀 Mirage-S3: AI-Powered S3 File Manager

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Mirage](https://img.shields.io/badge/Mirage-S3-orange.svg)](https://github.com/mirage)

**Mirage-S3** is an intelligent S3 file manager that combines **AI-powered command generation**, **storage analytics**, and **memory management** into a unified interface. Built on the Mirage filesystem, it provides natural language interaction with your cloud storage while ensuring safety and ease of use.

---

## 📋 Table of Contents

- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Architecture Overview](#-architecture-overview)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Usage Guide](#-usage-guide)
- [Command Reference](#-command-reference)
- [Integration Guide](#-integration-guide)
- [File Structure](#-file-structure)
- [API Reference](#-api-reference)
- [Troubleshooting](#-troubleshooting)
- [Contributing](#-contributing)
- [License](#-license)

---

## ✨ Features

### 🤖 AI-Powered Command Generation
- **Natural Language Processing**: Describe what you want in plain English
- **Safety First**: Built-in command validation prevents dangerous operations
- **Context-Aware**: AI understands file types, paths, and operations
- **JSON/JSONL Support**: Intelligent handling of structured data
- **Memory-Aware**: Command generation with memory context

### 📊 Storage Analytics
- **Bucket Summary**: Total files, size distribution, estimated costs
- **File Type Analysis**: Breakdown by extension
- **Duplicate Detection**: Find and manage duplicate files
- **Cleanup Recommendations**: Identify unused or old files
- **Storage Insights**: Monthly cost estimates and optimization suggestions

### 🧠 Memory Management System
- **Local Memories**: Store memories as JSON files in S3
- **Cloud Archiving**: Batch archive to JSONL format
- **AI-Powered Summarization**: Intelligent memory analysis
- **Search Capabilities**: Find memories by key-value pairs
- **Memory Commands**: Save, list, archive, search, and summarize

### 🔍 Command Inspector & Debugging
- **Command Inspection**: See what triggers a command
- **Trigger Keywords**: View all command triggers
- **Debug Mode**: Toggle command inspection before execution
- **Transparent Routing**: See if commands go to AI, analytics, or shell

### ⚡ Performance & Reliability
- **Lazy Loading**: Fast startup with on-demand connections
- **Error Recovery**: Graceful handling of failures
- **Safe Execution**: Command validation with whitelist approach
- **Rate Limiting**: Prevent API abuse (configurable)

---

## 🛠️ Tech Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Core** | Python 3.8+ | Application logic |
| **Filesystem** | Mirage | S3 mounting |
| **AI** | DeepSeek API | Natural language processing |
| **Storage** | Qiniu S3 | Cloud storage backend |
| **Data Format** | JSON/JSONL | Memory storage |
| **Validation** | Custom validator | Command safety |

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     User Interface (CLI)                    │
│  ┌─────────────┬─────────────┬─────────────┬─────────────┐ │
│  │   Menu      │  Command    │  Input      │  Printer    │ │
│  │  Handler    │  Inspector  │  Handler    │             │ │
│  └─────────────┴─────────────┴─────────────┴─────────────┘ │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      Command Router                         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  AI Commands │ Analytics │ Memory │ Shell Commands  │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                       Core Services                         │
│  ┌─────────────┬─────────────┬─────────────┬─────────────┐ │
│  │  Workspace  │  Executor   │  Validator  │  Generator  │ │
│  └─────────────┴─────────────┴─────────────┴─────────────┘ │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    Storage Layer                            │
│  ┌────────────────────────────────────────────────────┐    │
│  │  Mirage S3 Mount │ JSONL Handler │ Memory Manager │    │
│  └────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

### Key Components

| Component | File | Responsibility |
|-----------|------|----------------|
| **Menu System** | `ui/menu.py` | Main interface, command routing, user interaction |
| **Command Inspector** | `commands/command_inspector.py` | Analyzes and explains command routing |
| **AI Generator** | `ai/generator.py` | Generates commands using DeepSeek API |
| **Analytics** | `commands/analytics_commands.py` | Storage analysis and insights |
| **Memory Manager** | `memory/memory_manager.py` | JSON/JSONL memory operations |
| **Workspace** | `core/workspace.py` | Manages Mirage S3 connection |
| **Validator** | `core/validator.py` | Ensures command safety |
| **Command Executor** | `core/executor.py` | Executes validated commands |

---

## 📦 Installation

### Prerequisites

```bash
# Required
Python 3.8+
Qiniu account with S3 access
DeepSeek API key

# Optional (for development)
Git
Virtual environment
```

### Quick Install

```bash
# Clone the repository
git clone https://github.com/MiguelJunXiang/Mirage-S3.git
cd Mirage-S3

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create configuration file
cp .env.example .env
# Edit .env with your credentials
```

### Requirements File

```txt
python-dotenv==1.0.0
mirage==0.1.0
openai==1.0.0
```

---

## ⚙️ Configuration

### Environment Variables (`.env`)

```env
# Qiniu S3 Configuration - Required
QINIU_ACCESS_KEY=your_access_key_here
QINIU_SECRET_KEY=your_secret_key_here
QINIU_BUCKET_NAME=your_bucket_name_here
QINIU_REGION=us-east-1
QINIU_ENDPOINT_URL=https://s3.your-region.qiniucs.com

# DeepSeek AI Configuration - Required
DEEPSEEK_API_KEY=your_deepseek_api_key_here

# Optional Settings
AI_TEMPERATURE=0.1
AI_MAX_TOKENS=500
MAX_READ_SIZE=104857600
```

### Configuration Files

| File | Purpose |
|------|---------|
| `config/settings.py` | Main configuration loader |
| `config/prompts.py` | AI prompt templates |
| `utils/constants.py` | Allowed commands and forbidden patterns |

---

## 🎮 Usage Guide

### Starting the Application

```bash
python main.py
```

### Command Prefix System

| Prefix | Purpose | Example |
|--------|---------|---------|
| `ai:` | Force AI processing | `ai: List all PDF files` |
| `!` | Force shell command | `!ls -la /s3/` |
| `analytics:` | Force analytics | `analytics: summary` |
| No prefix | Auto-detected | `Show summary` |

### Basic Command Examples

#### 📂 File Operations

```bash
# Natural language commands
📝 > List all PDF files
📝 > Find files larger than 10MB
📝 > Delete all log files older than 30 days
📝 > Copy all JSON files to /s3/backup/

# Direct shell commands
📝 > ls -la /s3/
📝 > cat /s3/data.json
📝 > find /s3/ -name "*.txt"
📝 > grep "error" /s3/logs/*.log
```

#### 📊 Analytics Commands

```bash
📝 > Show summary
📝 > Find duplicates
📝 > Cleanup
📝 > Analyze file: data.csv
📝 > Storage report
📝 > Show me a summary of my bucket
```

#### 🧠 Memory Management

```bash
# Save a memory
📝 > save memory user1: {"name": "Miguel", "age": 30, "role": "developer"}

# List all memories
📝 > list memories

# Archive to cloud (JSONL)
📝 > archive all

# Summarize cloud memories
📝 > summarize cloud

# Search memories
📝 > search role=developer

# Memory summary report
📝 > memory summary
```

#### 🔍 Inspection & Debugging

```bash
📝 > inspect: ls -la /s3/
📝 > triggers
📝 > debug
📝 > help
```

---

## 🔧 Command Reference

### AI Command Triggers

| Category | Keywords |
|----------|----------|
| **File Operations** | find, list, delete, move, copy, create, show, download, upload, search, make, remove, rename, mkdir, rmdir, cat, head, tail, grep, sort, uniq, summarize, analyze, read, write, edit, modify, update, view, add, change, set |
| **JSON Operations** | .json, add.*json, remove.*json, update.*json, json.*add, json.*remove, json.*update |
| **Memory Operations** | save memory, list memories, archive all, summarize cloud, search.*=, memory summary |

### Analytics Triggers

| Category | Keywords |
|----------|----------|
| **Summary** | summary, overview, status, stats, insight |
| **Duplicates** | duplicate, duplicates, copies |
| **Cleanup** | cleanup, unused, old |
| **Analysis** | analyze, file analysis |

### Special Prefixes

| Prefix | Description |
|--------|-------------|
| `ai:` | Force AI processing |
| `!` | Force shell command (bypass AI) |
| `!ai` | Force AI processing |
| `analytics:` | Force analytics processing |

### Shell Commands (Direct Execution)

```bash
# File operations
ls, cat, head, tail, wc, grep, find, sort, uniq
touch, mkdir, rmdir, rm, mv, cp, ln
echo, printf, date

# File information
file, stat, du, df, basename, dirname, realpath

# Text processing
tr, cut, paste, sed, awk, tee, xargs

# Permissions
chmod, chown
```

---

## 🔌 Integration Guide

### Adding New Commands

#### 1. Create a New Command Module

Create `commands/my_commands.py`:

```python
"""My custom commands"""
from ui.printer import Printer
from ui.input_handler import InputHandler

class MyCommands:
    """Handle my custom commands"""
    
    def __init__(self, workspace):
        self.workspace = workspace
        self.printer = Printer()
        self.input = InputHandler()
    
    async def execute(self, command: str) -> str:
        """Execute a custom command"""
        if 'mycommand' in command.lower():
            return await self._my_custom_action(command)
        return "❌ Unknown command"
    
    async def _my_custom_action(self, command: str) -> str:
        """Custom action implementation"""
        # Your code here
        return "✅ Custom action executed!"
```

#### 2. Register in Menu

Update `ui/menu.py`:

```python
from commands.my_commands import MyCommands

class Menu:
    def __init__(self, workspace):
        # ... existing init ...
        self.my_commands = MyCommands(workspace)
    
    async def process_command(self, command: str) -> bool:
        # ... existing checks ...
        
        # Check for custom commands
        if self._is_my_command(command):
            result = await self.my_commands.execute(command)
            print(result)
            return True
```

### Adding AI Capabilities

To extend the AI's understanding, update `config/prompts.py`:

```python
def build_ai_prompt(task: str) -> str:
    return f"""Generate a single command to accomplish this task:
{task}

RULES:
1. Use grep -r for searching content
2. Use xargs instead of -exec
3. All paths under /s3/
4. No trailing backslashes
5. Use semicolons in while loops

# YOUR CUSTOM RULES HERE

Examples:
✅ find /s3/ -name "*.json" | xargs grep -l "Miguel"
✅ grep -r "Miguel" /s3/ --include="*.json"
✅ find /s3/ -type f -name "*.log" | xargs rm -f
✅ find /s3/ -name "file.txt" | while read f; do sed '/pattern/d' "$f" > "$f.tmp" && mv "$f.tmp" "$f"; done

Command:"""
```

### Customizing Analytics

Extend `commands/analytics_commands.py`:

```python
async def _show_summary(self) -> str:
    """Custom summary with additional metrics"""
    summary = await self.insights.get_bucket_summary()
    
    # Add custom metrics
    summary['my_custom_metric'] = await self._calculate_custom_metric()
    
    # Customize output
    output = f"""
    ... your custom output ...
    """
    return output
```

### Memory System Integration

```python
from memory.memory_manager import MemoryManager

class MyMemoryIntegration:
    def __init__(self, workspace):
        self.memory = MemoryManager(workspace)
    
    async def save_user_data(self, user_id: str, data: dict):
        """Save user data as a memory"""
        await self.memory.save_local_memory(user_id, data)
    
    async def get_user_data(self, user_id: str):
        """Retrieve user data"""
        return await self.memory.read_local_memory(user_id)
```

---

## 📁 File Structure

```
Mirage-S3/
├── main.py                      # Application entry point
├── requirements.txt             # Python dependencies
├── setup.py                     # Package setup
├── .env                         # Environment variables (create this)
│
├── ai/                          # AI integration
│   ├── __init__.py
│   ├── client.py               # DeepSeek API client
│   └── generator.py            # AI command generation
│
├── commands/                    # Command handlers
│   ├── __init__.py
│   ├── analytics_commands.py   # Storage analytics
│   ├── memory_commands.py      # Memory management
│   └── command_inspector.py    # Command inspection
│
├── config/                      # Configuration
│   ├── __init__.py
│   ├── settings.py             # Settings loader
│   └── prompts.py              # AI prompt templates
│
├── core/                        # Core functionality
│   ├── __init__.py
│   ├── workspace.py            # S3 workspace management
│   ├── validator.py            # Command validation
│   └── executor.py             # Command execution
│
├── memory/                      # Memory management
│   ├── __init__.py
│   └── memory_manager.py       # JSON/JSONL memory operations
│
├── ui/                          # User interface
│   ├── __init__.py
│   ├── menu.py                 # Main menu
│   ├── printer.py              # Output formatting
│   └── input_handler.py        # User input handling
│
├── utils/                       # Utilities
│   ├── __init__.py
│   ├── constants.py            # Constants (allowed commands)
│   └── jsonl_handler.py        # JSONL file operations
│
└── tests/                       # Tests
    ├── __init__.py
    └── test_*.py               # Test files
```

---

## 📚 API Reference

### Core Components

#### Workspace (`core/workspace.py`)

```python
class S3Workspace:
    def connect(self) -> Workspace:
        """Initialize connection to S3"""
        
    async def execute(self, command: str) -> subprocess.CompletedProcess:
        """Execute a command in the workspace"""
```

#### Command Executor (`core/executor.py`)

```python
class CommandExecutor:
    async def execute(self, cmd: str, confirm: bool = True) -> tuple[bool, str]:
        """Execute a validated command"""
```

#### AI Generator (`ai/generator.py`)

```python
class CommandGenerator:
    async def generate(self, task: str) -> str:
        """Generate a command from natural language"""
```

### Analytics

#### Storage Insights (`commands/analytics_commands.py`)

```python
class StorageInsights:
    async def get_bucket_summary(self) -> Dict[str, Any]:
        """Get comprehensive bucket statistics"""
        
    async def find_duplicates(self) -> List[Dict[str, Any]]:
        """Find potential duplicate files"""
        
    async def get_unused_files(self, days: int = 90) -> List[Dict[str, Any]]:
        """Find unused files"""
```

### Memory Management

#### Memory Manager (`memory/memory_manager.py`)

```python
class MemoryManager:
    async def save_local_memory(self, memory_id: str, data: Dict) -> bool:
        """Save memory as JSON"""
        
    async def read_local_memory(self, memory_id: str) -> Optional[Dict]:
        """Read local memory"""
        
    async def append_to_cloud(self, memory: Dict) -> bool:
        """Append to cloud JSONL"""
        
    async def append_all_to_cloud(self) -> int:
        """Batch archive all memories"""
        
    async def search_cloud(self, key: str, value: Any) -> List[Dict]:
        """Search cloud memories"""
```

### Command Inspector

#### Inspector (`commands/command_inspector.py`)

```python
class CommandInspector:
    def inspect(self, command: str) -> Dict[str, Any]:
        """Inspect a command and return triggers"""
        
    def explain(self, command: str) -> str:
        """Get human-readable explanation"""
        
    def show_all_triggers(self) -> str:
        """Show all trigger keywords"""
```

---

## 🐛 Troubleshooting

### Common Issues & Solutions

#### 1. Import Errors

```bash
❌ ModuleNotFoundError: No module named 'commands.analytics_command'
```
**Solution**: Ensure all command files are named correctly and `__init__.py` exports them properly.

```bash
❌ ImportError: cannot import name 'MemoryManager'
```
**Solution**: Check that `memory/__init__.py` exports `MemoryManager` and the class is correctly defined.

#### 2. Configuration Issues

```bash
❌ ValidationError: bucket Input should be a valid string
```
**Solution**: Check your `.env` file and ensure all required variables are set:
- `QINIU_ACCESS_KEY`
- `QINIU_SECRET_KEY`
- `QINIU_BUCKET_NAME`
- `QINIU_ENDPOINT_URL`

#### 3. Command Execution Issues

```bash
❌ find: unknown predicate '-exec'
```
**Solution**: The AI prompt has been updated to use `xargs` instead of `-exec`. If you still see this, update `config/prompts.py`.

```bash
❌ 'touch' not allowed
```
**Solution**: Add `touch` to `ALLOWED_COMMANDS` in `utils/constants.py`.

#### 4. AI Generation Issues

```bash
❌ AI error: API key not found
```
**Solution**: Ensure `DEEPSEEK_API_KEY` is set in your `.env` file.

### Debugging Tips

1. **Enable Debug Mode**:
   ```bash
   📝 > debug
   ```
   This shows command inspection before execution.

2. **Inspect Commands**:
   ```bash
   📝 > inspect: <command>
   ```
   Shows how the command will be routed.

3. **View All Triggers**:
   ```bash
   📝 > triggers
   ```
   Shows all keywords that trigger AI, analytics, or shell.

4. **Check Logs**:
   - Look for error messages in the console
   - Check for any printed debug statements

### Quick Diagnostic Checklist

- [ ] `.env` file exists with all required variables
- [ ] `requirements.txt` installed correctly
- [ ] `main.py` imports without errors
- [ ] `ai/generator.py` can connect to DeepSeek
- [ ] `core/workspace.py` can connect to S3
- [ ] Commands are properly routed (use `inspect:` to check)
- [ ] AI-generated commands are valid (use `debug` mode)

---

## 🤝 Contributing

### Development Setup

```bash
# Fork and clone the repository
git clone https://github.com/your-username/Mirage-S3.git
cd Mirage-S3

# Create a virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install development dependencies
pip install -r requirements.txt
pip install -e .  # Install in development mode
```

### Code Style

- Follow PEP 8 guidelines
- Use type hints
- Add docstrings for all public methods
- Keep functions focused and single-purpose

### Testing

```bash
# Run tests
python -m pytest tests/

# Run specific test
python -m pytest tests/test_analytics.py
```

### Submitting Changes

1. Create a feature branch
2. Make your changes with clear commits
3. Add tests for new functionality
4. Update documentation
5. Submit a pull request

### Feature Request Template

```markdown
## Feature: [Feature Name]

### Description
[Clear description of the feature]

### Use Case
[Why this feature is useful]

### Example Usage
[How users would use this feature]

### Implementation Notes
[Any technical considerations]
```

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- [Mirage](https://github.com/mirage) - S3 filesystem mounting
- [DeepSeek](https://deepseek.com/) - AI API
- [Qiniu](https://qiniu.com/) - Cloud storage provider

---

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/MiguelJunXiang/Mirage-S3/issues)
- **Documentation**: See this README
- **Email**: [Your Email]

---

## 🚀 Quick Start Summary

```bash
# Clone and install
git clone https://github.com/MiguelJunXiang/Mirage-S3.git
cd Mirage-S3
pip install -r requirements.txt

# Configure
cp .env.example .env
# Edit .env with your credentials

# Run
python main.py

# Try some commands
📝 > help
📝 > Show summary
📝 > Find duplicates
📝 > save memory test: {"data": "test"}
📝 > list memories
```

---
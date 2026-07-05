# USAGE EXAMPLES - Real-World Scenarios

This file shows exactly how to use every feature of the Autonomous AI System.

## 1. BASIC CONVERSATION

```python
# Start the system
python main.py

# Voice commands (say after wake word "Hey Assistant"):
"Hello!"
"What can you do?"
"Tell me about yourself"
"What's the weather like?" # Uses OSINT
```

## 2. NETWORK SECURITY

```python
# Scan your local network
"scan the network"
"scan network for devices"

# Check specific IP
"scan ports on 192.168.1.100"

# Deep vulnerability scan
"perform deep scan on 192.168.1.50"

# Check security events
"show me security events"
"any intrusions detected?"

# Get firewall status
"what's the firewall status"
"check Windows Firewall"
```

## 3. MATHEMATICS

```python
# Algebra
"solve x^2 + 5x + 6 = 0"
"solve x^3 - 6x^2 + 11x - 6 = 0"
"factor x^2 - 9"
"expand (x + 3)(x - 2)"

# Calculus
"differentiate sin(x) * cos(x)"
"integrate x^2 + 3x from 0 to 5"
"find the limit of (x^2 - 1)/(x - 1) as x approaches 1"
"Taylor series of e^x at 0 to order 5"

# Linear Algebra
"find eigenvalues of [[1, 2], [3, 4]]"
"calculate determinant of [[1, 2, 3], [4, 5, 6], [7, 8, 9]]"
"inverse of [[1, 2], [3, 4]]"

# 3D Visualization
"create 3D plot of z = x^2 + y^2"
"visualize the function sin(x) * cos(y)"
```

## 4. PROJECT & CODE MANAGEMENT

```python
# Analyze project
"analyze project at C:\\Users\\YourName\\Projects\\myapp"
"show me TODO items in my code"
"list all Python files in my project"

# GitHub integration
"show my GitHub repositories"
"clone https://github.com/user/repo"
"check git status of current project"
"commit changes with message 'Fixed bug'"

# VSCode integration
"find VSCode workspaces"
"analyze code file at C:\\path\\to\\file.py"
```

## 5. AUTONOMOUS AGENTS

```python
# Deploy single agent
"deploy a research agent to study machine learning"
"create a coder agent to refactor my Python code"
"deploy an executor agent to organize my files"

# Deploy multiple agents
"deploy agents to research, analyze, and implement solution for X"

# Check agent status
"show me active agents"
"what are my agents working on"
"get status of agent abc12345"

# Get agent results
"what did the research agent find"
"show me agent results"
```

## 6. DEVICE SYNCHRONIZATION

```python
# Discover devices
"scan for other devices"
"show available devices"
"what devices do you see"

# Sync to device
"sync to my laptop"
"switch context to my phone"
"authorize device xyz123"

# Transfer state
"send my current conversation to desktop"
```

## 7. OSINT (OPEN SOURCE INTELLIGENCE)

```python
# Flight tracking
"track flight AA1234"
"search for flights from JFK to LAX"
"show me flight information"

# Business research
"lookup company information for Microsoft"
"search business records for Tesla"

# Domain/IP research
"whois google.com"
"get information about IP 8.8.8.8"
"check domain registration for example.com"

# CVE database
"search for CVE-2024-1234"
"find vulnerabilities related to Apache"

# GitHub search
"search GitHub for machine learning repositories"
"find GitHub user openai"

# Cryptocurrency
"track Bitcoin price"
"show me Ethereum market data"

# Weather
"get weather for New York"
"what's the weather in Tokyo"
```

## 8. SYSTEM AUTOMATION

```python
# File operations
"list files in C:\\Users\\YourName\\Documents"
"copy file from X to Y"
"read file at C:\\path\\to\\file.txt"
"write text to new file"

# Process management
"show running processes"
"kill process with PID 1234"
"kill all Chrome processes"

# System info
"show system information"
"what's the CPU usage"
"how much memory is available"
"check disk space"

# Window control
"focus window named Chrome"
"get active window info"

# Application control
"open notepad"
"launch calculator"
"start cmd"
```

## 9. SCHEDULED TASKS

```python
# From Python code:
from core.task_scheduler import TaskScheduler

scheduler = TaskScheduler(ai_system)

# Add custom task
def my_task():
    print("Running my task!")

scheduler.add_custom_task(
    interval="15 minutes",
    task_func=my_task,
    name="My Custom Task"
)

# Default tasks run automatically:
# - Network scan every hour
# - Check pending tasks every 15 min
# - GitHub sync every 30 min
# - System health every 5 min
```

## 10. WEB INTERFACE

```bash
# Start with web UI
python main.py --web-ui

# Or specify port
python main.py --web-ui --port 8080

# Then open browser
http://localhost:8080
```

**Web UI Features:**
- Chat interface
- Real-time system status
- Active agent monitoring
- Security events dashboard
- CPU/Memory graphs
- Task management

## 11. VOICE CONTROL

```python
# Wake word detection (always listening)
"Hey Assistant, <your command>"

# Examples:
"Hey Assistant, scan the network"
"Hey Assistant, solve x^2 + 4x + 4 = 0"
"Hey Assistant, deploy a research agent"

# Change wake word in config.py:
WAKE_WORDS = ["hey jarvis", "hey computer", "ok claude"]

# Disable voice:
python main.py --no-voice
```

## 12. MEMORY & CONTEXT

```python
# AI remembers all conversations
"What did we talk about yesterday?"
"Remember that I prefer Python"
"What tasks are pending?"

# Search memory
"search my conversations for network security"

# Set preferences
"Set my preferred language to Spanish"
"Remember that I work on project X"

# View history
"show my conversation history"
"what were my recent commands"
```

## 13. 3D VISUALIZATIONS

```python
# Network topology
"create network map"
"visualize network topology in 3D"

# Mathematical surfaces
"3D plot of z = sin(x) * cos(y)"
"visualize z = x^2 + y^2"

# Custom blueprints
"create system architecture blueprint"
```

## 14. MULTI-AGENT COORDINATION

```python
# Complex tasks with multiple agents
"I need to build a web app. Deploy agents to:
1. Research best frameworks
2. Design the architecture
3. Write the code
4. Test everything"

# The system will:
# 1. Deploy research agent for framework analysis
# 2. Deploy analyst agent for architecture
# 3. Deploy coder agent for implementation
# 4. Deploy executor agent for testing

# Track progress:
"show agent status"
"what are they working on"
"get results from research agent"
```

## 15. ADVANCED EXAMPLES

### Complete Project Analysis

```python
ai.process_text_command("""
Analyze my project at C:\\Users\\Dev\\myproject:
1. Count lines of code
2. Find all TODO items
3. Check git status
4. Analyze complexity
5. Create a report
""")
```

### Security Audit

```python
ai.process_text_command("""
Perform complete security audit:
1. Scan local network
2. Check for vulnerabilities
3. Review open ports
4. Check firewall status
5. Monitor for intrusions
6. Create 3D network map
7. Generate security report
""")
```

### Mathematical Research

```python
ai.process_text_command("""
Research Fourier transforms:
1. Deploy research agent
2. Explain the mathematics
3. Show examples
4. Create visualizations
5. Write summary
""")
```

### Multi-Device Workflow

```python
# On Desktop:
"Deploy research agent to analyze quantum computing"

# Switch to Laptop:
"Hey Assistant, sync from desktop"
"Show me what the research agent found"
"Continue the research"

# Back to Desktop:
"Sync latest updates"
```

## 16. INTEGRATION EXAMPLES

### Python Script Integration

```python
from main import AutonomousAI

# Create AI instance
ai = AutonomousAI()

# Use specific subsystems
result = ai.math.solve_equation("x**2 - 9", "x")
devices = ai.security.scan_network()
info = ai.osint.get_ip_info("1.1.1.1")

# Process commands programmatically
ai.process_text_command("scan the network")
```

### Automation Script

```python
import schedule
from main import AutonomousAI

ai = AutonomousAI()

# Auto-scan network every hour
schedule.every(1).hours.do(
    lambda: ai.process_text_command("scan network")
)

# Auto-backup projects daily
schedule.every().day.at("03:00").do(
    lambda: ai.process_text_command("backup all projects")
)

# Run
while True:
    schedule.run_pending()
    time.sleep(60)
```

## 17. TROUBLESHOOTING COMMANDS

```python
# Check system status
"system status"
"show diagnostics"

# View logs
"show error log"
"export diagnostics"

# Test components
"test security system"
"test math engine"
"test voice recognition"

# Reset specific subsystem
"restart voice recognition"
"clear memory cache"
"reset agent queue"
```

---

## TIPS & TRICKS

1. **Chain commands**: "Scan network, then create 3D map, then check for vulnerabilities"

2. **Use context**: The AI remembers previous conversation, so you can reference earlier topics

3. **Natural language**: Speak naturally, the AI understands context and intent

4. **Be specific**: Instead of "analyze code", say "analyze Python code at C:\\path and find bugs"

5. **Use agents for long tasks**: "Deploy agent to..." for tasks that take time

6. **Check status often**: "show active agents" and "system status" are your friends

7. **Combine features**: "Search GitHub for X, then deploy agent to analyze the code"

---

## POWER USER SHORTCUTS

```python
# Quick network security check
"netsec"  # Scans network, checks firewall, reviews events

# Quick math solve
"solve: x^2 + 5x + 6"

# Quick agent deploy
"agent: research quantum computing"

# Quick system check
"status"  # Shows CPU, memory, agents, security

# Quick visualization
"viz: z = x^2 + y^2"
```

These are just examples - the AI understands natural language, so experiment with your own commands!

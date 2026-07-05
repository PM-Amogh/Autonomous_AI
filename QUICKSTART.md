# 🚀 QUICK START GUIDE

## Get Running in 5 Minutes

### Step 1: Install (5-30 minutes)
```cmd
cd autonomous_ai
install.bat
```

**What happens:**
- Creates Python virtual environment
- Installs all dependencies (~2GB)
- Downloads AI models (~3-5GB)
- Sets up databases and folders

☕ Grab coffee - model download takes time on first run!

### Step 2: Start the AI
```cmd
start.bat
```

**OR** if you want the web interface:
```cmd
venv\Scripts\activate
python main.py --web-ui
```

Then open browser: http://localhost:8080

### Step 3: Test It!

**Voice Test:**
Say: `"Hey Assistant, scan the network"`

**Text Test:**
Type in console: `scan network`

**Web UI Test:**
Open http://localhost:8080 and type: `Hello!`

---

## 🎯 First Commands to Try

### Security & Network
```
scan the network
show me security events
what devices are on my network
analyze network for vulnerabilities
```

### Mathematics
```
solve x^2 + 5x + 6 = 0
integrate x^2 + 3x from 0 to 5
differentiate sin(x) * cos(x)
create 3D plot of z = x^2 + y^2
```

### Projects & Code
```
analyze my project at C:\Users\...\myproject
show me pending tasks
what are my recent projects
find TODO items in my code
```

### OSINT & Research
```
search for flight AA1234
lookup company information for Microsoft
check if domain example.com is registered
find CVE information for CVE-2024-1234
```

### Agents & Automation
```
deploy a research agent to study quantum computing
create an agent to complete my Python project
deploy multiple agents to analyze and fix bugs
```

### Device Sync
```
show available devices
sync to my laptop
switch context to phone
```

---

## ⚡ Power User Tips

### 1. Enable Web UI by Default
Edit `main.py`, add at bottom of `main()` function:
```python
ai.web_ui = WebUI(ai)
ai.web_ui.run_async()
```

### 2. Set Your GitHub Token
```python
# In Python console or script
from main import ai
ai.projects.set_github_token("ghp_YOUR_TOKEN_HERE")
```

### 3. Customize Wake Words
Edit `config.py`:
```python
WAKE_WORDS = ["hey jarvis", "hey computer", "hey friday"]
```

### 4. Auto-Start on Boot (Windows)
Create shortcut to `start.bat`, place in:
```
C:\Users\YourName\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup
```

### 5. Reduce Memory Usage
Edit `config.py`:
```python
LLM_MODEL = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"  # Uses ~2GB RAM
QUANTIZATION = "4bit"  # Keeps VRAM under 4GB
```

---

## 🔧 Troubleshooting

### "ModuleNotFoundError"
```cmd
venv\Scripts\activate
pip install -r requirements.txt
```

### Voice Not Working
```cmd
pip install pyaudio
# If that fails, download wheel from:
# https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio
pip install PyAudio‑0.2.11‑cp39‑cp39‑win_amd64.whl
```

### CUDA Out of Memory
Edit `config.py`:
```python
LLM_MODEL = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
```
Restart the system.

### Network Scanning Needs Admin
Right-click `start.bat` → "Run as Administrator"

### Web UI Won't Start
```cmd
pip install flask flask-socketio
```

---

## 📊 Performance Expectations

**With NVIDIA GPU (4-8GB VRAM):**
- Response time: 1-3 seconds
- Network scan: 10-30 seconds
- Math computation: < 1 second
- Agent deployment: Immediate

**CPU Only:**
- Response time: 5-15 seconds
- Network scan: 10-30 seconds
- Math computation: < 1 second
- Everything works, just slower

---

## 🎓 Learning Path

### Day 1: Basics
- Talk to the AI
- Try security scanning
- Solve simple math
- Check system status

### Day 2: Automation
- Deploy your first agent
- Set up project tracking
- Configure GitHub integration
- Try OSINT features

### Day 3: Advanced
- Multi-device sync
- Custom task scheduling
- Security monitoring
- Complex agent coordination

### Week 2: Mastery
- Create custom agents
- Build automation workflows
- Integrate with your tools
- Optimize for your hardware

---

## 🔐 Security Best Practices

1. **Run network scans only on YOUR network**
2. **Don't share your encryption keys** (in `.autonomous_ai/data/sync_key.key`)
3. **Review agent actions** before authorizing destructive operations
4. **Keep logs private** - they contain conversation history
5. **Use strong GitHub tokens** with minimal permissions

---

## 📱 Mobile Integration (Future)

Coming soon: Android/iOS companion apps for:
- Voice commands anywhere
- Device sync on-the-go
- Mobile notifications
- Remote system control

---

## 💡 Example Workflows

### Morning Routine
```
1. "Hey Assistant, good morning"
   → System status, pending tasks, calendar

2. "Scan the network"
   → Security check

3. "What projects need work?"
   → Project status
```

### Coding Session
```
1. "Analyze my project at C:\Code\myapp"
2. "Find all TODO items"
3. "Deploy a coder agent to implement feature X"
4. "Commit changes with message 'Implemented X'"
```

### Research Session
```
1. "Deploy research agent for topic X"
2. "Search for recent papers on X"
3. "Create 3D visualization of the data"
4. "Generate a summary report"
```

---

## 🆘 Need Help?

1. **Check Logs**: `.autonomous_ai/logs/ai_system.log`
2. **View Errors**: `.autonomous_ai/logs/errors.log`
3. **Diagnostics**: Type `export diagnostics` in console
4. **Reset**: Delete `.autonomous_ai` folder and run `install.bat` again

---

## 🎉 You're Ready!

The AI is now your:
- 🧠 **Research Assistant**
- 🔐 **Security Analyst**
- 💻 **Coding Partner**
- 📊 **Data Scientist**
- 🤖 **Automation Engineer**

**Start with**: `"Hey Assistant, what can you do?"`

---

**Remember**: This runs 100% locally. Your data never leaves your machine. 🔒

# AUTONOMOUS AI SYSTEM

**Complete Local AI Assistant with Advanced Capabilities**

A fully autonomous, offline AI assistant that runs entirely on your local machine with no internet dependency (after initial setup). Features voice interaction, multi-device sync, cybersecurity tools, advanced mathematics, agent deployment, and complete system control.

NOTE : This project is still under development

## 🌟 Features

### Core Capabilities
- **🗣️ Voice Interaction**: Wake word detection, continuous listening via Bluetooth
- **🧠 Advanced AI**: Local LLM with conversation memory and context awareness
- **🔐 Cybersecurity**: Network scanning, intrusion detection, vulnerability analysis
- **📊 Mathematics**: Symbolic computation, calculus, linear algebra, 3D visualization
- **🤖 Autonomous Agents**: Deploy specialized agents for complex tasks
- **🔄 Multi-Device Sync**: Seamlessly switch between your devices
- **🔍 OSINT**: Flight tracking, public records, GitHub search, CVE database
- **💻 System Control**: Full automation, file management, application control
- **📁 Project Integration**: GitHub and VSCode integration, auto-complete pending work
- **🌐 3D Visualization**: Interactive network maps and mathematical blueprints

### Advanced Features
- Persistent memory across sessions
- Semantic search through conversations and documents
- Natural language command processing
- Encrypted device synchronization
- Real-time network security monitoring
- Complex mathematical problem solving
- Autonomous task completion
- Multi-agent coordination
- Voice-activated control
- System-level automation

## 🚀 Quick Start

### Prerequisites
- **OS**: Windows 10/11
- **Python**: 3.9 or higher
- **RAM**: 8GB minimum (16GB recommended)
- **GPU**: NVIDIA GPU with 4-8GB VRAM (optional but recommended)
- **Storage**: 10GB free space for models and data

### Installation

1. **Clone or download this repository**
```bash
cd autonomous_ai
```

2. **Run the installation script**
```cmd
install.bat
```

This will:
- Create a virtual environment
- Install all dependencies
- Download AI models
- Configure the system

3. **Start the AI system**
```cmd
venv\Scripts\activate.bat
python main.py
```

## 📖 Usage

### Voice Commands

After starting the system, it will listen for the wake word: **"Hey Assistant"**

Example voice commands:
- "Hey Assistant, scan the network"
- "Hey Assistant, solve the equation x^2 + 5x + 6 = 0"
- "Hey Assistant, deploy an agent to complete my Python project"
- "Hey Assistant, show me pending tasks"
- "Hey Assistant, search for flight AA1234"
- "Hey Assistant, what's the security status"

### Text Interface

You can also interact via text in the console:
```
AI System is running...
> scan network
> analyze project at C:\Users\...\myproject
> create 3D visualization of network topology
```

### Configuration

Edit `config.py` to customize:
- Model selection (based on your GPU)
- Wake words
- Security settings
- Device sync options
- Automation permissions

## 🔧 System Architecture

```
autonomous_ai/
├── config.py                 # Global configuration
├── main.py                   # Main orchestrator
├── core/
│   └── ai_brain.py          # LLM integration
├── memory/
│   └── memory_system.py     # Persistent storage
├── voice/
│   └── voice_system.py      # Speech recognition & TTS
├── security/
│   └── security_system.py   # Network & intrusion detection
├── math/
│   └── math_system.py       # Mathematical computation
├── agents/
│   └── agent_system.py      # Autonomous agents
├── device_sync/
│   └── sync_system.py       # Multi-device synchronization
├── osint/
│   └── osint_system.py      # Open source intelligence
├── visualization/
│   └── viz_3d.py            # 3D visualizations
└── automation/
    ├── automation_system.py # System control
    └── project_integration.py # GitHub/VSCode integration
```

## 🎯 Use Cases

### For Developers
- Auto-complete pending projects
- Analyze code repositories
- Deploy agents to fix bugs
- Track GitHub issues
- Manage VSCode workspaces

### For Researchers
- Solve complex mathematical equations
- Create 3D visualizations
- Research CVE databases
- Generate research reports
- Multi-agent research coordination

### For Security Professionals
- Network scanning and mapping
- Intrusion detection
- Vulnerability analysis
- OSINT gathering
- Security event monitoring

### For Power Users
- Complete system automation
- Voice-controlled workflows
- Multi-device synchronization
- Task management
- File organization

## 🔐 Security Features

### Network Security
- **Port Scanning**: Comprehensive port and service detection
- **Vulnerability Assessment**: Identify known security issues
- **Intrusion Detection**: Real-time packet analysis
- **Network Mapping**: 3D topology visualization
- **Firewall Integration**: Monitor Windows Firewall status

### Data Security
- **Encrypted Sync**: All device synchronization is encrypted
- **Local Storage**: All data stays on your machine
- **No Cloud**: Zero cloud dependencies after setup
- **Secure Memory**: Encrypted conversation storage

## 📊 Mathematical Capabilities

- **Symbolic Math**: Solve equations, simplify expressions
- **Calculus**: Derivatives, integrals, limits, series
- **Linear Algebra**: Matrix operations, eigenvalues
- **Differential Equations**: Solve ODEs and PDEs
- **Numerical Methods**: Integration, regression
- **3D Plotting**: Interactive mathematical visualizations

## 🤖 Agent System

Deploy specialized agents for complex tasks:

```python
# Example: Deploy research agent
"Hey Assistant, deploy a research agent to analyze quantum computing advancements"

# Example: Deploy coding agent
"Hey Assistant, create a coder agent to refactor my Python project"

# Example: Multi-agent coordination
"Hey Assistant, deploy multiple agents to research, analyze, and implement a solution for X"
```

## 🔄 Device Synchronization

The AI seamlessly switches between your devices:

1. **Automatic Discovery**: Finds other devices on your network
2. **Context Sharing**: Transfers conversation and state
3. **Permission-Based**: Requires authorization first
4. **Encrypted**: All sync is encrypted

## 🛠️ Troubleshooting

### Model Loading Issues
If the default model fails to load:
1. Edit `config.py`
2. Change `LLM_MODEL` to `"TinyLlama/TinyLlama-1.1B-Chat-v1.0"`
3. Restart the system

### Voice Recognition Not Working
1. Check microphone permissions
2. Verify PyAudio installation: `pip install pyaudio`
3. Test with: `python -m voice.voice_system`

### CUDA Out of Memory
1. Reduce model size in `config.py`
2. Enable 4-bit quantization (default)
3. Use CPU-only mode

### Network Scanning Requires Admin
Run Command Prompt as Administrator:
```cmd
Right-click CMD → "Run as Administrator"
cd autonomous_ai
venv\Scripts\activate
python main.py
```

## 📝 Advanced Configuration

### Custom Models

To use different models, edit `config.py`:
```python
# For more VRAM (8GB+)
LLM_MODEL = "TheBloke/Mistral-7B-Instruct-v0.2-GPTQ"

# For less VRAM (4GB)
LLM_MODEL = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"

# For high-end systems (16GB+ VRAM)
LLM_MODEL = "TheBloke/Llama-2-13B-Chat-GPTQ"
```

### GitHub Integration

Set your GitHub token:
```python
ai.projects.set_github_token("your_github_personal_access_token")
```

### Custom Wake Words

Edit `config.py`:
```python
WAKE_WORDS = ["hey jarvis", "hey computer", "hey ai"]
```

## 🌐 OSINT Data Sources

The system integrates with:
- **OpenSky Network**: Flight tracking
- **OpenCorporates**: Business records
- **NVD**: CVE vulnerability database
- **GitHub API**: Repository and user search
- **IP Geolocation**: ipapi.co
- **WHOIS**: Domain information
- **CoinGecko**: Cryptocurrency tracking

## 🔬 Technical Details

### Memory System
- **SQLite**: Structured conversation and fact storage
- **ChromaDB**: Vector embeddings for semantic search
- **Sentence Transformers**: Generate embeddings

### Voice System
- **Whisper**: OpenAI's speech recognition
- **Pyttsx3**: Text-to-speech synthesis
- **PyAudio**: Audio I/O
- **Wake Word**: Continuous listening with activation

### AI Model
- **Quantization**: 4-bit for memory efficiency
- **Context**: Maintains 20 messages of history
- **Temperature**: 0.7 for balanced creativity
- **Max Tokens**: 2048 per response

## 📄 License

This is a complete, working implementation provided for educational and personal use.

## ⚠️ Important Notes

1. **First Run**: Initial model download may take 10-30 minutes
2. **Administrator**: Some features (network scanning) require admin rights
3. **Firewall**: May need to allow Python through Windows Firewall
4. **Microphone**: Grant microphone permissions when prompted
5. **Storage**: Keep 10GB free for models and caching

## 🤝 Support

For issues or questions:
1. Check the troubleshooting section above
2. Review log files in `.autonomous_ai/logs/`
3. Verify all dependencies are installed
4. Ensure Python 3.9+ is being used

## 🎓 Learning Resources

- **Transformers**: https://huggingface.co/docs/transformers
- **Whisper**: https://github.com/openai/whisper
- **Scapy**: https://scapy.net/
- **ChromaDB**: https://docs.trychroma.com/

---

**Built with ❤️ for autonomous local AI**

*Version 1.0 - Complete System - No APIs Required*

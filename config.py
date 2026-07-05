"""
AUTONOMOUS AI - CONFIGURATION
All system settings and constants
"""

from pathlib import Path
import os

class Config:
    # Base paths
    BASE_DIR = Path.home() / ".autonomous_ai"
    DATA_DIR = BASE_DIR / "data"
    MODELS_DIR = BASE_DIR / "models"
    LOGS_DIR = BASE_DIR / "logs"
    CACHE_DIR = BASE_DIR / "cache"
    
    # Database paths
    MEMORY_DB = DATA_DIR / "memory.db"
    VECTOR_DB = DATA_DIR / "vector_store"
    DEVICES_DB = DATA_DIR / "devices.db"
    PROJECTS_DB = DATA_DIR / "projects.db"
    
    # AI Models (optimized for 4-8GB VRAM)
    LLM_MODEL = "TheBloke/Mistral-7B-Instruct-v0.2-GPTQ"
    EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
    WHISPER_MODEL = "base"
    
    # Model settings
    MAX_TOKENS = 2048
    TEMPERATURE = 0.7
    TOP_P = 0.9
    QUANTIZATION = "4bit"  # Options: 4bit, 8bit, none
    
    # Voice settings
    WAKE_WORDS = ["hey assistant", "hey ai", "assistant"]
    SAMPLE_RATE = 16000
    CHUNK_SIZE = 1024
    SILENCE_THRESHOLD = 500
    SILENCE_DURATION = 2.0  # seconds
    
    # TTS settings
    TTS_VOICE = "en_US-lessac-medium"
    TTS_SPEED = 1.0
    
    # Memory settings
    MAX_CONTEXT_MESSAGES = 20
    MEMORY_RELEVANCE_THRESHOLD = 0.7
    RAG_TOP_K = 5
    
    # Device sync
    SYNC_PORT = 55555
    DEVICE_DISCOVERY_INTERVAL = 30  # seconds
    SYNC_ENCRYPTION_KEY = None  # Generated on first run
    
    # Security scanning
    SCAN_THREADS = 10
    PORT_SCAN_TIMEOUT = 1.0
    NETWORK_SCAN_RANGE = "192.168.1.0/24"
    
    # Automation
    SCREENSHOT_INTERVAL = 1.0
    MOUSE_MOVE_DELAY = 0.1
    KEYBOARD_TYPE_DELAY = 0.05
    
    # Agent settings
    MAX_CONCURRENT_AGENTS = 3
    AGENT_TIMEOUT = 300  # seconds
    AGENT_RETRY_ATTEMPTS = 3
    
    # OSINT settings
    OSINT_CACHE_DURATION = 3600  # seconds
    MAX_OSINT_RESULTS = 50
    
    # GitHub integration
    GITHUB_SCAN_INTERVAL = 600  # seconds
    GITHUB_AUTO_COMMIT = False
    
    # VSCode integration
    VSCODE_WORKSPACE_PATH = None
    VSCODE_AUTO_SAVE = True
    
    # System control
    ALLOW_SYSTEM_SHUTDOWN = False
    ALLOW_PROCESS_KILL = True
    ALLOW_FILE_DELETE = True
    REQUIRE_CONFIRMATION = True  # For destructive operations
    
    # Network settings
    LISTEN_ADDRESS = "0.0.0.0"
    WEB_UI_PORT = 8080
    API_PORT = 8081
    WEBSOCKET_PORT = 8082
    
    # Logging
    LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR
    LOG_ROTATION = "100MB"
    LOG_RETENTION = 30  # days
    
    # Languages
    SUPPORTED_LANGUAGES = [
        "en", "hi", "es", "fr", "de", "zh", "ja", "ru", "ar", "pt"
    ]
    DEFAULT_LANGUAGE = "en"
    
    # Math visualization
    PLOT_RESOLUTION = 1000
    PLOT_3D_POINTS = 10000
    
    # Security features
    ENABLE_IDS = True  # Intrusion Detection System
    ENABLE_FIREWALL_CONTROL = False
    ENABLE_PACKET_CAPTURE = True
    
    @classmethod
    def ensure_directories(cls):
        """Create all necessary directories"""
        for attr_name in dir(cls):
            attr = getattr(cls, attr_name)
            if isinstance(attr, Path) and attr_name.endswith('_DIR'):
                attr.mkdir(parents=True, exist_ok=True)
        
        cls.DATA_DIR.mkdir(parents=True, exist_ok=True)
        cls.MODELS_DIR.mkdir(parents=True, exist_ok=True)
        cls.LOGS_DIR.mkdir(parents=True, exist_ok=True)
        cls.CACHE_DIR.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def load_custom_config(cls, config_file: Path):
        """Load custom configuration from JSON"""
        if config_file.exists():
            import json
            with open(config_file) as f:
                custom = json.load(f)
                for key, value in custom.items():
                    if hasattr(cls, key):
                        setattr(cls, key, value)

# Initialize directories on import
Config.ensure_directories()

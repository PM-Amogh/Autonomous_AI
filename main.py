"""
MAIN ORCHESTRATOR - Autonomous AI System
Coordinates all subsystems and manages user interaction
"""

import sys
import os
import logging
import threading
import queue
import time
from datetime import datetime
from typing import Dict, Optional
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from config import Config
from core.ai_brain import AIBrain
from memory.memory_system import MemorySystem
from voice.voice_system import VoiceSystem
from security.security_system import SecuritySystem
from math_engine.math_system import MathSystem
from agents.agent_system import AgentManager, AgentType
from device_sync.sync_system import DeviceSyncSystem
from osint.osint_system import OSINTSystem
from visualization.viz_3d import Visualization3D
from automation.automation_system import AutomationSystem
from automation.project_integration import ProjectIntegration
from core.task_scheduler import TaskScheduler
from core.logging_system import diagnostics
from ui.web_ui import WebUI

# Setup logging
logging.basicConfig(
    level=getattr(logging, Config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(Config.LOGS_DIR / 'ai_system.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class AutonomousAI:
    """Main AI system orchestrator"""
    
    def __init__(self):
        logger.info("=" * 60)
        logger.info("AUTONOMOUS AI SYSTEM - INITIALIZING")
        logger.info("=" * 60)
        
        self.command_queue = queue.Queue()
        self.is_running = False
        
        # Initialize all subsystems
        self._init_subsystems()
        
        logger.info("All subsystems initialized successfully")
    
    def _init_subsystems(self):
        """Initialize all AI subsystems"""
        
        logger.info("Loading AI brain...")
        self.brain = AIBrain()
        
        logger.info("Initializing memory system...")
        self.memory = MemorySystem()
        
        logger.info("Setting up voice interaction...")
        self.voice = VoiceSystem(on_speech_callback=self._handle_voice_command)
        
        logger.info("Initializing security systems...")
        self.security = SecuritySystem()
        
        logger.info("Loading mathematics engine...")
        self.math = MathSystem()
        
        logger.info("Setting up agent deployment...")
        self.agents = AgentManager(self.brain, self.memory)
        
        logger.info("Configuring device synchronization...")
        self.device_sync = DeviceSyncSystem()
        
        logger.info("Loading OSINT capabilities...")
        self.osint = OSINTSystem()
        
        logger.info("Initializing 3D visualization...")
        self.viz = Visualization3D()
        
        logger.info("Setting up system automation...")
        self.automation = AutomationSystem()
        
        logger.info("Integrating with projects...")
        self.projects = ProjectIntegration(self.memory)
        
        logger.info("Setting up task scheduler...")
        self.scheduler = TaskScheduler(self)
        
        logger.info("Initializing web UI...")
        self.web_ui = None  # Initialized on demand
    
    def start(self):
        """Start the AI system"""
        if self.is_running:
            logger.warning("System already running")
            return
        
        self.is_running = True
        
        logger.info("=" * 60)
        logger.info("AUTONOMOUS AI SYSTEM - STARTING")
        logger.info("=" * 60)
        
        # Start voice listening
        logger.info("Activating voice recognition...")
        self.voice.start_listening()
        
        # Start device sync
        logger.info("Starting device synchronization...")
        self.device_sync.start()
        
        # Start intrusion detection if enabled
        if Config.ENABLE_IDS:
            logger.info("Starting intrusion detection...")
            self.security.start_intrusion_detection()
        
        # Start task scheduler
        logger.info("Starting task scheduler...")
        self.scheduler.start()
        
        # Load user preferences
        self._load_user_preferences()
        
        # Greet user
        greeting = self._generate_greeting()
        print(f"\n{greeting}\n")
        self.voice.speak(greeting)
        
        # Start main loop
        logger.info("System ready. Listening for commands...")
        self._main_loop()
    
    def stop(self):
        """Stop the AI system"""
        logger.info("Shutting down AI system...")
        
        self.is_running = False
        
        # Stop voice
        self.voice.stop_listening()
        
        # Stop device sync
        self.device_sync.stop()
        
        # Stop intrusion detection
        if Config.ENABLE_IDS:
            self.security.stop_intrusion_detection()
        
        # Cleanup
        self.voice.cleanup()
        
        logger.info("AI system shutdown complete")
    
    def _generate_greeting(self) -> str:
        """Generate personalized greeting"""
        hour = datetime.now().hour
        
        if hour < 12:
            time_greeting = "Good morning"
        elif hour < 18:
            time_greeting = "Good afternoon"
        else:
            time_greeting = "Good evening"
        
        # Check for pending tasks
        pending_tasks = self.memory.get_pending_tasks()
        
        greeting = f"{time_greeting}! I'm online and ready to help."
        
        if pending_tasks:
            greeting += f" You have {len(pending_tasks)} pending tasks."
        
        return greeting
    
    def _load_user_preferences(self):
        """Load saved user preferences"""
        language = self.memory.get_preference('language')
        if language:
            self.voice.set_language(language)
    
    def _main_loop(self):
        """Main processing loop"""
        while self.is_running:
            try:
                # Check command queue
                try:
                    command = self.command_queue.get(timeout=1)
                    self._process_command(command)
                except queue.Empty:
                    pass
                
                # Check agent queue
                self.agents.check_queue()
                
                # Periodic tasks
                time.sleep(0.1)
            
            except KeyboardInterrupt:
                logger.info("Received shutdown signal")
                break
            except Exception as e:
                logger.error(f"Main loop error: {e}", exc_info=True)
    
    def _handle_voice_command(self, command: str):
        """Handle voice command"""
        logger.info(f"Voice command received: {command}")
        self.command_queue.put(command)
    
    def _process_command(self, user_input: str):
        """Process user command"""
        logger.info(f"Processing: {user_input}")
        
        try:
            # Analyze intent
            intent = self.brain.analyze_intent(user_input)
            
            # Build context
            context = self._build_context()
            
            # Search memory for relevant information
            memory_results = self.memory.search_memory(user_input, top_k=3)
            if memory_results:
                context['memory_search'] = memory_results[0]['content']
            
            # Determine action type
            action = self._determine_action(user_input, intent)
            
            if action:
                response = self._execute_action(action, user_input, context)
            else:
                # General conversation
                response = self.brain.generate_response(user_input, context)
            
            # Speak response
            print(f"\nAI: {response}\n")
            self.voice.speak(response)
            
            # Store in memory
            self.memory.store_conversation(
                user_input=user_input,
                ai_response=response,
                device=self.device_sync.current_device_id,
                context=context,
                intent=intent
            )
            
            # Update device sync state
            self.device_sync.update_state(
                conversation_context=[user_input, response],
                last_interaction=datetime.now().isoformat()
            )
        
        except Exception as e:
            logger.error(f"Command processing error: {e}", exc_info=True)
            error_msg = "I encountered an error processing that request."
            self.voice.speak(error_msg)
    
    def _build_context(self) -> Dict:
        """Build current context"""
        return {
            'current_device': self.device_sync.current_device_id,
            'recent_projects': [p['name'] for p in self.memory.get_recent_projects(5)],
            'system_info': self.automation.get_system_info(),
            'active_agents': len([a for a in self.agents.get_all_agents() 
                                if a['status'] == 'working'])
        }
    
    def _determine_action(self, user_input: str, intent: Dict) -> Optional[str]:
        """Determine what action to take"""
        text_lower = user_input.lower()
        
        # Security actions
        if any(word in text_lower for word in ['scan', 'network', 'devices']):
            return 'network_scan'
        
        if 'intrusion' in text_lower or 'security events' in text_lower:
            return 'security_status'
        
        # Math actions
        if any(word in text_lower for word in ['solve', 'calculate', 'integrate', 'differentiate']):
            return 'math'
        
        # Project actions
        if 'github' in text_lower or 'repository' in text_lower:
            return 'github'
        
        if 'project' in text_lower or 'code' in text_lower:
            return 'project'
        
        # Agent deployment
        if 'deploy agent' in text_lower or 'create agent' in text_lower:
            return 'deploy_agent'
        
        # OSINT
        if 'flight' in text_lower:
            return 'flight_search'
        
        if 'search' in text_lower and any(w in text_lower for w in ['company', 'business', 'person']):
            return 'osint_search'
        
        # Device sync
        if 'switch device' in text_lower or 'sync' in text_lower:
            return 'device_sync'
        
        # System control
        if 'open' in text_lower or 'launch' in text_lower:
            return 'open_app'
        
        return None
    
    def _execute_action(self, action: str, user_input: str, context: Dict) -> str:
        """Execute specific action"""
        
        if action == 'network_scan':
            devices = self.security.scan_network()
            network_map = self.security.create_network_map(devices)
            viz_path = self.viz.create_network_map_3d(
                network_map['nodes'],
                network_map['edges'],
                title="Network Scan Results"
            )
            return f"Found {len(devices)} devices on the network. 3D visualization created at: {viz_path}"
        
        elif action == 'security_status':
            events = self.security.get_intrusion_events(10)
            if events:
                return f"Detected {len(events)} security events. Latest: {events[-1]['type']} from {events[-1]['source_ip']}"
            return "No security events detected. All systems secure."
        
        elif action == 'math':
            # Let AI brain handle with math context
            prompt = f"{user_input}\n\nUse the math system to solve this."
            return self.brain.generate_response(prompt, context)
        
        elif action == 'deploy_agent':
            agent_id = self.agents.deploy_agent(user_input, AgentType.EXECUTOR)
            return f"Deployed agent {agent_id} to work on: {user_input}"
        
        elif action == 'flight_search':
            # Extract flight number or route from input
            flights = self.osint.search_flights()
            if flights:
                return f"Found flight information: {flights[0]}"
            return "No flight information found."
        
        elif action == 'device_sync':
            devices = self.device_sync.get_available_devices()
            if devices:
                return f"Available devices: {', '.join([d['name'] for d in devices])}"
            return "No other devices detected."
        
        elif action == 'project':
            projects = self.memory.get_recent_projects(5)
            if projects:
                return f"Recent projects: {', '.join([p['name'] for p in projects])}"
            return "No projects found."
        
        return self.brain.generate_response(user_input, context)
    
    def process_text_command(self, command: str):
        """Process text command (for non-voice interface)"""
        self.command_queue.put(command)

def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Autonomous AI System')
    parser.add_argument('--web-ui', action='store_true', help='Start with web interface')
    parser.add_argument('--port', type=int, default=8080, help='Web UI port')
    parser.add_argument('--no-voice', action='store_true', help='Disable voice recognition')
    args = parser.parse_args()
    
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║         AUTONOMOUS AI SYSTEM v1.0                         ║
    ║         Complete Local AI Assistant                       ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    
    try:
        ai = AutonomousAI()
        
        # Start web UI if requested
        if args.web_ui:
            logger.info(f"Starting web UI on port {args.port}")
            ai.web_ui = WebUI(ai)
            
            # Run web UI in background
            import threading
            web_thread = threading.Thread(
                target=lambda: ai.web_ui.run(port=args.port),
                daemon=True
            )
            web_thread.start()
            
            print(f"\n🌐 Web UI available at: http://localhost:{args.port}\n")
        
        # Disable voice if requested
        if args.no_voice:
            ai.voice.is_listening = False
            logger.info("Voice recognition disabled")
        
        ai.start()
        
    except KeyboardInterrupt:
        logger.info("Shutdown requested")
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        diagnostics.log_error(e, module='main')
    finally:
        try:
            ai.stop()
        except:
            pass

if __name__ == "__main__":
    main()

"""
WEB UI - Browser-based interface for the AI system
Provides chat interface, system monitoring, and controls
"""

from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_socketio import SocketIO, emit
import threading
import logging
from pathlib import Path
from datetime import datetime
import json

from config import Config

logger = logging.getLogger(__name__)

class WebUI:
    def __init__(self, ai_system):
        self.ai = ai_system
        self.app = Flask(__name__)
        self.app.config['SECRET_KEY'] = 'autonomous-ai-secret-key'
        self.socketio = SocketIO(self.app, cors_allowed_origins="*")
        
        self._setup_routes()
        self._setup_socketio()
    
    def _setup_routes(self):
        """Setup Flask routes"""
        
        @self.app.route('/')
        def index():
            return render_template('index.html')
        
        @self.app.route('/api/chat', methods=['POST'])
        def chat():
            data = request.json
            message = data.get('message', '')
            
            if not message:
                return jsonify({'error': 'No message provided'}), 400
            
            # Process through AI system
            self.ai.process_text_command(message)
            
            return jsonify({'status': 'processing'})
        
        @self.app.route('/api/system/status')
        def system_status():
            status = {
                'running': self.ai.is_running,
                'device_id': self.ai.device_sync.current_device_id,
                'active_agents': len([a for a in self.ai.agents.get_all_agents() 
                                     if a['status'] == 'working']),
                'system_info': self.ai.automation.get_system_info(),
                'voice_active': self.ai.voice.is_listening,
                'security_events': len(self.ai.security.intrusion_events)
            }
            return jsonify(status)
        
        @self.app.route('/api/agents')
        def get_agents():
            agents = self.ai.agents.get_all_agents()
            return jsonify(agents)
        
        @self.app.route('/api/devices')
        def get_devices():
            devices = self.ai.device_sync.get_available_devices()
            return jsonify(devices)
        
        @self.app.route('/api/security/events')
        def security_events():
            events = self.ai.security.get_intrusion_events(20)
            return jsonify(events)
        
        @self.app.route('/api/tasks')
        def get_tasks():
            tasks = self.ai.memory.get_pending_tasks()
            return jsonify(tasks)
        
        @self.app.route('/api/projects')
        def get_projects():
            projects = self.ai.memory.get_recent_projects(10)
            return jsonify(projects)
        
        @self.app.route('/api/conversation/history')
        def conversation_history():
            history = self.ai.memory.get_conversation_history(limit=50)
            return jsonify(history)
        
        @self.app.route('/api/network/scan', methods=['POST'])
        def network_scan():
            devices = self.ai.security.scan_network()
            return jsonify(devices)
        
        @self.app.route('/api/math/solve', methods=['POST'])
        def solve_math():
            data = request.json
            equation = data.get('equation', '')
            variable = data.get('variable', 'x')
            
            result = self.ai.math.solve_equation(equation, variable)
            return jsonify({'solution': result})
    
    def _setup_socketio(self):
        """Setup WebSocket handlers"""
        
        @self.socketio.on('connect')
        def handle_connect():
            logger.info("WebSocket client connected")
            emit('status', {'connected': True})
        
        @self.socketio.on('disconnect')
        def handle_disconnect():
            logger.info("WebSocket client disconnected")
        
        @self.socketio.on('send_message')
        def handle_message(data):
            message = data.get('message', '')
            
            # Send to AI for processing
            self.ai.process_text_command(message)
            
            # Acknowledge receipt
            emit('message_received', {'status': 'processing'})
    
    def run(self, host='0.0.0.0', port=None):
        """Run the web server"""
        port = port or Config.WEB_UI_PORT
        
        logger.info(f"Starting web UI on http://{host}:{port}")
        self.socketio.run(self.app, host=host, port=port, debug=False)
    
    def run_async(self):
        """Run web server in background thread"""
        thread = threading.Thread(target=self.run, daemon=True)
        thread.start()
        logger.info("Web UI started in background")


# HTML Template
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Autonomous AI System</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            height: 100vh;
            display: flex;
            flex-direction: column;
        }
        
        .header {
            background: rgba(0, 0, 0, 0.3);
            color: white;
            padding: 20px;
            text-align: center;
        }
        
        .container {
            display: flex;
            flex: 1;
            overflow: hidden;
        }
        
        .sidebar {
            width: 300px;
            background: rgba(0, 0, 0, 0.2);
            color: white;
            padding: 20px;
            overflow-y: auto;
        }
        
        .main-chat {
            flex: 1;
            display: flex;
            flex-direction: column;
            background: white;
            margin: 20px;
            border-radius: 10px;
            overflow: hidden;
        }
        
        .messages {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
        }
        
        .message {
            margin: 10px 0;
            padding: 15px;
            border-radius: 10px;
            max-width: 70%;
        }
        
        .message.user {
            background: #667eea;
            color: white;
            margin-left: auto;
        }
        
        .message.ai {
            background: #f0f0f0;
            color: #333;
        }
        
        .input-area {
            display: flex;
            padding: 20px;
            border-top: 1px solid #ddd;
        }
        
        .input-area input {
            flex: 1;
            padding: 15px;
            border: 1px solid #ddd;
            border-radius: 25px;
            font-size: 16px;
            outline: none;
        }
        
        .input-area button {
            margin-left: 10px;
            padding: 15px 30px;
            background: #667eea;
            color: white;
            border: none;
            border-radius: 25px;
            cursor: pointer;
            font-size: 16px;
        }
        
        .input-area button:hover {
            background: #5568d3;
        }
        
        .status-card {
            background: rgba(255, 255, 255, 0.1);
            padding: 15px;
            margin: 10px 0;
            border-radius: 8px;
        }
        
        .status-card h3 {
            margin-bottom: 10px;
            font-size: 14px;
            opacity: 0.8;
        }
        
        .status-value {
            font-size: 24px;
            font-weight: bold;
        }
        
        .online {
            color: #00ff88;
        }
        
        .offline {
            color: #ff4444;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>🤖 Autonomous AI System</h1>
        <p>Your Personal AI Assistant</p>
    </div>
    
    <div class="container">
        <div class="sidebar">
            <div class="status-card">
                <h3>SYSTEM STATUS</h3>
                <div class="status-value online" id="status">ONLINE</div>
            </div>
            
            <div class="status-card">
                <h3>ACTIVE AGENTS</h3>
                <div class="status-value" id="agents">0</div>
            </div>
            
            <div class="status-card">
                <h3>SECURITY EVENTS</h3>
                <div class="status-value" id="security">0</div>
            </div>
            
            <div class="status-card">
                <h3>CPU USAGE</h3>
                <div class="status-value" id="cpu">0%</div>
            </div>
            
            <div class="status-card">
                <h3>MEMORY</h3>
                <div class="status-value" id="memory">0%</div>
            </div>
        </div>
        
        <div class="main-chat">
            <div class="messages" id="messages">
                <div class="message ai">
                    Hello! I'm your autonomous AI assistant. I can help with:
                    <ul>
                        <li>Network scanning and security</li>
                        <li>Complex mathematics</li>
                        <li>Code analysis and completion</li>
                        <li>OSINT research</li>
                        <li>System automation</li>
                        <li>And much more...</li>
                    </ul>
                    Try saying: "scan the network" or "solve x^2 + 5x + 6 = 0"
                </div>
            </div>
            
            <div class="input-area">
                <input type="text" id="messageInput" placeholder="Type your message..." />
                <button onclick="sendMessage()">Send</button>
            </div>
        </div>
    </div>
    
    <script src="https://cdn.socket.io/4.5.4/socket.io.min.js"></script>
    <script>
        const socket = io();
        
        socket.on('connect', () => {
            console.log('Connected to AI system');
            updateStatus();
        });
        
        function sendMessage() {
            const input = document.getElementById('messageInput');
            const message = input.value.trim();
            
            if (!message) return;
            
            // Add user message to chat
            addMessage(message, 'user');
            
            // Send to server
            fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message: message })
            });
            
            input.value = '';
        }
        
        function addMessage(text, type) {
            const messagesDiv = document.getElementById('messages');
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${type}`;
            messageDiv.textContent = text;
            messagesDiv.appendChild(messageDiv);
            messagesDiv.scrollTop = messagesDiv.scrollHeight;
        }
        
        function updateStatus() {
            fetch('/api/system/status')
                .then(r => r.json())
                .then(data => {
                    document.getElementById('agents').textContent = data.active_agents;
                    document.getElementById('security').textContent = data.security_events;
                    document.getElementById('cpu').textContent = 
                        (data.system_info.cpu.usage || 0).toFixed(1) + '%';
                    document.getElementById('memory').textContent = 
                        (data.system_info.memory.used_percent || 0).toFixed(1) + '%';
                });
        }
        
        // Update status every 5 seconds
        setInterval(updateStatus, 5000);
        
        // Enter key to send
        document.getElementById('messageInput').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                sendMessage();
            }
        });
    </script>
</body>
</html>
"""

# Save template
def save_template():
    templates_dir = Path(__file__).parent / 'templates'
    templates_dir.mkdir(exist_ok=True)
    
    with open(templates_dir / 'index.html', 'w') as f:
        f.write(HTML_TEMPLATE)

if __name__ == '__main__':
    save_template()
    print("Web UI template saved")

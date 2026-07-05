"""
DEVICE SYNC SYSTEM - Seamless multi-device synchronization
Automatically switch context between user's devices
"""

import socket
import threading
import json
import time
import hashlib
from typing import List, Dict, Optional
from datetime import datetime
import logging
from pathlib import Path
import pickle

from cryptography.fernet import Fernet
from config import Config

logger = logging.getLogger(__name__)

class Device:
    def __init__(
        self,
        device_id: str,
        name: str,
        ip: str,
        device_type: str,
        last_seen: datetime = None
    ):
        self.id = device_id
        self.name = name
        self.ip = ip
        self.type = device_type  # laptop, phone, tablet, desktop
        self.last_seen = last_seen or datetime.now()
        self.is_active = False
        self.capabilities = []
        self.current_context = {}
    
    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'name': self.name,
            'ip': self.ip,
            'type': self.type,
            'last_seen': self.last_seen.isoformat(),
            'is_active': self.is_active,
            'capabilities': self.capabilities,
            'context': self.current_context
        }

class DeviceSyncSystem:
    def __init__(self):
        self.devices = {}
        self.current_device_id = self._get_device_id()
        self.encryption_key = self._load_or_create_key()
        self.cipher = Fernet(self.encryption_key)
        self.server_socket = None
        self.is_running = False
        self.discovery_thread = None
        self.server_thread = None
        
        # Current state to sync
        self.current_state = {
            'conversation_context': [],
            'active_task': None,
            'recent_files': [],
            'clipboard': '',
            'location': None
        }
    
    def _get_device_id(self) -> str:
        """Generate unique device ID"""
        import platform
        
        # Use hostname + MAC address
        hostname = platform.node()
        try:
            import uuid
            mac = ':'.join(['{:02x}'.format((uuid.getnode() >> elements) & 0xff)
                           for elements in range(0,2*6,2)][::-1])
        except:
            mac = "unknown"
        
        device_str = f"{hostname}_{mac}"
        return hashlib.md5(device_str.encode()).hexdigest()[:12]
    
    def _load_or_create_key(self) -> bytes:
        """Load or create encryption key"""
        key_file = Config.DATA_DIR / "sync_key.key"
        
        if key_file.exists():
            with open(key_file, 'rb') as f:
                return f.read()
        else:
            key = Fernet.generate_key()
            with open(key_file, 'wb') as f:
                f.write(key)
            logger.info("Created new encryption key for device sync")
            return key
    
    def start(self):
        """Start device sync system"""
        if self.is_running:
            return
        
        self.is_running = True
        
        # Start discovery
        self.discovery_thread = threading.Thread(
            target=self._discovery_loop,
            daemon=True
        )
        self.discovery_thread.start()
        
        # Start server
        self.server_thread = threading.Thread(
            target=self._start_server,
            daemon=True
        )
        self.server_thread.start()
        
        logger.info("Device sync system started")
    
    def stop(self):
        """Stop device sync system"""
        self.is_running = False
        if self.server_socket:
            self.server_socket.close()
        logger.info("Device sync system stopped")
    
    def _discovery_loop(self):
        """Periodic device discovery"""
        while self.is_running:
            try:
                self._discover_devices()
                time.sleep(Config.DEVICE_DISCOVERY_INTERVAL)
            except Exception as e:
                logger.error(f"Discovery error: {e}")
                time.sleep(5)
    
    def _discover_devices(self):
        """Discover other devices on network"""
        # Send broadcast message
        message = {
            'type': 'discovery',
            'device_id': self.current_device_id,
            'timestamp': datetime.now().isoformat()
        }
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            sock.settimeout(2)
            
            # Broadcast
            encrypted = self.cipher.encrypt(json.dumps(message).encode())
            sock.sendto(encrypted, ('<broadcast>', Config.SYNC_PORT))
            
            # Listen for responses
            start_time = time.time()
            while time.time() - start_time < 2:
                try:
                    data, addr = sock.recvfrom(4096)
                    decrypted = self.cipher.decrypt(data)
                    response = json.loads(decrypted.decode())
                    
                    if response.get('type') == 'discovery_response':
                        self._handle_device_found(response, addr[0])
                
                except socket.timeout:
                    break
                except Exception as e:
                    logger.debug(f"Discovery response error: {e}")
            
            sock.close()
            
        except Exception as e:
            logger.error(f"Device discovery error: {e}")
    
    def _handle_device_found(self, data: Dict, ip: str):
        """Handle discovered device"""
        device_id = data.get('device_id')
        if device_id and device_id != self.current_device_id:
            
            device = Device(
                device_id=device_id,
                name=data.get('name', 'Unknown Device'),
                ip=ip,
                device_type=data.get('type', 'unknown'),
                last_seen=datetime.now()
            )
            
            self.devices[device_id] = device
            logger.info(f"Discovered device: {device.name} ({ip})")
    
    def _start_server(self):
        """Start server to receive sync requests"""
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((Config.LISTEN_ADDRESS, Config.SYNC_PORT))
            self.server_socket.listen(5)
            
            logger.info(f"Sync server listening on port {Config.SYNC_PORT}")
            
            while self.is_running:
                try:
                    self.server_socket.settimeout(1)
                    client, addr = self.server_socket.accept()
                    
                    # Handle in separate thread
                    threading.Thread(
                        target=self._handle_client,
                        args=(client, addr),
                        daemon=True
                    ).start()
                
                except socket.timeout:
                    continue
                except Exception as e:
                    if self.is_running:
                        logger.error(f"Server accept error: {e}")
        
        except Exception as e:
            logger.error(f"Server start error: {e}")
    
    def _handle_client(self, client: socket.socket, addr):
        """Handle client connection"""
        try:
            # Receive data
            data = b''
            while True:
                chunk = client.recv(4096)
                if not chunk:
                    break
                data += chunk
                if len(chunk) < 4096:
                    break
            
            # Decrypt and parse
            decrypted = self.cipher.decrypt(data)
            message = json.loads(decrypted.decode())
            
            # Handle different message types
            msg_type = message.get('type')
            
            if msg_type == 'sync_request':
                response = self._handle_sync_request(message)
            elif msg_type == 'state_update':
                response = self._handle_state_update(message)
            elif msg_type == 'context_switch':
                response = self._handle_context_switch(message)
            else:
                response = {'status': 'unknown_type'}
            
            # Send response
            encrypted_response = self.cipher.encrypt(json.dumps(response).encode())
            client.sendall(encrypted_response)
        
        except Exception as e:
            logger.error(f"Client handler error: {e}")
        
        finally:
            client.close()
    
    def _handle_sync_request(self, message: Dict) -> Dict:
        """Handle sync request from another device"""
        return {
            'status': 'success',
            'state': self.current_state,
            'device_id': self.current_device_id
        }
    
    def _handle_state_update(self, message: Dict) -> Dict:
        """Handle state update from another device"""
        new_state = message.get('state', {})
        self.current_state.update(new_state)
        
        logger.info("State synchronized from remote device")
        
        return {'status': 'success'}
    
    def _handle_context_switch(self, message: Dict) -> Dict:
        """Handle context switch request"""
        logger.info("Context switch requested")
        
        # This would trigger the AI to resume on this device
        return {
            'status': 'success',
            'context': self.current_state
        }
    
    def sync_to_device(self, device_id: str) -> bool:
        """Sync current state to another device"""
        if device_id not in self.devices:
            return False
        
        device = self.devices[device_id]
        
        try:
            # Connect to device
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            sock.connect((device.ip, Config.SYNC_PORT))
            
            # Send state
            message = {
                'type': 'state_update',
                'device_id': self.current_device_id,
                'state': self.current_state,
                'timestamp': datetime.now().isoformat()
            }
            
            encrypted = self.cipher.encrypt(json.dumps(message).encode())
            sock.sendall(encrypted)
            
            # Receive response
            response_data = sock.recv(4096)
            decrypted = self.cipher.decrypt(response_data)
            response = json.loads(decrypted.decode())
            
            sock.close()
            
            return response.get('status') == 'success'
        
        except Exception as e:
            logger.error(f"Sync to device error: {e}")
            return False
    
    def request_context_switch(self, device_id: str) -> Optional[Dict]:
        """Request to switch context to this device from another"""
        if device_id not in self.devices:
            return None
        
        device = self.devices[device_id]
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            sock.connect((device.ip, Config.SYNC_PORT))
            
            message = {
                'type': 'context_switch',
                'device_id': self.current_device_id,
                'timestamp': datetime.now().isoformat()
            }
            
            encrypted = self.cipher.encrypt(json.dumps(message).encode())
            sock.sendall(encrypted)
            
            response_data = sock.recv(4096)
            decrypted = self.cipher.decrypt(response_data)
            response = json.loads(decrypted.decode())
            
            sock.close()
            
            if response.get('status') == 'success':
                # Update our context
                self.current_state = response.get('context', {})
                return self.current_state
            
            return None
        
        except Exception as e:
            logger.error(f"Context switch error: {e}")
            return None
    
    def update_state(self, **kwargs):
        """Update current state"""
        self.current_state.update(kwargs)
    
    def get_available_devices(self) -> List[Dict]:
        """Get list of available devices"""
        # Clean up old devices
        now = datetime.now()
        timeout = 60  # seconds
        
        to_remove = []
        for device_id, device in self.devices.items():
            if (now - device.last_seen).total_seconds() > timeout:
                to_remove.append(device_id)
        
        for device_id in to_remove:
            del self.devices[device_id]
        
        return [device.to_dict() for device in self.devices.values()]
    
    def authorize_device(self, device_id: str) -> bool:
        """Authorize device for sync (would show user prompt)"""
        # In real implementation, this would show a UI prompt
        # For now, auto-approve
        if device_id in self.devices:
            self.devices[device_id].is_active = True
            logger.info(f"Device {device_id} authorized")
            return True
        return False

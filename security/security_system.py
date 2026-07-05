"""
SECURITY SYSTEM - Network scanning, intrusion detection, vulnerability analysis
Complete cybersecurity toolkit
"""

import socket
import struct
import threading
import time
from datetime import datetime
from typing import List, Dict, Optional, Set
import logging
import json
import subprocess
import re

from scapy.all import ARP, Ether, srp, sniff, IP, TCP, UDP, ICMP, conf
import nmap

from config import Config

logger = logging.getLogger(__name__)

class SecuritySystem:
    def __init__(self):
        self.scanner = nmap.PortScanner()
        self.discovered_devices = {}
        self.active_connections = {}
        self.intrusion_events = []
        self.packet_capture_active = False
        self.monitored_ports = set()
        self.whitelist_ips = set()
        self.blacklist_ips = set()
        
    def scan_network(self, network_range: str = None) -> List[Dict]:
        """
        Scan local network for devices
        Returns list of discovered devices with details
        """
        if not network_range:
            network_range = Config.NETWORK_SCAN_RANGE
        
        logger.info(f"Scanning network: {network_range}")
        
        # ARP scan for live hosts
        arp = ARP(pdst=network_range)
        ether = Ether(dst="ff:ff:ff:ff:ff:ff")
        packet = ether/arp
        
        result = srp(packet, timeout=3, verbose=0)[0]
        
        devices = []
        for sent, received in result:
            device = {
                'ip': received.psrc,
                'mac': received.hwsrc,
                'timestamp': datetime.now().isoformat(),
                'vendor': self._get_vendor(received.hwsrc),
                'hostname': self._get_hostname(received.psrc)
            }
            devices.append(device)
            self.discovered_devices[received.psrc] = device
        
        logger.info(f"Found {len(devices)} devices")
        return devices
    
    def port_scan(
        self,
        target: str,
        ports: str = "1-1000",
        scan_type: str = "SYN"
    ) -> Dict:
        """
        Scan ports on target host
        scan_type: SYN, TCP, UDP, COMPREHENSIVE
        """
        logger.info(f"Port scanning {target} ({ports})")
        
        scan_args = {
            'SYN': '-sS',
            'TCP': '-sT',
            'UDP': '-sU',
            'COMPREHENSIVE': '-sS -sV -O -A'
        }
        
        arguments = scan_args.get(scan_type, '-sS')
        
        try:
            self.scanner.scan(target, ports, arguments=arguments, sudo=True)
            
            if target not in self.scanner.all_hosts():
                return {'error': 'Host not found'}
            
            result = {
                'ip': target,
                'hostname': self.scanner[target].hostname(),
                'state': self.scanner[target].state(),
                'protocols': {},
                'os': None,
                'scan_time': datetime.now().isoformat()
            }
            
            # Extract protocol information
            for proto in self.scanner[target].all_protocols():
                ports_info = {}
                lport = self.scanner[target][proto].keys()
                
                for port in lport:
                    port_data = self.scanner[target][proto][port]
                    ports_info[port] = {
                        'state': port_data['state'],
                        'name': port_data.get('name', ''),
                        'product': port_data.get('product', ''),
                        'version': port_data.get('version', ''),
                        'extrainfo': port_data.get('extrainfo', '')
                    }
                
                result['protocols'][proto] = ports_info
            
            # OS detection if available
            if 'osmatch' in self.scanner[target]:
                os_matches = self.scanner[target]['osmatch']
                if os_matches:
                    result['os'] = os_matches[0]['name']
            
            return result
            
        except Exception as e:
            logger.error(f"Port scan error: {e}")
            return {'error': str(e)}
    
    def deep_scan(self, target: str) -> Dict:
        """
        Comprehensive vulnerability scan
        """
        logger.info(f"Deep scanning {target}")
        
        results = {
            'target': target,
            'timestamp': datetime.now().isoformat(),
            'port_scan': None,
            'service_detection': None,
            'os_detection': None,
            'vulnerabilities': [],
            'ssl_info': None
        }
        
        # Comprehensive port scan
        results['port_scan'] = self.port_scan(
            target,
            ports="1-65535",
            scan_type="COMPREHENSIVE"
        )
        
        # Check for common vulnerabilities
        open_ports = []
        if 'protocols' in results['port_scan']:
            for proto, ports in results['port_scan']['protocols'].items():
                for port, info in ports.items():
                    if info['state'] == 'open':
                        open_ports.append({
                            'port': port,
                            'service': info['name'],
                            'version': info.get('version', '')
                        })
        
        # Check for known vulnerable services
        for port_info in open_ports:
            vulns = self._check_service_vulnerabilities(port_info)
            results['vulnerabilities'].extend(vulns)
        
        # SSL/TLS analysis if HTTPS is open
        if any(p['port'] == 443 for p in open_ports):
            results['ssl_info'] = self._analyze_ssl(target)
        
        return results
    
    def _check_service_vulnerabilities(self, service: Dict) -> List[Dict]:
        """Check for known vulnerabilities in service"""
        vulnerabilities = []
        
        # Common vulnerable configurations
        vuln_db = {
            'ftp': {
                'anonymous': 'Anonymous FTP access may be enabled',
                'vsftpd 2.3.4': 'CVE-2011-2523: Backdoor vulnerability'
            },
            'ssh': {
                'OpenSSH 7.2': 'Multiple vulnerabilities in older versions'
            },
            'telnet': {
                'any': 'Telnet is insecure, use SSH instead'
            },
            'mysql': {
                'any': 'Check for default credentials and public exposure'
            },
            'rdp': {
                'any': 'CVE-2019-0708: BlueKeep vulnerability possible'
            }
        }
        
        service_name = service['service'].lower()
        version = service['version'].lower()
        
        if service_name in vuln_db:
            for vuln_version, description in vuln_db[service_name].items():
                if vuln_version == 'any' or vuln_version in version:
                    vulnerabilities.append({
                        'port': service['port'],
                        'service': service_name,
                        'severity': 'high',
                        'description': description
                    })
        
        return vulnerabilities
    
    def _analyze_ssl(self, target: str) -> Dict:
        """Analyze SSL/TLS configuration"""
        try:
            import ssl
            import socket
            
            context = ssl.create_default_context()
            with socket.create_connection((target, 443), timeout=5) as sock:
                with context.wrap_socket(sock, server_hostname=target) as ssock:
                    cert = ssock.getpeercert()
                    
                    return {
                        'version': ssock.version(),
                        'cipher': ssock.cipher(),
                        'cert_subject': dict(x[0] for x in cert['subject']),
                        'cert_issuer': dict(x[0] for x in cert['issuer']),
                        'valid_from': cert['notBefore'],
                        'valid_until': cert['notAfter']
                    }
        except Exception as e:
            logger.error(f"SSL analysis error: {e}")
            return {'error': str(e)}
    
    def start_intrusion_detection(self, interface: str = None):
        """Start monitoring for intrusion attempts"""
        if self.packet_capture_active:
            logger.warning("Packet capture already active")
            return
        
        self.packet_capture_active = True
        
        def packet_callback(packet):
            if not self.packet_capture_active:
                return
            
            self._analyze_packet(packet)
        
        # Start sniffing in separate thread
        threading.Thread(
            target=lambda: sniff(
                iface=interface,
                prn=packet_callback,
                store=False,
                stop_filter=lambda _: not self.packet_capture_active
            ),
            daemon=True
        ).start()
        
        logger.info("Intrusion detection started")
    
    def stop_intrusion_detection(self):
        """Stop intrusion detection"""
        self.packet_capture_active = False
        logger.info("Intrusion detection stopped")
    
    def _analyze_packet(self, packet):
        """Analyze packet for suspicious activity"""
        if IP in packet:
            src_ip = packet[IP].src
            dst_ip = packet[IP].dst
            
            # Check blacklist
            if src_ip in self.blacklist_ips:
                self._log_intrusion('blacklist', src_ip, packet)
                return
            
            # Port scan detection
            if TCP in packet:
                flags = packet[TCP].flags
                
                # SYN scan detection
                if flags == 'S':
                    key = f"{src_ip}_syn_scan"
                    if key not in self.active_connections:
                        self.active_connections[key] = {'count': 0, 'time': time.time()}
                    
                    self.active_connections[key]['count'] += 1
                    
                    # If more than 20 SYN packets in 10 seconds
                    if (self.active_connections[key]['count'] > 20 and
                        time.time() - self.active_connections[key]['time'] < 10):
                        self._log_intrusion('port_scan', src_ip, packet)
                
                # Check for suspicious ports
                dst_port = packet[TCP].dport
                if dst_port in [23, 3389, 445, 139]:  # Telnet, RDP, SMB
                    if src_ip not in self.whitelist_ips:
                        self._log_intrusion('suspicious_port', src_ip, packet)
    
    def _log_intrusion(self, event_type: str, src_ip: str, packet):
        """Log intrusion event"""
        event = {
            'type': event_type,
            'source_ip': src_ip,
            'timestamp': datetime.now().isoformat(),
            'packet_summary': packet.summary()
        }
        
        self.intrusion_events.append(event)
        logger.warning(f"INTRUSION DETECTED: {event_type} from {src_ip}")
        
        # Keep only last 1000 events
        if len(self.intrusion_events) > 1000:
            self.intrusion_events = self.intrusion_events[-1000:]
    
    def get_intrusion_events(self, limit: int = 50) -> List[Dict]:
        """Get recent intrusion events"""
        return self.intrusion_events[-limit:]
    
    def add_to_whitelist(self, ip: str):
        """Add IP to whitelist"""
        self.whitelist_ips.add(ip)
        logger.info(f"Added {ip} to whitelist")
    
    def add_to_blacklist(self, ip: str):
        """Add IP to blacklist"""
        self.blacklist_ips.add(ip)
        logger.info(f"Added {ip} to blacklist")
    
    def create_network_map(self, devices: List[Dict] = None) -> Dict:
        """Create 3D network topology map data"""
        if not devices:
            devices = list(self.discovered_devices.values())
        
        # Create graph structure
        nodes = []
        edges = []
        
        # Add gateway as central node
        gateway = self._get_gateway_ip()
        nodes.append({
            'id': gateway,
            'label': 'Gateway',
            'type': 'gateway',
            'x': 0,
            'y': 0,
            'z': 0
        })
        
        # Add discovered devices
        import math
        radius = 5
        for i, device in enumerate(devices):
            angle = (2 * math.pi * i) / len(devices)
            x = radius * math.cos(angle)
            y = radius * math.sin(angle)
            z = (i % 3) - 1  # Distribute in 3 layers
            
            nodes.append({
                'id': device['ip'],
                'label': device.get('hostname', device['ip']),
                'type': 'device',
                'mac': device['mac'],
                'vendor': device.get('vendor', 'Unknown'),
                'x': x,
                'y': y,
                'z': z
            })
            
            # Add edge to gateway
            edges.append({
                'source': gateway,
                'target': device['ip']
            })
        
        return {
            'nodes': nodes,
            'edges': edges,
            'metadata': {
                'total_devices': len(devices),
                'scan_time': datetime.now().isoformat()
            }
        }
    
    def _get_gateway_ip(self) -> str:
        """Get default gateway IP"""
        try:
            if sys.platform == 'win32':
                output = subprocess.check_output('ipconfig', shell=True).decode()
                match = re.search(r'Default Gateway[.\s]+:\s+(\d+\.\d+\.\d+\.\d+)', output)
                if match:
                    return match.group(1)
            else:
                output = subprocess.check_output(['ip', 'route']).decode()
                match = re.search(r'default via (\d+\.\d+\.\d+\.\d+)', output)
                if match:
                    return match.group(1)
        except:
            pass
        
        return "192.168.1.1"
    
    def _get_hostname(self, ip: str) -> str:
        """Resolve hostname from IP"""
        try:
            return socket.gethostbyaddr(ip)[0]
        except:
            return ""
    
    def _get_vendor(self, mac: str) -> str:
        """Get device vendor from MAC address"""
        # Simplified vendor lookup
        vendors = {
            '00:50:56': 'VMware',
            '08:00:27': 'VirtualBox',
            '52:54:00': 'QEMU',
            'dc:a6:32': 'Raspberry Pi',
            'b8:27:eb': 'Raspberry Pi',
            '00:0c:29': 'VMware',
            '00:1b:63': 'Apple',
            '00:23:6c': 'Apple'
        }
        
        prefix = mac[:8].lower()
        return vendors.get(prefix, 'Unknown')
    
    def check_firewall_status(self) -> Dict:
        """Check Windows Firewall status"""
        try:
            output = subprocess.check_output(
                'netsh advfirewall show allprofiles state',
                shell=True
            ).decode()
            
            return {
                'domain': 'ON' if 'Domain Profile' in output and 'ON' in output else 'OFF',
                'private': 'ON' if 'Private Profile' in output and 'ON' in output else 'OFF',
                'public': 'ON' if 'Public Profile' in output and 'ON' in output else 'OFF'
            }
        except:
            return {'error': 'Could not check firewall status'}
    
    def get_active_connections(self) -> List[Dict]:
        """Get all active network connections"""
        try:
            import psutil
            connections = []
            
            for conn in psutil.net_connections(kind='inet'):
                if conn.status == 'ESTABLISHED':
                    connections.append({
                        'local_addr': f"{conn.laddr.ip}:{conn.laddr.port}",
                        'remote_addr': f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else "N/A",
                        'status': conn.status,
                        'pid': conn.pid
                    })
            
            return connections
        except Exception as e:
            logger.error(f"Error getting connections: {e}")
            return []

"""
AUTOMATION SYSTEM - System-level control and automation
Execute commands, control applications, manage files
"""

import subprocess
import os
import shutil
import psutil
import win32gui
import win32con
import win32process
import win32api
import pyautogui
import time
from typing import List, Dict, Optional
import logging
from pathlib import Path

from config import Config

logger = logging.getLogger(__name__)

class AutomationSystem:
    def __init__(self):
        # Safety - prevent accidental system damage
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = Config.MOUSE_MOVE_DELAY
    
    def execute_command(
        self,
        command: str,
        shell: bool = True,
        timeout: int = 30
    ) -> Dict:
        """Execute system command"""
        try:
            logger.info(f"Executing command: {command}")
            
            result = subprocess.run(
                command,
                shell=shell,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            return {
                'success': result.returncode == 0,
                'returncode': result.returncode,
                'stdout': result.stdout,
                'stderr': result.stderr
            }
        
        except subprocess.TimeoutExpired:
            logger.error(f"Command timeout: {command}")
            return {'success': False, 'error': 'Timeout'}
        
        except Exception as e:
            logger.error(f"Command error: {e}")
            return {'success': False, 'error': str(e)}
    
    def get_running_processes(self) -> List[Dict]:
        """Get list of running processes"""
        processes = []
        
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
            try:
                processes.append({
                    'pid': proc.info['pid'],
                    'name': proc.info['name'],
                    'cpu': proc.info['cpu_percent'],
                    'memory': proc.info['memory_percent']
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        
        return processes
    
    def kill_process(self, pid: int = None, name: str = None) -> bool:
        """Kill process by PID or name"""
        try:
            if pid:
                proc = psutil.Process(pid)
                proc.terminate()
                proc.wait(timeout=5)
                logger.info(f"Killed process PID {pid}")
                return True
            
            elif name:
                killed = 0
                for proc in psutil.process_iter(['name']):
                    if proc.info['name'] == name:
                        proc.terminate()
                        killed += 1
                logger.info(f"Killed {killed} processes named '{name}'")
                return killed > 0
        
        except Exception as e:
            logger.error(f"Kill process error: {e}")
            return False
    
    def get_system_info(self) -> Dict:
        """Get system information"""
        cpu_freq = psutil.cpu_freq()
        mem = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        return {
            'cpu': {
                'count': psutil.cpu_count(),
                'usage': psutil.cpu_percent(interval=1),
                'frequency': cpu_freq.current if cpu_freq else None
            },
            'memory': {
                'total_gb': mem.total / (1024**3),
                'available_gb': mem.available / (1024**3),
                'used_percent': mem.percent
            },
            'disk': {
                'total_gb': disk.total / (1024**3),
                'free_gb': disk.free / (1024**3),
                'used_percent': disk.percent
            },
            'network': self._get_network_stats()
        }
    
    def _get_network_stats(self) -> Dict:
        """Get network statistics"""
        net_io = psutil.net_io_counters()
        
        return {
            'bytes_sent': net_io.bytes_sent,
            'bytes_recv': net_io.bytes_recv,
            'packets_sent': net_io.packets_sent,
            'packets_recv': net_io.packets_recv
        }
    
    def get_active_window(self) -> Dict:
        """Get information about active window"""
        try:
            hwnd = win32gui.GetForegroundWindow()
            title = win32gui.GetWindowText(hwnd)
            
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            process = psutil.Process(pid)
            
            return {
                'title': title,
                'process_name': process.name(),
                'pid': pid
            }
        
        except Exception as e:
            logger.error(f"Active window error: {e}")
            return {}
    
    def focus_window(self, title_contains: str) -> bool:
        """Focus window by title"""
        def callback(hwnd, windows):
            if win32gui.IsWindowVisible(hwnd):
                window_title = win32gui.GetWindowText(hwnd)
                if title_contains.lower() in window_title.lower():
                    windows.append(hwnd)
            return True
        
        windows = []
        win32gui.EnumWindows(callback, windows)
        
        if windows:
            hwnd = windows[0]
            win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
            win32gui.SetForegroundWindow(hwnd)
            logger.info(f"Focused window: {title_contains}")
            return True
        
        return False
    
    def type_text(self, text: str, interval: float = None):
        """Type text using keyboard automation"""
        interval = interval or Config.KEYBOARD_TYPE_DELAY
        pyautogui.write(text, interval=interval)
    
    def press_key(self, key: str):
        """Press a keyboard key"""
        pyautogui.press(key)
    
    def hotkey(self, *keys):
        """Press hotkey combination"""
        pyautogui.hotkey(*keys)
    
    def click_at(self, x: int, y: int, button: str = 'left'):
        """Click at screen coordinates"""
        pyautogui.click(x, y, button=button)
    
    def move_mouse(self, x: int, y: int, duration: float = 0.5):
        """Move mouse to coordinates"""
        pyautogui.moveTo(x, y, duration=duration)
    
    def take_screenshot(self, filename: str = None) -> str:
        """Take screenshot"""
        if not filename:
            filename = f"screenshot_{int(time.time())}.png"
        
        filepath = Config.CACHE_DIR / filename
        screenshot = pyautogui.screenshot()
        screenshot.save(str(filepath))
        
        logger.info(f"Screenshot saved: {filepath}")
        return str(filepath)
    
    def read_file(self, filepath: str) -> Optional[str]:
        """Read file contents"""
        try:
            path = Path(filepath)
            if path.exists():
                return path.read_text()
        except Exception as e:
            logger.error(f"Read file error: {e}")
        return None
    
    def write_file(self, filepath: str, content: str) -> bool:
        """Write content to file"""
        try:
            path = Path(filepath)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
            logger.info(f"File written: {filepath}")
            return True
        except Exception as e:
            logger.error(f"Write file error: {e}")
            return False
    
    def list_files(self, directory: str, pattern: str = "*") -> List[str]:
        """List files in directory"""
        try:
            path = Path(directory)
            if path.exists() and path.is_dir():
                return [str(f) for f in path.glob(pattern)]
        except Exception as e:
            logger.error(f"List files error: {e}")
        return []
    
    def copy_file(self, src: str, dst: str) -> bool:
        """Copy file"""
        try:
            shutil.copy2(src, dst)
            logger.info(f"Copied: {src} -> {dst}")
            return True
        except Exception as e:
            logger.error(f"Copy error: {e}")
            return False
    
    def delete_file(self, filepath: str) -> bool:
        """Delete file (with confirmation check)"""
        if not Config.ALLOW_FILE_DELETE:
            logger.warning("File deletion disabled in config")
            return False
        
        try:
            path = Path(filepath)
            if path.exists():
                if path.is_file():
                    path.unlink()
                elif path.is_dir():
                    shutil.rmtree(path)
                logger.info(f"Deleted: {filepath}")
                return True
        except Exception as e:
            logger.error(f"Delete error: {e}")
        return False
    
    def open_application(self, app_name: str) -> bool:
        """Open application"""
        try:
            if app_name.lower() in ['notepad', 'calculator', 'cmd']:
                subprocess.Popen(app_name)
            else:
                subprocess.Popen(app_name, shell=True)
            
            logger.info(f"Opened application: {app_name}")
            return True
        
        except Exception as e:
            logger.error(f"Open app error: {e}")
            return False
    
    def get_clipboard(self) -> str:
        """Get clipboard content"""
        try:
            import win32clipboard
            win32clipboard.OpenClipboard()
            data = win32clipboard.GetClipboardData()
            win32clipboard.CloseClipboard()
            return data
        except:
            return ""
    
    def set_clipboard(self, text: str) -> bool:
        """Set clipboard content"""
        try:
            import win32clipboard
            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardText(text)
            win32clipboard.CloseClipboard()
            return True
        except Exception as e:
            logger.error(f"Clipboard error: {e}")
            return False
    
    def monitor_file_changes(
        self,
        directory: str,
        callback: callable,
        duration: int = 60
    ):
        """Monitor directory for file changes"""
        from watchdog.observers import Observer
        from watchdog.events import FileSystemEventHandler
        
        class Handler(FileSystemEventHandler):
            def on_modified(self, event):
                if not event.is_directory:
                    callback('modified', event.src_path)
            
            def on_created(self, event):
                if not event.is_directory:
                    callback('created', event.src_path)
            
            def on_deleted(self, event):
                if not event.is_directory:
                    callback('deleted', event.src_path)
        
        observer = Observer()
        observer.schedule(Handler(), directory, recursive=True)
        observer.start()
        
        try:
            time.sleep(duration)
        finally:
            observer.stop()
            observer.join()

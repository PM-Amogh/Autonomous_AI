"""
TASK SCHEDULER - Automated background tasks
Runs periodic scans, backups, updates without user intervention
"""

import schedule
import time
import threading
import logging
from datetime import datetime
from typing import Callable, Dict, List
from config import Config

logger = logging.getLogger(__name__)

class TaskScheduler:
    def __init__(self, ai_system):
        self.ai = ai_system
        self.is_running = False
        self.scheduler_thread = None
        self.scheduled_tasks = []
    
    def start(self):
        """Start the task scheduler"""
        if self.is_running:
            return
        
        self.is_running = True
        
        # Schedule default tasks
        self._schedule_default_tasks()
        
        # Start scheduler thread
        self.scheduler_thread = threading.Thread(
            target=self._run_scheduler,
            daemon=True
        )
        self.scheduler_thread.start()
        
        logger.info("Task scheduler started")
    
    def stop(self):
        """Stop the task scheduler"""
        self.is_running = False
        schedule.clear()
        logger.info("Task scheduler stopped")
    
    def _schedule_default_tasks(self):
        """Schedule default automated tasks"""
        
        # Network security scan every hour
        schedule.every(1).hours.do(self._task_security_scan)
        
        # Check for pending tasks every 15 minutes
        schedule.every(15).minutes.do(self._task_check_pending_tasks)
        
        # GitHub sync every 30 minutes (if configured)
        if Config.GITHUB_SCAN_INTERVAL:
            schedule.every(Config.GITHUB_SCAN_INTERVAL).seconds.do(
                self._task_github_sync
            )
        
        # System health check every 5 minutes
        schedule.every(5).minutes.do(self._task_system_health)
        
        # Memory cleanup daily at 3 AM
        schedule.every().day.at("03:00").do(self._task_memory_cleanup)
        
        # Device discovery every 30 seconds
        schedule.every(30).seconds.do(self._task_device_discovery)
        
        # Agent queue check every 10 seconds
        schedule.every(10).seconds.do(self._task_agent_queue_check)
        
        logger.info("Default tasks scheduled")
    
    def _run_scheduler(self):
        """Main scheduler loop"""
        while self.is_running:
            try:
                schedule.run_pending()
                time.sleep(1)
            except Exception as e:
                logger.error(f"Scheduler error: {e}")
                time.sleep(5)
    
    def _task_security_scan(self):
        """Automated security scan"""
        try:
            logger.info("Running scheduled security scan...")
            
            devices = self.ai.security.scan_network()
            
            # Check for new devices
            known_ips = set(self.ai.security.discovered_devices.keys())
            current_ips = set(d['ip'] for d in devices)
            new_devices = current_ips - known_ips
            
            if new_devices:
                message = f"Security Alert: {len(new_devices)} new device(s) detected on network"
                logger.warning(message)
                
                # Store as a fact
                self.ai.memory.store_fact(
                    fact=message,
                    category="security",
                    source="automated_scan"
                )
        
        except Exception as e:
            logger.error(f"Security scan error: {e}")
    
    def _task_check_pending_tasks(self):
        """Check and work on pending tasks"""
        try:
            tasks = self.ai.memory.get_pending_tasks()
            
            if not tasks:
                return
            
            logger.info(f"Found {len(tasks)} pending tasks")
            
            # Auto-deploy agents for high priority tasks
            for task in tasks:
                if task['priority'] >= 8:  # High priority
                    logger.info(f"Auto-deploying agent for: {task['description']}")
                    
                    agent_id = self.ai.agents.deploy_agent(
                        task=task['description'],
                        agent_type='executor'
                    )
                    
                    # Link agent to task
                    self.ai.memory.update_task(
                        task['id'],
                        status='in_progress'
                    )
        
        except Exception as e:
            logger.error(f"Task check error: {e}")
    
    def _task_github_sync(self):
        """Sync GitHub repositories"""
        try:
            # Get recent projects
            projects = self.ai.memory.get_recent_projects(5)
            
            for project in projects:
                path = project.get('path')
                if path:
                    # Check git status
                    status = self.ai.projects.get_git_status(path)
                    
                    if not status.get('clean'):
                        logger.info(f"Project {project['name']} has uncommitted changes")
                        
                        # Auto-commit if enabled
                        if Config.GITHUB_AUTO_COMMIT:
                            self.ai.projects.commit_changes(
                                path,
                                message=f"Auto-commit: {datetime.now().isoformat()}"
                            )
        
        except Exception as e:
            logger.error(f"GitHub sync error: {e}")
    
    def _task_system_health(self):
        """Monitor system health"""
        try:
            info = self.ai.automation.get_system_info()
            
            # Check for resource issues
            if info['cpu']['usage'] > 90:
                logger.warning(f"High CPU usage: {info['cpu']['usage']}%")
            
            if info['memory']['used_percent'] > 90:
                logger.warning(f"High memory usage: {info['memory']['used_percent']}%")
            
            if info['disk']['used_percent'] > 90:
                logger.warning(f"Low disk space: {info['disk']['used_percent']}% used")
        
        except Exception as e:
            logger.error(f"Health check error: {e}")
    
    def _task_memory_cleanup(self):
        """Clean up old data"""
        try:
            logger.info("Running memory cleanup...")
            
            # Clean up old agents
            self.ai.agents.cleanup_completed(max_age_hours=24)
            
            # Clean up old cache files
            import shutil
            cache_size = sum(
                f.stat().st_size
                for f in Config.CACHE_DIR.rglob('*')
                if f.is_file()
            ) / (1024 * 1024)  # MB
            
            if cache_size > 1000:  # More than 1GB
                logger.info(f"Clearing cache ({cache_size:.0f}MB)...")
                shutil.rmtree(Config.CACHE_DIR)
                Config.CACHE_DIR.mkdir()
            
            logger.info("Memory cleanup complete")
        
        except Exception as e:
            logger.error(f"Cleanup error: {e}")
    
    def _task_device_discovery(self):
        """Discover new devices"""
        try:
            # This is already running in device_sync, just log
            devices = self.ai.device_sync.get_available_devices()
            
            if devices:
                logger.debug(f"Active devices: {len(devices)}")
        
        except Exception as e:
            logger.error(f"Device discovery error: {e}")
    
    def _task_agent_queue_check(self):
        """Check agent queue"""
        try:
            self.ai.agents.check_queue()
        except Exception as e:
            logger.error(f"Agent queue error: {e}")
    
    def add_custom_task(
        self,
        interval: str,
        task_func: Callable,
        name: str = None
    ):
        """
        Add custom scheduled task
        interval: "5 minutes", "1 hour", "daily at 09:00"
        """
        try:
            if "minute" in interval:
                minutes = int(interval.split()[0])
                schedule.every(minutes).minutes.do(task_func)
            
            elif "hour" in interval:
                hours = int(interval.split()[0])
                schedule.every(hours).hours.do(task_func)
            
            elif "daily at" in interval:
                time_str = interval.split("at")[1].strip()
                schedule.every().day.at(time_str).do(task_func)
            
            self.scheduled_tasks.append({
                'name': name or task_func.__name__,
                'interval': interval,
                'function': task_func
            })
            
            logger.info(f"Custom task scheduled: {name or task_func.__name__}")
        
        except Exception as e:
            logger.error(f"Add task error: {e}")
    
    def get_scheduled_tasks(self) -> List[Dict]:
        """Get list of scheduled tasks"""
        return self.scheduled_tasks

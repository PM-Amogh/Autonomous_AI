"""
LOGGING SYSTEM - Enhanced logging with diagnostics
Detailed logging, error tracking, and system diagnostics
"""

import logging
import sys
from pathlib import Path
from datetime import datetime
import json
import traceback
from typing import Dict, List
from config import Config

class ColoredFormatter(logging.Formatter):
    """Colored console output for better readability"""
    
    COLORS = {
        'DEBUG': '\033[36m',      # Cyan
        'INFO': '\033[32m',       # Green
        'WARNING': '\033[33m',    # Yellow
        'ERROR': '\033[31m',      # Red
        'CRITICAL': '\033[35m',   # Magenta
        'RESET': '\033[0m'
    }
    
    def format(self, record):
        log_color = self.COLORS.get(record.levelname, self.COLORS['RESET'])
        reset = self.COLORS['RESET']
        
        record.levelname = f"{log_color}{record.levelname}{reset}"
        return super().format(record)

class DiagnosticsLogger:
    """Enhanced logging with diagnostics"""
    
    def __init__(self):
        self.error_log = []
        self.performance_log = []
        self.setup_logging()
    
    def setup_logging(self):
        """Setup comprehensive logging"""
        
        # Create logs directory
        Config.LOGS_DIR.mkdir(parents=True, exist_ok=True)
        
        # Root logger
        root_logger = logging.getLogger()
        root_logger.setLevel(getattr(logging, Config.LOG_LEVEL))
        
        # Clear existing handlers
        root_logger.handlers.clear()
        
        # Console handler with colors
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_formatter = ColoredFormatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        console_handler.setFormatter(console_formatter)
        root_logger.addHandler(console_handler)
        
        # File handler for all logs
        file_handler = logging.FileHandler(
            Config.LOGS_DIR / 'ai_system.log',
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(file_formatter)
        root_logger.addHandler(file_handler)
        
        # Error-only log file
        error_handler = logging.FileHandler(
            Config.LOGS_DIR / 'errors.log',
            encoding='utf-8'
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(file_formatter)
        root_logger.addHandler(error_handler)
        
        # Performance log
        perf_handler = logging.FileHandler(
            Config.LOGS_DIR / 'performance.log',
            encoding='utf-8'
        )
        perf_handler.setLevel(logging.DEBUG)
        perf_handler.setFormatter(file_formatter)
        
        # Create performance logger
        perf_logger = logging.getLogger('performance')
        perf_logger.addHandler(perf_handler)
        perf_logger.setLevel(logging.DEBUG)
        
        logging.info("Logging system initialized")
    
    def log_error(
        self,
        error: Exception,
        context: Dict = None,
        module: str = None
    ):
        """Log error with full context"""
        
        error_info = {
            'timestamp': datetime.now().isoformat(),
            'module': module or 'unknown',
            'error_type': type(error).__name__,
            'error_message': str(error),
            'traceback': traceback.format_exc(),
            'context': context or {}
        }
        
        self.error_log.append(error_info)
        
        # Save to file
        error_file = Config.LOGS_DIR / f'error_{datetime.now().strftime("%Y%m%d")}.json'
        
        try:
            if error_file.exists():
                with open(error_file, 'r') as f:
                    errors = json.load(f)
            else:
                errors = []
            
            errors.append(error_info)
            
            with open(error_file, 'w') as f:
                json.dump(errors, f, indent=2)
        
        except Exception as e:
            logging.error(f"Failed to save error log: {e}")
    
    def log_performance(
        self,
        operation: str,
        duration: float,
        metadata: Dict = None
    ):
        """Log performance metrics"""
        
        perf_info = {
            'timestamp': datetime.now().isoformat(),
            'operation': operation,
            'duration_ms': duration * 1000,
            'metadata': metadata or {}
        }
        
        self.performance_log.append(perf_info)
        
        # Log to performance logger
        perf_logger = logging.getLogger('performance')
        perf_logger.debug(
            f"{operation}: {duration*1000:.2f}ms - {metadata}"
        )
    
    def get_error_summary(self, hours: int = 24) -> Dict:
        """Get error summary for last N hours"""
        
        from datetime import timedelta
        cutoff = datetime.now() - timedelta(hours=hours)
        
        recent_errors = [
            e for e in self.error_log
            if datetime.fromisoformat(e['timestamp']) > cutoff
        ]
        
        # Group by error type
        error_types = {}
        for error in recent_errors:
            error_type = error['error_type']
            if error_type not in error_types:
                error_types[error_type] = 0
            error_types[error_type] += 1
        
        return {
            'total_errors': len(recent_errors),
            'error_types': error_types,
            'recent_errors': recent_errors[-10:]  # Last 10
        }
    
    def get_performance_summary(self) -> Dict:
        """Get performance statistics"""
        
        if not self.performance_log:
            return {}
        
        # Group by operation
        operations = {}
        for perf in self.performance_log:
            op = perf['operation']
            if op not in operations:
                operations[op] = []
            operations[op].append(perf['duration_ms'])
        
        # Calculate stats
        summary = {}
        for op, durations in operations.items():
            summary[op] = {
                'count': len(durations),
                'avg_ms': sum(durations) / len(durations),
                'min_ms': min(durations),
                'max_ms': max(durations)
            }
        
        return summary
    
    def export_diagnostics(self) -> str:
        """Export full diagnostics report"""
        
        diagnostics = {
            'timestamp': datetime.now().isoformat(),
            'error_summary': self.get_error_summary(),
            'performance_summary': self.get_performance_summary(),
            'config': {
                'log_level': Config.LOG_LEVEL,
                'models_dir': str(Config.MODELS_DIR),
                'data_dir': str(Config.DATA_DIR)
            }
        }
        
        # Save to file
        diag_file = Config.LOGS_DIR / f'diagnostics_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
        
        with open(diag_file, 'w') as f:
            json.dump(diagnostics, f, indent=2)
        
        return str(diag_file)

# Global diagnostics logger
diagnostics = DiagnosticsLogger()

def log_function_call(func):
    """Decorator to log function calls and performance"""
    def wrapper(*args, **kwargs):
        import time
        
        start = time.time()
        try:
            result = func(*args, **kwargs)
            duration = time.time() - start
            
            diagnostics.log_performance(
                operation=func.__name__,
                duration=duration,
                metadata={'args': len(args), 'kwargs': len(kwargs)}
            )
            
            return result
        
        except Exception as e:
            diagnostics.log_error(
                error=e,
                context={'function': func.__name__},
                module=func.__module__
            )
            raise
    
    return wrapper

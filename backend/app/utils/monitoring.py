"""
Monitoring and logging utilities for the Image Deblurrer application.

This module provides logging configuration and performance monitoring
decorators for the application.
"""

import logging
import time
import functools
from typing import Callable, Any
import os


def setup_logging(level: str = "INFO") -> None:
    """
    Setup logging configuration for the application.
    
    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    """
    # Create logs directory if it doesn't exist
    os.makedirs("logs", exist_ok=True)
    
    # Configure logging format
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"
    
    # Configure root logger
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format=log_format,
        datefmt=date_format,
        handlers=[
            # Console handler
            logging.StreamHandler(),
            # File handler
            logging.FileHandler("logs/image_deblurrer.log", mode="a")
        ]
    )
    
    # Set specific loggers
    logging.getLogger("uvicorn").setLevel(logging.INFO)
    logging.getLogger("fastapi").setLevel(logging.INFO)
    
    # Create application logger
    app_logger = logging.getLogger("image_deblurrer")
    app_logger.info("Logging configured successfully")


def log_performance(func: Callable) -> Callable:
    """
    Decorator to log function execution time and performance metrics.
    
    Args:
        func: Function to monitor
        
    Returns:
        Wrapped function with performance logging
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        logger = logging.getLogger(func.__module__)
        start_time = time.time()
        
        try:
            logger.info(f"Starting {func.__name__}")
            result = func(*args, **kwargs)
            
            execution_time = time.time() - start_time
            logger.info(f"Completed {func.__name__} in {execution_time:.3f} seconds")
            
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(f"Failed {func.__name__} after {execution_time:.3f} seconds: {e}")
            raise
    
    return wrapper


def log_api_call(func: Callable) -> Callable:
    """
    Decorator to log API endpoint calls with request details.
    
    Args:
        func: API endpoint function to monitor
        
    Returns:
        Wrapped function with API logging
    """
    @functools.wraps(func)
    async def wrapper(*args, **kwargs) -> Any:
        logger = logging.getLogger("api")
        start_time = time.time()
        
        # Extract request information if available
        request_info = "Unknown"
        if args and hasattr(args[0], 'url'):
            request_info = f"{args[0].method} {args[0].url}"
        
        try:
            logger.info(f"API call started: {request_info}")
            result = await func(*args, **kwargs)
            
            execution_time = time.time() - start_time
            logger.info(f"API call completed: {request_info} in {execution_time:.3f} seconds")
            
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(f"API call failed: {request_info} after {execution_time:.3f} seconds: {e}")
            raise
    
    return wrapper


class PerformanceMonitor:
    """
    Context manager for monitoring performance of code blocks.
    """
    
    def __init__(self, operation_name: str, logger: logging.Logger = None):
        """
        Initialize the performance monitor.
        
        Args:
            operation_name: Name of the operation being monitored
            logger: Logger instance (uses default if None)
        """
        self.operation_name = operation_name
        self.logger = logger or logging.getLogger("performance")
        self.start_time = None
    
    def __enter__(self):
        """Start timing the operation."""
        self.start_time = time.time()
        self.logger.info(f"Starting {self.operation_name}")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """End timing and log the results."""
        if self.start_time:
            execution_time = time.time() - self.start_time
            
            if exc_type is None:
                self.logger.info(f"Completed {self.operation_name} in {execution_time:.3f} seconds")
            else:
                self.logger.error(f"Failed {self.operation_name} after {execution_time:.3f} seconds: {exc_val}")


def get_memory_usage() -> dict:
    """
    Get current memory usage information.
    
    Returns:
        Dictionary with memory usage information
    """
    try:
        import psutil
        process = psutil.Process()
        memory_info = process.memory_info()
        
        return {
            "rss": memory_info.rss,  # Resident Set Size
            "vms": memory_info.vms,  # Virtual Memory Size
            "percent": process.memory_percent(),
            "available": psutil.virtual_memory().available
        }
    except ImportError:
        return {"error": "psutil not available"}
    except Exception as e:
        return {"error": str(e)}


def log_system_info() -> None:
    """Log system information for debugging purposes."""
    logger = logging.getLogger("system")
    
    try:
        import platform
        import sys
        
        logger.info(f"Python version: {sys.version}")
        logger.info(f"Platform: {platform.platform()}")
        logger.info(f"Architecture: {platform.architecture()}")
        logger.info(f"Processor: {platform.processor()}")
        
        # Log memory usage if available
        memory_info = get_memory_usage()
        if "error" not in memory_info:
            logger.info(f"Memory usage: {memory_info['percent']:.1f}%")
        
    except Exception as e:
        logger.error(f"Error logging system info: {e}")

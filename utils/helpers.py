"""
Utility functions for LIFE-OS Multi-Agent Architecture
"""

import uuid
from datetime import datetime
from typing import Any, Dict
import json


def format_timestamp() -> str:
    """Generate a formatted timestamp string"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]


def generate_id(prefix: str = "") -> str:
    """Generate a unique identifier with optional prefix"""
    unique_id = str(uuid.uuid4())[:8]
    return f"{prefix}_{unique_id}" if prefix else unique_id


def log_message(level: str, agent_name: str, message: str, data: Dict[str, Any] = None) -> None:
    """
    Log a formatted message with timestamp and optional data
    
    Args:
        level: Log level (INFO, DEBUG, WARNING, ERROR)
        agent_name: Name of the agent logging the message
        message: The log message
        data: Optional dictionary of additional data
    """
    timestamp = format_timestamp()
    log_entry = f"[{timestamp}] [{level}] [{agent_name}] {message}"
    
    if data:
        log_entry += f"\n  Data: {json.dumps(data, indent=2)}"
    
    print(log_entry)


def truncate_text(text: str, max_length: int = 100) -> str:
    """Truncate text to a maximum length with ellipsis"""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def parse_agent_response(response: str) -> Dict[str, Any]:
    """
    Parse agent response and extract structured information
    
    Args:
        response: Raw response string from agent
        
    Returns:
        Dictionary with parsed information
    """
    return {
        "raw_response": response,
        "length": len(response),
        "timestamp": format_timestamp()
    }

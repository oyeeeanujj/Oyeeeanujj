"""
LIFE-OS Multi-Agent Architecture
Core Module - Contains core system components
"""

from .communication_hub import CommunicationHub, Message
from .config import Config

__all__ = ['CommunicationHub', 'Message', 'Config']

"""
Configuration management for LIFE-OS Multi-Agent Architecture
"""

from typing import Dict, Any, Optional
from dataclasses import dataclass, field
import os


@dataclass
class Config:
    """Configuration class for LIFE-OS system"""
    
    # API Configuration
    api_key: Optional[str] = None
    model_name: str = "gemini-1.5-flash"
    temperature: float = 0.7
    max_tokens: int = 2048
    
    # Agent Configuration
    max_agents: int = 10
    agent_timeout: int = 30
    max_retries: int = 3
    
    # Memory Configuration
    max_memory_items: int = 100
    memory_persistence: bool = True
    
    # Communication Configuration
    message_queue_size: int = 100
    enable_logging: bool = True
    log_level: str = "INFO"
    
    # System Configuration
    system_name: str = "LIFE-OS"
    version: str = "1.0.0"
    
    # Additional settings
    extra_settings: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Initialize configuration after creation"""
        if self.api_key is None:
            self.api_key = os.getenv("GOOGLE_API_KEY", "")
    
    def update(self, **kwargs) -> None:
        """Update configuration with new values"""
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
            else:
                self.extra_settings[key] = value
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by key"""
        if hasattr(self, key):
            return getattr(self, key)
        return self.extra_settings.get(key, default)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary"""
        config_dict = {
            "api_key": "***" if self.api_key else None,  # Hide API key
            "model_name": self.model_name,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "max_agents": self.max_agents,
            "agent_timeout": self.agent_timeout,
            "max_retries": self.max_retries,
            "max_memory_items": self.max_memory_items,
            "memory_persistence": self.memory_persistence,
            "message_queue_size": self.message_queue_size,
            "enable_logging": self.enable_logging,
            "log_level": self.log_level,
            "system_name": self.system_name,
            "version": self.version,
        }
        config_dict.update(self.extra_settings)
        return config_dict
    
    def __repr__(self) -> str:
        """String representation of configuration"""
        return f"Config({self.system_name} v{self.version})"


# Default configuration instance
default_config = Config()

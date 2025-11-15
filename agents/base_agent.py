"""
Base Agent class for LIFE-OS Multi-Agent Architecture
"""

from typing import Dict, Any, Optional, List
from abc import ABC, abstractmethod
import google.generativeai as genai
from core.communication_hub import CommunicationHub, Message, MessageType, MessagePriority
from core.config import Config
from utils.helpers import generate_id, log_message


class BaseAgent(ABC):
    """
    Abstract base class for all agents in LIFE-OS
    Provides common functionality and interface for specialized agents
    """
    
    def __init__(self, 
                 name: str,
                 role: str,
                 communication_hub: CommunicationHub,
                 config: Config,
                 system_prompt: Optional[str] = None):
        """
        Initialize base agent
        
        Args:
            name: Unique name for the agent
            role: Role/responsibility of the agent
            communication_hub: Central communication hub
            config: System configuration
            system_prompt: Custom system prompt for the agent
        """
        self.agent_id = generate_id(name)
        self.name = name
        self.role = role
        self.communication_hub = communication_hub
        self.config = config
        self.system_prompt = system_prompt or self._default_system_prompt()
        self.is_active = False
        self.message_inbox: List[Message] = []
        self.task_history: List[Dict[str, Any]] = []
        
        # Initialize Google Generative AI
        if config.api_key:
            genai.configure(api_key=config.api_key)
            self.model = genai.GenerativeModel(
                model_name=config.model_name,
                generation_config={
                    "temperature": config.temperature,
                    "max_output_tokens": config.max_tokens,
                }
            )
        else:
            self.model = None
            log_message("WARNING", self.name, "No API key provided, agent will run in limited mode")
    
    def _default_system_prompt(self) -> str:
        """Generate default system prompt for the agent"""
        return f"""You are {self.name}, a specialized agent in the LIFE-OS multi-agent system.
Your role is: {self.role}

You work collaboratively with other agents to accomplish complex tasks.
Always be concise, accurate, and helpful in your responses.
When you need help from another agent, clearly state what you need."""
    
    def activate(self) -> None:
        """Activate the agent and register with communication hub"""
        self.is_active = True
        self.communication_hub.register_agent(self.name)
        self.communication_hub.subscribe(self.name, self._receive_message)
        log_message("INFO", self.name, f"Agent activated with role: {self.role}")
    
    def deactivate(self) -> None:
        """Deactivate the agent"""
        self.is_active = False
        self.communication_hub.unregister_agent(self.name)
        log_message("INFO", self.name, "Agent deactivated")
    
    def _receive_message(self, message: Message) -> None:
        """
        Internal method to receive messages from communication hub
        
        Args:
            message: Received message
        """
        self.message_inbox.append(message)
        log_message("DEBUG", self.name, f"Received message from {message.sender}")
    
    def send_message(self, 
                    receiver: str, 
                    content: Any,
                    message_type: MessageType = MessageType.TASK,
                    priority: MessagePriority = MessagePriority.NORMAL,
                    metadata: Optional[Dict[str, Any]] = None) -> bool:
        """
        Send a message to another agent
        
        Args:
            receiver: Name of receiving agent
            content: Message content
            message_type: Type of message
            priority: Message priority
            metadata: Additional metadata
            
        Returns:
            True if message was sent successfully
        """
        message = Message(
            sender=self.name,
            receiver=receiver,
            content=content,
            message_type=message_type,
            priority=priority,
            metadata=metadata or {}
        )
        return self.communication_hub.send_message(message)
    
    def broadcast(self, content: Any, message_type: MessageType = MessageType.UPDATE) -> None:
        """
        Broadcast a message to all agents
        
        Args:
            content: Message content
            message_type: Type of message
        """
        self.communication_hub.broadcast_message(self.name, content, message_type)
    
    def generate_response(self, prompt: str, context: Optional[str] = None) -> str:
        """
        Generate a response using the AI model
        
        Args:
            prompt: User prompt
            context: Optional context information
            
        Returns:
            Generated response
        """
        if not self.model:
            return f"[{self.name}] AI model not available. Limited response mode."
        
        try:
            full_prompt = f"{self.system_prompt}\n\n"
            if context:
                full_prompt += f"Context: {context}\n\n"
            full_prompt += f"Task: {prompt}"
            
            response = self.model.generate_content(full_prompt)
            return response.text
        except Exception as e:
            log_message("ERROR", self.name, f"Error generating response: {str(e)}")
            return f"Error: {str(e)}"
    
    @abstractmethod
    def process_task(self, task: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Process a task - must be implemented by subclasses
        
        Args:
            task: Task description
            context: Optional context information
            
        Returns:
            Dictionary with task results
        """
        pass
    
    def get_status(self) -> Dict[str, Any]:
        """Get current status of the agent"""
        return {
            "agent_id": self.agent_id,
            "name": self.name,
            "role": self.role,
            "is_active": self.is_active,
            "messages_received": len(self.message_inbox),
            "tasks_completed": len(self.task_history)
        }
    
    def clear_inbox(self) -> None:
        """Clear message inbox"""
        self.message_inbox.clear()
    
    def get_recent_messages(self, limit: int = 10) -> List[Message]:
        """Get recent messages from inbox"""
        return self.message_inbox[-limit:]
    
    def __repr__(self) -> str:
        status = "Active" if self.is_active else "Inactive"
        return f"{self.__class__.__name__}(name={self.name}, status={status})"

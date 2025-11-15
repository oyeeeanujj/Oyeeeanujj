"""
Communication Hub for inter-agent messaging in LIFE-OS
"""

from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from datetime import datetime
from collections import deque
from enum import Enum
import asyncio
from utils.helpers import generate_id, format_timestamp, log_message


class MessageType(Enum):
    """Types of messages that can be sent between agents"""
    TASK = "task"
    RESPONSE = "response"
    QUERY = "query"
    UPDATE = "update"
    ERROR = "error"
    SYSTEM = "system"


class MessagePriority(Enum):
    """Priority levels for messages"""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    CRITICAL = 4


@dataclass
class Message:
    """Message structure for inter-agent communication"""
    
    sender: str
    receiver: str
    content: Any
    message_type: MessageType = MessageType.TASK
    priority: MessagePriority = MessagePriority.NORMAL
    message_id: str = field(default_factory=lambda: generate_id("msg"))
    timestamp: str = field(default_factory=format_timestamp)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert message to dictionary"""
        return {
            "message_id": self.message_id,
            "sender": self.sender,
            "receiver": self.receiver,
            "content": self.content,
            "message_type": self.message_type.value,
            "priority": self.priority.value,
            "timestamp": self.timestamp,
            "metadata": self.metadata
        }
    
    def __repr__(self) -> str:
        return f"Message({self.sender} -> {self.receiver}: {self.message_type.value})"


class CommunicationHub:
    """
    Central communication hub for managing messages between agents
    Implements publish-subscribe pattern with message queuing
    """
    
    def __init__(self, max_queue_size: int = 100):
        self.max_queue_size = max_queue_size
        self.message_queue: deque = deque(maxlen=max_queue_size)
        self.subscribers: Dict[str, List[Callable]] = {}
        self.message_history: List[Message] = []
        self.active_agents: Dict[str, bool] = {}
        
    def register_agent(self, agent_name: str) -> None:
        """Register an agent with the communication hub"""
        if agent_name not in self.active_agents:
            self.active_agents[agent_name] = True
            self.subscribers[agent_name] = []
            log_message("INFO", "CommunicationHub", f"Agent registered: {agent_name}")
    
    def unregister_agent(self, agent_name: str) -> None:
        """Unregister an agent from the communication hub"""
        if agent_name in self.active_agents:
            self.active_agents[agent_name] = False
            log_message("INFO", "CommunicationHub", f"Agent unregistered: {agent_name}")
    
    def subscribe(self, agent_name: str, callback: Callable) -> None:
        """
        Subscribe an agent to receive messages
        
        Args:
            agent_name: Name of the agent subscribing
            callback: Function to call when message is received
        """
        if agent_name not in self.subscribers:
            self.subscribers[agent_name] = []
        self.subscribers[agent_name].append(callback)
    
    def send_message(self, message: Message) -> bool:
        """
        Send a message through the hub
        
        Args:
            message: Message object to send
            
        Returns:
            True if message was sent successfully
        """
        if message.receiver not in self.active_agents:
            log_message("WARNING", "CommunicationHub", 
                       f"Receiver {message.receiver} not registered")
            return False
        
        if not self.active_agents[message.receiver]:
            log_message("WARNING", "CommunicationHub", 
                       f"Receiver {message.receiver} is inactive")
            return False
        
        # Add to queue and history
        self.message_queue.append(message)
        self.message_history.append(message)
        
        # Notify subscribers
        if message.receiver in self.subscribers:
            for callback in self.subscribers[message.receiver]:
                try:
                    callback(message)
                except Exception as e:
                    log_message("ERROR", "CommunicationHub", 
                               f"Error in callback: {str(e)}")
        
        log_message("DEBUG", "CommunicationHub", 
                   f"Message sent: {message.sender} -> {message.receiver}")
        return True
    
    def broadcast_message(self, sender: str, content: Any, 
                         message_type: MessageType = MessageType.SYSTEM) -> None:
        """
        Broadcast a message to all active agents
        
        Args:
            sender: Name of the sending agent
            content: Message content
            message_type: Type of message
        """
        for agent_name in self.active_agents:
            if self.active_agents[agent_name] and agent_name != sender:
                message = Message(
                    sender=sender,
                    receiver=agent_name,
                    content=content,
                    message_type=message_type
                )
                self.send_message(message)
    
    def get_messages_for_agent(self, agent_name: str, 
                               limit: Optional[int] = None) -> List[Message]:
        """
        Get messages for a specific agent
        
        Args:
            agent_name: Name of the agent
            limit: Maximum number of messages to return
            
        Returns:
            List of messages for the agent
        """
        messages = [msg for msg in self.message_history 
                   if msg.receiver == agent_name]
        
        if limit:
            messages = messages[-limit:]
        
        return messages
    
    def get_conversation(self, agent1: str, agent2: str) -> List[Message]:
        """
        Get conversation history between two agents
        
        Args:
            agent1: First agent name
            agent2: Second agent name
            
        Returns:
            List of messages between the two agents
        """
        return [msg for msg in self.message_history 
                if (msg.sender == agent1 and msg.receiver == agent2) or
                   (msg.sender == agent2 and msg.receiver == agent1)]
    
    def clear_history(self) -> None:
        """Clear message history"""
        self.message_history.clear()
        log_message("INFO", "CommunicationHub", "Message history cleared")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get communication hub statistics"""
        return {
            "total_messages": len(self.message_history),
            "queued_messages": len(self.message_queue),
            "active_agents": sum(1 for active in self.active_agents.values() if active),
            "total_registered": len(self.active_agents),
            "subscribers": {agent: len(callbacks) 
                          for agent, callbacks in self.subscribers.items()}
        }
    
    def __repr__(self) -> str:
        stats = self.get_stats()
        return f"CommunicationHub(agents={stats['active_agents']}, messages={stats['total_messages']})"

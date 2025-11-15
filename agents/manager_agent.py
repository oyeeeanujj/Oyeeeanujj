"""
Manager Agent - Orchestrates all agents in LIFE-OS
"""

from typing import Dict, Any, Optional, List
from .base_agent import BaseAgent
from core.communication_hub import CommunicationHub, MessageType, MessagePriority
from core.config import Config
from utils.helpers import log_message


class ManagerAgent(BaseAgent):
    """
    Manager Agent coordinates all other agents and manages task distribution
    Acts as the central orchestrator of the multi-agent system
    """
    
    def __init__(self, communication_hub: CommunicationHub, config: Config):
        system_prompt = """You are the Manager Agent in LIFE-OS, the central orchestrator of the multi-agent system.

Your responsibilities:
1. Receive complex tasks from users
2. Break down tasks and delegate to appropriate specialized agents
3. Coordinate agent activities and ensure smooth collaboration
4. Monitor task progress and handle failures
5. Synthesize results from multiple agents into coherent responses

Available agents you can delegate to:
- PlanningAgent: For task decomposition and strategic planning
- MemoryAgent: For storing and retrieving information
- ExecutionAgent: For performing concrete actions
- ReflectionAgent: For evaluating outcomes and learning

Always think strategically about which agents to involve and in what order."""
        
        super().__init__(
            name="ManagerAgent",
            role="System Orchestrator and Task Coordinator",
            communication_hub=communication_hub,
            config=config,
            system_prompt=system_prompt
        )
        
        self.active_tasks: Dict[str, Dict[str, Any]] = {}
        self.agent_registry: Dict[str, str] = {}
    
    def register_agent(self, agent_name: str, agent_role: str) -> None:
        """
        Register a specialized agent with the manager
        
        Args:
            agent_name: Name of the agent
            agent_role: Role/capability of the agent
        """
        self.agent_registry[agent_name] = agent_role
        log_message("INFO", self.name, f"Registered agent: {agent_name} ({agent_role})")
    
    def process_task(self, task: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Process a high-level task by coordinating multiple agents
        
        Args:
            task: Task description
            context: Optional context information
            
        Returns:
            Dictionary with task results and agent coordination info
        """
        log_message("INFO", self.name, f"Processing task: {task}")
        
        # Generate coordination plan
        planning_prompt = f"""Analyze this task and create a coordination plan:
Task: {task}

Provide:
1. Which agents should be involved (PlanningAgent, MemoryAgent, ExecutionAgent, ReflectionAgent)
2. The order of agent involvement
3. What each agent should do
4. Expected outcome

Be specific and actionable."""
        
        coordination_plan = self.generate_response(planning_prompt, 
                                                   context=str(context) if context else None)
        
        # Store task
        task_id = f"task_{len(self.active_tasks)}"
        self.active_tasks[task_id] = {
            "task": task,
            "context": context,
            "plan": coordination_plan,
            "status": "in_progress",
            "results": {}
        }
        
        # Record in history
        self.task_history.append({
            "task_id": task_id,
            "task": task,
            "plan": coordination_plan
        })
        
        return {
            "task_id": task_id,
            "status": "planned",
            "coordination_plan": coordination_plan,
            "message": f"Task received and coordination plan created. Ready to delegate to agents."
        }
    
    def delegate_to_agent(self, agent_name: str, task: str, 
                         priority: MessagePriority = MessagePriority.NORMAL) -> bool:
        """
        Delegate a task to a specific agent
        
        Args:
            agent_name: Name of the agent to delegate to
            task: Task description
            priority: Task priority
            
        Returns:
            True if delegation was successful
        """
        if agent_name not in self.agent_registry:
            log_message("WARNING", self.name, f"Agent {agent_name} not registered")
            return False
        
        success = self.send_message(
            receiver=agent_name,
            content=task,
            message_type=MessageType.TASK,
            priority=priority,
            metadata={"delegated_by": self.name}
        )
        
        if success:
            log_message("INFO", self.name, f"Delegated task to {agent_name}")
        
        return success
    
    def collect_agent_responses(self, timeout: int = 5) -> List[Dict[str, Any]]:
        """
        Collect responses from agents
        
        Args:
            timeout: Maximum time to wait for responses
            
        Returns:
            List of agent responses
        """
        responses = []
        for message in self.message_inbox:
            if message.message_type == MessageType.RESPONSE:
                responses.append({
                    "agent": message.sender,
                    "content": message.content,
                    "timestamp": message.timestamp
                })
        
        return responses
    
    def synthesize_results(self, responses: List[Dict[str, Any]]) -> str:
        """
        Synthesize results from multiple agents into a coherent response
        
        Args:
            responses: List of agent responses
            
        Returns:
            Synthesized result
        """
        if not responses:
            return "No responses received from agents."
        
        synthesis_prompt = f"""Synthesize these agent responses into a coherent, comprehensive result:

{chr(10).join([f"- {r['agent']}: {r['content']}" for r in responses])}

Provide a clear, unified response that integrates all agent contributions."""
        
        return self.generate_response(synthesis_prompt)
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get overall system status"""
        return {
            "manager_status": self.get_status(),
            "registered_agents": len(self.agent_registry),
            "active_tasks": len([t for t in self.active_tasks.values() 
                               if t["status"] == "in_progress"]),
            "total_tasks": len(self.active_tasks),
            "agent_registry": self.agent_registry
        }

"""
Planning Agent - Handles task decomposition and strategic planning
"""

from typing import Dict, Any, Optional, List
from .base_agent import BaseAgent
from core.communication_hub import CommunicationHub, MessageType
from core.config import Config
from utils.helpers import log_message


class PlanningAgent(BaseAgent):
    """
    Planning Agent specializes in breaking down complex tasks into actionable steps
    and creating strategic plans for task execution
    """
    
    def __init__(self, communication_hub: CommunicationHub, config: Config):
        system_prompt = """You are the Planning Agent in LIFE-OS, specialized in strategic planning and task decomposition.

Your responsibilities:
1. Analyze complex tasks and break them into smaller, manageable steps
2. Create detailed execution plans with clear sequences
3. Identify dependencies between subtasks
4. Estimate resource requirements and potential challenges
5. Provide alternative approaches when needed

When creating plans:
- Be specific and actionable
- Number steps clearly
- Identify prerequisites and dependencies
- Consider edge cases and potential issues
- Suggest success criteria for each step

Output format:
## Task Analysis
[Brief analysis of the task]

## Execution Plan
1. [Step 1 with details]
2. [Step 2 with details]
...

## Dependencies
[List any dependencies]

## Potential Challenges
[List potential issues]

## Success Criteria
[How to measure success]"""
        
        super().__init__(
            name="PlanningAgent",
            role="Task Decomposition and Strategic Planning",
            communication_hub=communication_hub,
            config=config,
            system_prompt=system_prompt
        )
        
        self.plans_created: List[Dict[str, Any]] = []
    
    def process_task(self, task: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Create a detailed plan for the given task
        
        Args:
            task: Task description
            context: Optional context information
            
        Returns:
            Dictionary with detailed plan
        """
        log_message("INFO", self.name, f"Creating plan for: {task}")
        
        # Generate detailed plan
        planning_prompt = f"""Create a comprehensive execution plan for this task:

Task: {task}
{f'Context: {context}' if context else ''}

Provide a detailed, step-by-step plan following the specified format."""
        
        plan = self.generate_response(planning_prompt)
        
        # Parse plan into structured format
        structured_plan = self._parse_plan(plan)
        
        # Store plan
        plan_record = {
            "task": task,
            "context": context,
            "raw_plan": plan,
            "structured_plan": structured_plan
        }
        self.plans_created.append(plan_record)
        self.task_history.append(plan_record)
        
        # Send response back to manager
        self.send_message(
            receiver="ManagerAgent",
            content=plan,
            message_type=MessageType.RESPONSE,
            metadata={"plan_type": "execution_plan"}
        )
        
        return {
            "status": "completed",
            "plan": plan,
            "structured_plan": structured_plan,
            "message": "Execution plan created successfully"
        }
    
    def _parse_plan(self, plan_text: str) -> Dict[str, Any]:
        """
        Parse plan text into structured format
        
        Args:
            plan_text: Raw plan text
            
        Returns:
            Structured plan dictionary
        """
        lines = plan_text.split('\n')
        structured = {
            "steps": [],
            "dependencies": [],
            "challenges": [],
            "success_criteria": []
        }
        
        current_section = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Detect sections
            if "## Task Analysis" in line or "Task Analysis" in line:
                current_section = "analysis"
            elif "## Execution Plan" in line or "Execution Plan" in line:
                current_section = "steps"
            elif "## Dependencies" in line or "Dependencies" in line:
                current_section = "dependencies"
            elif "## Potential Challenges" in line or "Challenges" in line:
                current_section = "challenges"
            elif "## Success Criteria" in line or "Success Criteria" in line:
                current_section = "success_criteria"
            elif current_section == "steps" and (line[0].isdigit() or line.startswith('-')):
                structured["steps"].append(line)
            elif current_section == "dependencies" and line.startswith('-'):
                structured["dependencies"].append(line[1:].strip())
            elif current_section == "challenges" and line.startswith('-'):
                structured["challenges"].append(line[1:].strip())
            elif current_section == "success_criteria" and line.startswith('-'):
                structured["success_criteria"].append(line[1:].strip())
        
        return structured
    
    def create_alternative_plan(self, original_task: str, 
                               constraints: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Create an alternative plan with different approach
        
        Args:
            original_task: Original task description
            constraints: Additional constraints or requirements
            
        Returns:
            Alternative plan
        """
        prompt = f"""Create an alternative approach for this task:

Task: {original_task}
{f'Constraints: {constraints}' if constraints else ''}

Provide a different strategy that might be more efficient or handle edge cases better."""
        
        alternative_plan = self.generate_response(prompt)
        
        return {
            "status": "completed",
            "alternative_plan": alternative_plan,
            "original_task": original_task
        }
    
    def estimate_complexity(self, task: str) -> Dict[str, Any]:
        """
        Estimate the complexity of a task
        
        Args:
            task: Task description
            
        Returns:
            Complexity estimation
        """
        prompt = f"""Analyze the complexity of this task:

Task: {task}

Provide:
1. Complexity level (Low/Medium/High/Very High)
2. Estimated time requirement
3. Required resources
4. Key challenges
5. Recommended approach"""
        
        complexity_analysis = self.generate_response(prompt)
        
        return {
            "task": task,
            "complexity_analysis": complexity_analysis
        }
    
    def get_planning_stats(self) -> Dict[str, Any]:
        """Get statistics about planning activities"""
        return {
            "total_plans_created": len(self.plans_created),
            "agent_status": self.get_status()
        }

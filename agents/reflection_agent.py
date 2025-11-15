"""
Reflection Agent - Evaluates outcomes and facilitates learning
"""

from typing import Dict, Any, Optional, List
from .base_agent import BaseAgent
from core.communication_hub import CommunicationHub, MessageType
from core.config import Config
from utils.helpers import log_message, format_timestamp


class ReflectionAgent(BaseAgent):
    """
    Reflection Agent evaluates task outcomes, identifies improvements,
    and facilitates system learning
    """
    
    def __init__(self, communication_hub: CommunicationHub, config: Config):
        system_prompt = """You are the Reflection Agent in LIFE-OS, responsible for evaluation and learning.

Your responsibilities:
1. Evaluate task outcomes and agent performance
2. Identify what worked well and what didn't
3. Suggest improvements and optimizations
4. Extract lessons learned from experiences
5. Provide constructive feedback to other agents

When reflecting:
- Be objective and analytical
- Focus on both successes and failures
- Provide specific, actionable feedback
- Identify patterns and trends
- Suggest concrete improvements

Your goal is continuous improvement of the entire system."""
        
        super().__init__(
            name="ReflectionAgent",
            role="Evaluation and Learning",
            communication_hub=communication_hub,
            config=config,
            system_prompt=system_prompt
        )
        
        self.reflections: List[Dict[str, Any]] = []
        self.lessons_learned: List[Dict[str, Any]] = []
        self.improvement_suggestions: List[Dict[str, Any]] = []
    
    def process_task(self, task: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Perform reflection on a task or outcome
        
        Args:
            task: Task or outcome to reflect on
            context: Additional context for reflection
            
        Returns:
            Reflection results
        """
        log_message("INFO", self.name, f"Reflecting on: {task}")
        
        reflection_type = context.get("reflection_type", "general") if context else "general"
        
        if reflection_type == "task_evaluation":
            return self.evaluate_task(task, context)
        elif reflection_type == "agent_performance":
            return self.evaluate_agent_performance(context)
        elif reflection_type == "system_analysis":
            return self.analyze_system_performance(context)
        else:
            return self._general_reflection(task, context)
    
    def _general_reflection(self, task: str, context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Perform general reflection
        
        Args:
            task: Task to reflect on
            context: Reflection context
            
        Returns:
            Reflection insights
        """
        reflection_prompt = f"""Reflect on this task and provide insights:

Task: {task}
{f'Context: {context}' if context else ''}

Provide:
1. What was accomplished
2. What went well
3. What could be improved
4. Key lessons learned
5. Recommendations for future similar tasks

Be specific and constructive."""
        
        reflection = self.generate_response(reflection_prompt)
        
        reflection_record = {
            "task": task,
            "context": context,
            "reflection": reflection,
            "timestamp": format_timestamp(),
            "type": "general"
        }
        
        self.reflections.append(reflection_record)
        self.task_history.append(reflection_record)
        
        return {
            "status": "completed",
            "reflection": reflection,
            "type": "general"
        }
    
    def evaluate_task(self, task: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate a completed task
        
        Args:
            task: Task description
            context: Task execution details and results
            
        Returns:
            Task evaluation
        """
        result = context.get("result", "")
        expected_outcome = context.get("expected_outcome", "")
        
        evaluation_prompt = f"""Evaluate this task execution:

Task: {task}
Result: {result}
Expected Outcome: {expected_outcome}

Provide:
1. Success Assessment (0-100%)
2. Quality of Result
3. Efficiency Analysis
4. Areas of Excellence
5. Areas for Improvement
6. Overall Grade (A-F)

Be thorough and fair in your evaluation."""
        
        evaluation = self.generate_response(evaluation_prompt)
        
        # Parse evaluation to extract score
        score = self._extract_score(evaluation)
        
        evaluation_record = {
            "task": task,
            "evaluation": evaluation,
            "score": score,
            "timestamp": format_timestamp(),
            "type": "task_evaluation"
        }
        
        self.reflections.append(evaluation_record)
        
        # Send feedback to manager
        self.send_message(
            receiver="ManagerAgent",
            content=evaluation,
            message_type=MessageType.RESPONSE,
            metadata={"evaluation_score": score}
        )
        
        return {
            "status": "completed",
            "evaluation": evaluation,
            "score": score
        }
    
    def evaluate_agent_performance(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate an agent's performance
        
        Args:
            context: Agent performance data
            
        Returns:
            Performance evaluation
        """
        agent_name = context.get("agent_name", "Unknown")
        metrics = context.get("metrics", {})
        
        evaluation_prompt = f"""Evaluate the performance of {agent_name}:

Metrics:
{self._format_metrics(metrics)}

Provide:
1. Overall Performance Rating
2. Strengths
3. Weaknesses
4. Specific Improvement Recommendations
5. Comparison to Expected Performance

Be constructive and specific."""
        
        evaluation = self.generate_response(evaluation_prompt)
        
        performance_record = {
            "agent_name": agent_name,
            "metrics": metrics,
            "evaluation": evaluation,
            "timestamp": format_timestamp(),
            "type": "agent_performance"
        }
        
        self.reflections.append(performance_record)
        
        return {
            "status": "completed",
            "agent_name": agent_name,
            "evaluation": evaluation
        }
    
    def analyze_system_performance(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze overall system performance
        
        Args:
            context: System-wide performance data
            
        Returns:
            System analysis
        """
        system_metrics = context.get("system_metrics", {})
        
        analysis_prompt = f"""Analyze the overall LIFE-OS system performance:

System Metrics:
{self._format_metrics(system_metrics)}

Provide:
1. Overall System Health Assessment
2. Agent Coordination Effectiveness
3. Communication Efficiency
4. Bottlenecks and Issues
5. System-wide Improvement Recommendations
6. Priority Actions

Be comprehensive and strategic."""
        
        analysis = self.generate_response(analysis_prompt)
        
        analysis_record = {
            "system_metrics": system_metrics,
            "analysis": analysis,
            "timestamp": format_timestamp(),
            "type": "system_analysis"
        }
        
        self.reflections.append(analysis_record)
        
        return {
            "status": "completed",
            "analysis": analysis
        }
    
    def extract_lessons_learned(self, experiences: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Extract lessons learned from multiple experiences
        
        Args:
            experiences: List of task experiences
            
        Returns:
            Consolidated lessons learned
        """
        experiences_summary = "\n".join([
            f"- {exp.get('task', 'Unknown')}: {exp.get('outcome', 'Unknown')}"
            for exp in experiences[:10]  # Limit to 10 most recent
        ])
        
        lessons_prompt = f"""Extract key lessons learned from these experiences:

{experiences_summary}

Provide:
1. Common Success Patterns
2. Common Failure Patterns
3. Best Practices Identified
4. Anti-patterns to Avoid
5. Strategic Recommendations

Focus on actionable insights."""
        
        lessons = self.generate_response(lessons_prompt)
        
        lessons_record = {
            "experiences_count": len(experiences),
            "lessons": lessons,
            "timestamp": format_timestamp()
        }
        
        self.lessons_learned.append(lessons_record)
        
        return {
            "status": "completed",
            "lessons": lessons,
            "experiences_analyzed": len(experiences)
        }
    
    def suggest_improvements(self, area: str, current_state: str) -> Dict[str, Any]:
        """
        Suggest improvements for a specific area
        
        Args:
            area: Area to improve (e.g., "communication", "planning")
            current_state: Description of current state
            
        Returns:
            Improvement suggestions
        """
        improvement_prompt = f"""Suggest improvements for this area:

Area: {area}
Current State: {current_state}

Provide:
1. Specific Improvement Actions (prioritized)
2. Expected Benefits
3. Implementation Difficulty (Low/Medium/High)
4. Required Resources
5. Success Metrics

Be practical and actionable."""
        
        suggestions = self.generate_response(improvement_prompt)
        
        suggestion_record = {
            "area": area,
            "current_state": current_state,
            "suggestions": suggestions,
            "timestamp": format_timestamp()
        }
        
        self.improvement_suggestions.append(suggestion_record)
        
        return {
            "status": "completed",
            "area": area,
            "suggestions": suggestions
        }
    
    def _extract_score(self, evaluation_text: str) -> Optional[float]:
        """
        Extract numerical score from evaluation text
        
        Args:
            evaluation_text: Evaluation text
            
        Returns:
            Extracted score or None
        """
        import re
        
        # Look for percentage patterns
        percentage_match = re.search(r'(\d+)%', evaluation_text)
        if percentage_match:
            return float(percentage_match.group(1))
        
        # Look for grade patterns
        grade_map = {'A': 95, 'B': 85, 'C': 75, 'D': 65, 'F': 50}
        grade_match = re.search(r'Grade[:\s]+([A-F])', evaluation_text)
        if grade_match:
            return grade_map.get(grade_match.group(1), 75)
        
        return None
    
    def _format_metrics(self, metrics: Dict[str, Any]) -> str:
        """Format metrics dictionary for display"""
        return "\n".join([f"- {key}: {value}" for key, value in metrics.items()])
    
    def get_reflection_stats(self) -> Dict[str, Any]:
        """Get reflection statistics"""
        return {
            "total_reflections": len(self.reflections),
            "lessons_learned": len(self.lessons_learned),
            "improvement_suggestions": len(self.improvement_suggestions),
            "reflection_types": {
                "general": sum(1 for r in self.reflections if r["type"] == "general"),
                "task_evaluation": sum(1 for r in self.reflections if r["type"] == "task_evaluation"),
                "agent_performance": sum(1 for r in self.reflections if r["type"] == "agent_performance"),
                "system_analysis": sum(1 for r in self.reflections if r["type"] == "system_analysis")
            },
            "agent_status": self.get_status()
        }
    
    def get_recent_insights(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Get recent reflection insights"""
        return self.reflections[-limit:] if self.reflections else []

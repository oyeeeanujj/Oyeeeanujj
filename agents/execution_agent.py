"""
Execution Agent - Performs concrete actions and tasks
"""

from typing import Dict, Any, Optional, List, Callable
from .base_agent import BaseAgent
from core.communication_hub import CommunicationHub, MessageType
from core.config import Config
from utils.helpers import log_message, format_timestamp


class ExecutionAgent(BaseAgent):
    """
    Execution Agent performs concrete actions and executes tasks
    Handles the actual implementation of planned activities
    """
    
    def __init__(self, communication_hub: CommunicationHub, config: Config):
        system_prompt = """You are the Execution Agent in LIFE-OS, responsible for performing concrete actions.

Your responsibilities:
1. Execute specific tasks and actions
2. Follow execution plans step-by-step
3. Handle errors and exceptions gracefully
4. Report progress and results
5. Validate outputs and ensure quality

When executing tasks:
- Follow instructions precisely
- Validate inputs before processing
- Handle edge cases and errors
- Provide detailed execution reports
- Suggest improvements if issues are found

Always be thorough and accurate in your execution."""
        
        super().__init__(
            name="ExecutionAgent",
            role="Task Execution and Action Performance",
            communication_hub=communication_hub,
            config=config,
            system_prompt=system_prompt
        )
        
        self.execution_history: List[Dict[str, Any]] = []
        self.registered_actions: Dict[str, Callable] = {}
        self._register_default_actions()
    
    def _register_default_actions(self) -> None:
        """Register default executable actions"""
        self.registered_actions = {
            "calculate": self._action_calculate,
            "transform_text": self._action_transform_text,
            "validate": self._action_validate,
            "generate": self._action_generate,
        }
    
    def process_task(self, task: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Execute a specific task
        
        Args:
            task: Task description
            context: Execution context with parameters
            
        Returns:
            Execution results
        """
        log_message("INFO", self.name, f"Executing task: {task}")
        
        start_time = format_timestamp()
        
        try:
            # Check if this is a registered action
            action_type = context.get("action_type") if context else None
            
            if action_type and action_type in self.registered_actions:
                result = self.registered_actions[action_type](task, context)
            else:
                # General task execution using AI
                result = self._execute_general_task(task, context)
            
            execution_record = {
                "task": task,
                "context": context,
                "result": result,
                "start_time": start_time,
                "end_time": format_timestamp(),
                "status": "success"
            }
            
            self.execution_history.append(execution_record)
            self.task_history.append(execution_record)
            
            # Send response back
            self.send_message(
                receiver="ManagerAgent",
                content=result,
                message_type=MessageType.RESPONSE,
                metadata={"execution_status": "success"}
            )
            
            return {
                "status": "success",
                "result": result,
                "execution_time": execution_record["end_time"]
            }
            
        except Exception as e:
            error_record = {
                "task": task,
                "context": context,
                "error": str(e),
                "start_time": start_time,
                "end_time": format_timestamp(),
                "status": "failed"
            }
            
            self.execution_history.append(error_record)
            log_message("ERROR", self.name, f"Execution failed: {str(e)}")
            
            return {
                "status": "failed",
                "error": str(e),
                "task": task
            }
    
    def _execute_general_task(self, task: str, context: Optional[Dict[str, Any]]) -> str:
        """
        Execute a general task using AI
        
        Args:
            task: Task description
            context: Execution context
            
        Returns:
            Execution result
        """
        execution_prompt = f"""Execute this task and provide the result:

Task: {task}
{f'Context: {context}' if context else ''}

Provide:
1. Step-by-step execution process
2. Final result
3. Any observations or notes
4. Validation of the result

Be thorough and precise."""
        
        return self.generate_response(execution_prompt)
    
    def _action_calculate(self, task: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform calculation action
        
        Args:
            task: Calculation task
            context: Calculation parameters
            
        Returns:
            Calculation result
        """
        expression = context.get("expression", "")
        
        try:
            # Safe evaluation for simple math
            # In production, use a proper math parser
            result = eval(expression, {"__builtins__": {}}, {})
            return {
                "expression": expression,
                "result": result,
                "type": "calculation"
            }
        except Exception as e:
            return {
                "expression": expression,
                "error": str(e),
                "type": "calculation"
            }
    
    def _action_transform_text(self, task: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transform text action
        
        Args:
            task: Transformation task
            context: Text and transformation type
            
        Returns:
            Transformed text
        """
        text = context.get("text", "")
        transformation = context.get("transformation", "uppercase")
        
        transformations = {
            "uppercase": text.upper(),
            "lowercase": text.lower(),
            "title": text.title(),
            "reverse": text[::-1],
            "length": len(text)
        }
        
        result = transformations.get(transformation, text)
        
        return {
            "original": text,
            "transformation": transformation,
            "result": result,
            "type": "text_transform"
        }
    
    def _action_validate(self, task: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate data action
        
        Args:
            task: Validation task
            context: Data and validation rules
            
        Returns:
            Validation result
        """
        data = context.get("data")
        rules = context.get("rules", [])
        
        validation_results = []
        is_valid = True
        
        for rule in rules:
            rule_type = rule.get("type")
            rule_passed = True
            message = ""
            
            if rule_type == "not_empty":
                rule_passed = bool(data)
                message = "Data is not empty" if rule_passed else "Data is empty"
            elif rule_type == "type_check":
                expected_type = rule.get("expected_type")
                rule_passed = type(data).__name__ == expected_type
                message = f"Type is {type(data).__name__}"
            
            validation_results.append({
                "rule": rule_type,
                "passed": rule_passed,
                "message": message
            })
            
            if not rule_passed:
                is_valid = False
        
        return {
            "data": data,
            "is_valid": is_valid,
            "validation_results": validation_results,
            "type": "validation"
        }
    
    def _action_generate(self, task: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate content action
        
        Args:
            task: Generation task
            context: Generation parameters
            
        Returns:
            Generated content
        """
        content_type = context.get("content_type", "text")
        parameters = context.get("parameters", {})
        
        prompt = f"""Generate {content_type} based on these parameters:
{parameters}

Task: {task}

Provide high-quality, relevant content."""
        
        generated_content = self.generate_response(prompt)
        
        return {
            "content_type": content_type,
            "generated_content": generated_content,
            "parameters": parameters,
            "type": "generation"
        }
    
    def register_action(self, action_name: str, action_func: Callable) -> None:
        """
        Register a custom action
        
        Args:
            action_name: Name of the action
            action_func: Function to execute for this action
        """
        self.registered_actions[action_name] = action_func
        log_message("INFO", self.name, f"Registered action: {action_name}")
    
    def execute_plan(self, plan: List[str]) -> List[Dict[str, Any]]:
        """
        Execute a multi-step plan
        
        Args:
            plan: List of steps to execute
            
        Returns:
            List of execution results for each step
        """
        results = []
        
        for i, step in enumerate(plan):
            log_message("INFO", self.name, f"Executing step {i+1}/{len(plan)}: {step}")
            
            result = self.process_task(step)
            results.append({
                "step_number": i + 1,
                "step": step,
                "result": result
            })
            
            # Stop if a step fails
            if result.get("status") == "failed":
                log_message("WARNING", self.name, f"Plan execution stopped at step {i+1}")
                break
        
        return results
    
    def get_execution_stats(self) -> Dict[str, Any]:
        """Get execution statistics"""
        total_executions = len(self.execution_history)
        successful = sum(1 for e in self.execution_history if e["status"] == "success")
        failed = total_executions - successful
        
        return {
            "total_executions": total_executions,
            "successful": successful,
            "failed": failed,
            "success_rate": (successful / total_executions * 100) if total_executions > 0 else 0,
            "registered_actions": list(self.registered_actions.keys()),
            "agent_status": self.get_status()
        }

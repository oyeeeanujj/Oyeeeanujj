"""
Memory Agent - Manages context, history, and information storage
"""

from typing import Dict, Any, Optional, List
from datetime import datetime
from .base_agent import BaseAgent
from core.communication_hub import CommunicationHub, MessageType
from core.config import Config
from utils.helpers import log_message, format_timestamp


class MemoryAgent(BaseAgent):
    """
    Memory Agent manages the system's memory, including context storage,
    information retrieval, and historical data management
    """
    
    def __init__(self, communication_hub: CommunicationHub, config: Config):
        system_prompt = """You are the Memory Agent in LIFE-OS, responsible for managing all system memory and context.

Your responsibilities:
1. Store important information and context
2. Retrieve relevant information when requested
3. Maintain conversation history and task records
4. Organize information for easy access
5. Summarize and consolidate memories when needed

When storing information:
- Categorize appropriately
- Add relevant tags and metadata
- Note the source and timestamp
- Identify relationships with existing memories

When retrieving information:
- Search efficiently across all stored data
- Provide relevant context
- Rank results by relevance
- Suggest related information"""
        
        super().__init__(
            name="MemoryAgent",
            role="Context and Information Management",
            communication_hub=communication_hub,
            config=config,
            system_prompt=system_prompt
        )
        
        self.short_term_memory: List[Dict[str, Any]] = []
        self.long_term_memory: Dict[str, List[Dict[str, Any]]] = {}
        self.memory_index: Dict[str, List[int]] = {}
        self.max_short_term = config.max_memory_items
    
    def process_task(self, task: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Process memory-related tasks (store, retrieve, search)
        
        Args:
            task: Task description (e.g., "store", "retrieve", "search")
            context: Context with operation details
            
        Returns:
            Dictionary with operation results
        """
        log_message("INFO", self.name, f"Processing memory task: {task}")
        
        if not context:
            return {"status": "error", "message": "Context required for memory operations"}
        
        operation = context.get("operation", "").lower()
        
        if operation == "store":
            return self.store_memory(
                content=context.get("content"),
                category=context.get("category", "general"),
                metadata=context.get("metadata", {})
            )
        elif operation == "retrieve":
            return self.retrieve_memory(
                query=context.get("query"),
                category=context.get("category")
            )
        elif operation == "search":
            return self.search_memory(
                query=context.get("query"),
                limit=context.get("limit", 5)
            )
        elif operation == "summarize":
            return self.summarize_memories(
                category=context.get("category")
            )
        else:
            return {"status": "error", "message": f"Unknown operation: {operation}"}
    
    def store_memory(self, content: Any, category: str = "general", 
                    metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Store information in memory
        
        Args:
            content: Content to store
            category: Category for organization
            metadata: Additional metadata
            
        Returns:
            Storage confirmation
        """
        memory_entry = {
            "content": content,
            "category": category,
            "timestamp": format_timestamp(),
            "metadata": metadata or {},
            "access_count": 0
        }
        
        # Add to short-term memory
        self.short_term_memory.append(memory_entry)
        
        # Manage short-term memory size
        if len(self.short_term_memory) > self.max_short_term:
            # Move oldest to long-term
            old_memory = self.short_term_memory.pop(0)
            self._move_to_long_term(old_memory)
        
        # Add to long-term memory by category
        if category not in self.long_term_memory:
            self.long_term_memory[category] = []
        self.long_term_memory[category].append(memory_entry)
        
        # Update index
        self._update_index(content, len(self.long_term_memory[category]) - 1)
        
        log_message("INFO", self.name, f"Stored memory in category: {category}")
        
        return {
            "status": "success",
            "message": "Memory stored successfully",
            "category": category,
            "timestamp": memory_entry["timestamp"]
        }
    
    def retrieve_memory(self, query: str, category: Optional[str] = None) -> Dict[str, Any]:
        """
        Retrieve memories matching a query
        
        Args:
            query: Search query
            category: Optional category filter
            
        Returns:
            Retrieved memories
        """
        results = []
        
        # Search in specified category or all categories
        categories_to_search = [category] if category else self.long_term_memory.keys()
        
        for cat in categories_to_search:
            if cat in self.long_term_memory:
                for memory in self.long_term_memory[cat]:
                    # Simple keyword matching
                    if self._matches_query(memory["content"], query):
                        memory["access_count"] += 1
                        results.append(memory)
        
        # Also search short-term memory
        for memory in self.short_term_memory:
            if category is None or memory["category"] == category:
                if self._matches_query(memory["content"], query):
                    memory["access_count"] += 1
                    results.append(memory)
        
        log_message("INFO", self.name, f"Retrieved {len(results)} memories for query: {query}")
        
        return {
            "status": "success",
            "query": query,
            "results": results,
            "count": len(results)
        }
    
    def search_memory(self, query: str, limit: int = 5) -> Dict[str, Any]:
        """
        Search across all memories with ranking
        
        Args:
            query: Search query
            limit: Maximum results to return
            
        Returns:
            Ranked search results
        """
        all_memories = self.short_term_memory.copy()
        
        for category, memories in self.long_term_memory.items():
            all_memories.extend(memories)
        
        # Score and rank results
        scored_results = []
        for memory in all_memories:
            score = self._calculate_relevance_score(memory["content"], query)
            if score > 0:
                scored_results.append({
                    "memory": memory,
                    "relevance_score": score
                })
        
        # Sort by relevance
        scored_results.sort(key=lambda x: x["relevance_score"], reverse=True)
        
        # Limit results
        top_results = scored_results[:limit]
        
        return {
            "status": "success",
            "query": query,
            "results": top_results,
            "total_matches": len(scored_results)
        }
    
    def summarize_memories(self, category: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate a summary of stored memories
        
        Args:
            category: Optional category to summarize
            
        Returns:
            Memory summary
        """
        if category and category in self.long_term_memory:
            memories_to_summarize = self.long_term_memory[category]
            context_str = f"Category: {category}"
        else:
            memories_to_summarize = self.short_term_memory
            context_str = "All recent memories"
        
        if not memories_to_summarize:
            return {
                "status": "success",
                "summary": "No memories to summarize",
                "count": 0
            }
        
        # Create summary using AI
        memory_contents = [str(m["content"]) for m in memories_to_summarize[:20]]
        prompt = f"""Summarize these memories concisely:

{chr(10).join([f"- {content}" for content in memory_contents])}

Provide a brief, coherent summary highlighting key information."""
        
        summary = self.generate_response(prompt, context=context_str)
        
        return {
            "status": "success",
            "summary": summary,
            "count": len(memories_to_summarize),
            "category": category
        }
    
    def _move_to_long_term(self, memory: Dict[str, Any]) -> None:
        """Move memory from short-term to long-term storage"""
        category = memory["category"]
        if category not in self.long_term_memory:
            self.long_term_memory[category] = []
        self.long_term_memory[category].append(memory)
    
    def _update_index(self, content: Any, position: int) -> None:
        """Update search index with new content"""
        content_str = str(content).lower()
        words = content_str.split()
        
        for word in words:
            if len(word) > 3:  # Index words longer than 3 characters
                if word not in self.memory_index:
                    self.memory_index[word] = []
                self.memory_index[word].append(position)
    
    def _matches_query(self, content: Any, query: str) -> bool:
        """Check if content matches query"""
        content_str = str(content).lower()
        query_lower = query.lower()
        return query_lower in content_str
    
    def _calculate_relevance_score(self, content: Any, query: str) -> float:
        """Calculate relevance score for search results"""
        content_str = str(content).lower()
        query_lower = query.lower()
        query_words = query_lower.split()
        
        score = 0.0
        for word in query_words:
            if word in content_str:
                score += content_str.count(word)
        
        return score
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """Get memory system statistics"""
        return {
            "short_term_count": len(self.short_term_memory),
            "long_term_categories": len(self.long_term_memory),
            "total_long_term": sum(len(memories) for memories in self.long_term_memory.values()),
            "indexed_terms": len(self.memory_index),
            "agent_status": self.get_status()
        }
    
    def clear_memory(self, category: Optional[str] = None) -> Dict[str, Any]:
        """Clear memories"""
        if category:
            if category in self.long_term_memory:
                del self.long_term_memory[category]
                return {"status": "success", "message": f"Cleared category: {category}"}
            return {"status": "error", "message": f"Category not found: {category}"}
        else:
            self.short_term_memory.clear()
            self.long_term_memory.clear()
            self.memory_index.clear()
            return {"status": "success", "message": "All memory cleared"}

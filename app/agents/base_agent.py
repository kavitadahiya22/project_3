"""
Base agent class for CrewAI penetration testing agents
"""

from crewai import Agent, Task, Crew
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import logging

class BaseAgent(ABC):
    """Base class for all penetration testing agents"""
    
    def __init__(self, name: str, role: str, goal: str, backstory: str):
        self.name = name
        self.role = role
        self.goal = goal
        self.backstory = backstory
        self.agent = None
        self.tools = []
        self.logger = logging.getLogger(f"agent.{name}")
    
    def create_agent(self) -> Agent:
        """Create the CrewAI agent"""
        self.agent = Agent(
            role=self.role,
            goal=self.goal,
            backstory=self.backstory,
            tools=self.tools,
            verbose=True,
            allow_delegation=False,
            max_iter=5
        )
        return self.agent
    
    @abstractmethod
    def get_tools(self) -> List:
        """Get the tools for this agent"""
        pass
    
    @abstractmethod
    def create_task(self, **kwargs) -> Task:
        """Create a task for this agent"""
        pass
    
    def execute_task(self, task: Task, crew: Optional[Crew] = None) -> Dict[str, Any]:
        """Execute a task"""
        try:
            if crew:
                result = crew.kickoff()
            else:
                # Create a crew with just this agent for standalone execution
                solo_crew = Crew(
                    agents=[self.agent],
                    tasks=[task],
                    verbose=True
                )
                result = solo_crew.kickoff()
            
            return {
                "success": True,
                "result": result,
                "agent": self.name
            }
        except Exception as e:
            self.logger.error(f"Task execution failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "agent": self.name
            }
    
    def __str__(self):
        return f"{self.name} Agent - {self.role}"

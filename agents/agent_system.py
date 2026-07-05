"""
AGENT SYSTEM - Deploy and manage autonomous agents
Agents can work independently on tasks
"""

import threading
import queue
import time
import uuid
from typing import List, Dict, Optional, Callable, Any
from enum import Enum
import logging
from datetime import datetime

from config import Config

logger = logging.getLogger(__name__)

class AgentStatus(Enum):
    IDLE = "idle"
    WORKING = "working"
    COMPLETED = "completed"
    FAILED = "failed"
    WAITING = "waiting"

class AgentType(Enum):
    RESEARCHER = "researcher"
    CODER = "coder"
    ANALYST = "analyst"
    EXECUTOR = "executor"
    MONITOR = "monitor"

class Agent:
    def __init__(
        self,
        agent_id: str,
        agent_type: AgentType,
        task: str,
        ai_brain: Any,
        memory_system: Any
    ):
        self.id = agent_id
        self.type = agent_type
        self.task = task
        self.status = AgentStatus.IDLE
        self.ai_brain = ai_brain
        self.memory = memory_system
        self.result = None
        self.error = None
        self.progress = 0.0
        self.sub_tasks = []
        self.created_at = datetime.now()
        self.completed_at = None
        self.thread = None
    
    def start(self):
        """Start agent execution"""
        self.status = AgentStatus.WORKING
        self.thread = threading.Thread(target=self._execute, daemon=True)
        self.thread.start()
        logger.info(f"Agent {self.id} started: {self.task}")
    
    def _execute(self):
        """Execute agent task"""
        try:
            if self.type == AgentType.RESEARCHER:
                self._research_task()
            elif self.type == AgentType.CODER:
                self._coding_task()
            elif self.type == AgentType.ANALYST:
                self._analysis_task()
            elif self.type == AgentType.EXECUTOR:
                self._execution_task()
            elif self.type == AgentType.MONITOR:
                self._monitoring_task()
            
            self.status = AgentStatus.COMPLETED
            self.completed_at = datetime.now()
            logger.info(f"Agent {self.id} completed successfully")
            
        except Exception as e:
            self.status = AgentStatus.FAILED
            self.error = str(e)
            self.completed_at = datetime.now()
            logger.error(f"Agent {self.id} failed: {e}")
    
    def _research_task(self):
        """Execute research task"""
        # Break down research into steps
        steps = [
            "Analyzing research topic",
            "Gathering information",
            "Cross-referencing sources",
            "Synthesizing findings",
            "Generating report"
        ]
        
        findings = []
        
        for i, step in enumerate(steps):
            self.progress = (i + 1) / len(steps)
            logger.info(f"Agent {self.id}: {step}")
            
            # Use AI brain to process step
            prompt = f"""Task: {self.task}
            
Current step: {step}
Previous findings: {findings}

Please complete this step and provide detailed output."""
            
            response = self.ai_brain.generate_response(prompt)
            findings.append({
                'step': step,
                'result': response
            })
            
            time.sleep(1)  # Simulate work
        
        # Store in memory
        self.memory.store_fact(
            fact=f"Research on '{self.task}' completed with {len(findings)} findings",
            category="research",
            source=self.id
        )
        
        self.result = {
            'type': 'research',
            'findings': findings,
            'summary': findings[-1]['result'] if findings else "No results"
        }
    
    def _coding_task(self):
        """Execute coding task"""
        steps = [
            "Understanding requirements",
            "Designing solution",
            "Writing code",
            "Testing",
            "Documentation"
        ]
        
        code_outputs = []
        
        for i, step in enumerate(steps):
            self.progress = (i + 1) / len(steps)
            logger.info(f"Agent {self.id}: {step}")
            
            prompt = f"""Coding Task: {self.task}

Current step: {step}
Previous outputs: {code_outputs}

Please complete this step. If writing code, provide complete, working code."""
            
            response = self.ai_brain.generate_response(prompt, max_tokens=1024)
            code_outputs.append({
                'step': step,
                'output': response
            })
            
            time.sleep(1)
        
        self.result = {
            'type': 'coding',
            'outputs': code_outputs,
            'final_code': code_outputs[-2]['output'] if len(code_outputs) > 1 else ""
        }
    
    def _analysis_task(self):
        """Execute analysis task"""
        steps = [
            "Data collection",
            "Pattern identification",
            "Statistical analysis",
            "Insight generation",
            "Recommendations"
        ]
        
        analyses = []
        
        for i, step in enumerate(steps):
            self.progress = (i + 1) / len(steps)
            
            prompt = f"""Analysis Task: {self.task}

Current step: {step}
Previous analyses: {analyses}

Provide detailed analysis for this step."""
            
            response = self.ai_brain.generate_response(prompt)
            analyses.append({
                'step': step,
                'analysis': response
            })
        
        self.result = {
            'type': 'analysis',
            'analyses': analyses,
            'conclusion': analyses[-1]['analysis'] if analyses else ""
        }
    
    def _execution_task(self):
        """Execute system commands or actions"""
        self.progress = 0.5
        
        prompt = f"""Execution Task: {self.task}

Break this down into specific executable actions.
For each action, specify:
1. The command or operation
2. Expected outcome
3. Error handling

Provide a detailed execution plan."""
        
        plan = self.ai_brain.generate_response(prompt)
        
        self.progress = 1.0
        
        self.result = {
            'type': 'execution',
            'plan': plan,
            'status': 'planned',
            'note': 'Execution plan generated. Manual approval required for actual execution.'
        }
    
    def _monitoring_task(self):
        """Execute monitoring task"""
        # This would typically run continuously
        duration = 30  # Monitor for 30 seconds
        interval = 5
        
        observations = []
        
        for i in range(0, duration, interval):
            self.progress = i / duration
            
            # Get system status
            observation = {
                'timestamp': datetime.now().isoformat(),
                'status': 'monitoring',
                'details': f"Monitoring {self.task}"
            }
            
            observations.append(observation)
            time.sleep(interval)
        
        self.result = {
            'type': 'monitoring',
            'observations': observations,
            'duration': duration
        }
    
    def get_status(self) -> Dict:
        """Get current agent status"""
        return {
            'id': self.id,
            'type': self.type.value,
            'task': self.task,
            'status': self.status.value,
            'progress': self.progress,
            'created_at': self.created_at.isoformat(),
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'error': self.error
        }

class AgentManager:
    def __init__(self, ai_brain: Any, memory_system: Any):
        self.ai_brain = ai_brain
        self.memory = memory_system
        self.agents = {}
        self.task_queue = queue.Queue()
        self.max_concurrent = Config.MAX_CONCURRENT_AGENTS
    
    def deploy_agent(
        self,
        task: str,
        agent_type: AgentType = AgentType.EXECUTOR,
        auto_start: bool = True
    ) -> str:
        """Deploy a new agent"""
        agent_id = str(uuid.uuid4())[:8]
        
        agent = Agent(
            agent_id=agent_id,
            agent_type=agent_type,
            task=task,
            ai_brain=self.ai_brain,
            memory_system=self.memory
        )
        
        self.agents[agent_id] = agent
        
        if auto_start:
            # Check if we can start immediately
            active_count = sum(
                1 for a in self.agents.values()
                if a.status == AgentStatus.WORKING
            )
            
            if active_count < self.max_concurrent:
                agent.start()
            else:
                # Queue for later
                self.task_queue.put(agent_id)
                agent.status = AgentStatus.WAITING
                logger.info(f"Agent {agent_id} queued (max concurrent reached)")
        
        return agent_id
    
    def get_agent_status(self, agent_id: str) -> Optional[Dict]:
        """Get status of specific agent"""
        if agent_id in self.agents:
            return self.agents[agent_id].get_status()
        return None
    
    def get_all_agents(self) -> List[Dict]:
        """Get status of all agents"""
        return [agent.get_status() for agent in self.agents.values()]
    
    def get_agent_result(self, agent_id: str) -> Optional[Any]:
        """Get result from completed agent"""
        if agent_id in self.agents:
            agent = self.agents[agent_id]
            if agent.status == AgentStatus.COMPLETED:
                return agent.result
        return None
    
    def wait_for_agent(self, agent_id: str, timeout: int = None) -> bool:
        """Wait for agent to complete"""
        timeout = timeout or Config.AGENT_TIMEOUT
        
        if agent_id not in self.agents:
            return False
        
        agent = self.agents[agent_id]
        if agent.thread:
            agent.thread.join(timeout=timeout)
        
        return agent.status == AgentStatus.COMPLETED
    
    def cancel_agent(self, agent_id: str) -> bool:
        """Cancel running agent"""
        if agent_id in self.agents:
            agent = self.agents[agent_id]
            agent.status = AgentStatus.FAILED
            agent.error = "Cancelled by user"
            return True
        return False
    
    def deploy_multi_agent_task(self, objective: str) -> List[str]:
        """
        Deploy multiple coordinated agents for complex objective
        """
        # Use AI to break down into sub-tasks
        prompt = f"""Complex Objective: {objective}

Break this down into 3-5 specific tasks that can be handled by different agents.
For each task, specify:
1. Task description
2. Agent type (researcher, coder, analyst, executor, monitor)
3. Dependencies (which tasks must complete first)

Provide as JSON list."""
        
        response = self.ai_brain.generate_response(prompt, max_tokens=512)
        
        # Parse tasks (simplified - real implementation would parse JSON)
        # For now, create general agents
        agent_ids = []
        
        # Deploy researcher
        agent_ids.append(self.deploy_agent(
            f"Research: {objective}",
            AgentType.RESEARCHER
        ))
        
        # Deploy analyst
        agent_ids.append(self.deploy_agent(
            f"Analyze: {objective}",
            AgentType.ANALYST
        ))
        
        # Deploy executor
        agent_ids.append(self.deploy_agent(
            f"Execute: {objective}",
            AgentType.EXECUTOR
        ))
        
        logger.info(f"Deployed {len(agent_ids)} agents for: {objective}")
        
        return agent_ids
    
    def check_queue(self):
        """Check queue and start waiting agents"""
        active_count = sum(
            1 for a in self.agents.values()
            if a.status == AgentStatus.WORKING
        )
        
        while active_count < self.max_concurrent and not self.task_queue.empty():
            agent_id = self.task_queue.get()
            if agent_id in self.agents:
                self.agents[agent_id].start()
                active_count += 1
    
    def cleanup_completed(self, max_age_hours: int = 24):
        """Remove old completed agents"""
        now = datetime.now()
        to_remove = []
        
        for agent_id, agent in self.agents.items():
            if agent.status in [AgentStatus.COMPLETED, AgentStatus.FAILED]:
                if agent.completed_at:
                    age = (now - agent.completed_at).total_seconds() / 3600
                    if age > max_age_hours:
                        to_remove.append(agent_id)
        
        for agent_id in to_remove:
            del self.agents[agent_id]
        
        if to_remove:
            logger.info(f"Cleaned up {len(to_remove)} old agents")

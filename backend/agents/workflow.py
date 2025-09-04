from typing import Dict, Any, Optional, Callable, TypedDict
from langgraph.graph import Graph, StateGraph, END
from langgraph.prebuilt import ToolExecutor
from langgraph.checkpoint import MemorySaver

from agents.data_agent import DataAgent
from agents.profile_agent import ProfileAgent
from agents.planning_agent import PlanningAgent
from agents.visualization_agent import VisualizationAgent
from agents.insights_agent import InsightsAgent
from agents.critique_agent import CritiqueAgent
from agents.debate_agent import DebateAgent
from agents.export_agent import ExportAgent


class WorkflowState(TypedDict):
    """State management for the workflow"""
    file_path: Optional[str]
    query: str
    current_agent: str
    processed_data: Dict[str, Any]
    profile_report: Dict[str, Any]
    plan: Dict[str, Any]
    selected_path: str  # "visualization" or "insights"
    original_response: Dict[str, Any]
    critique_response: Dict[str, Any]
    debate_response: Dict[str, Any]
    export_response: Dict[str, Any]
    final_output: Dict[str, Any]
    errors: list
    callback: Optional[Callable]


class AgentWorkflow:
    """Main workflow orchestrating all agents using LangGraph"""
    
    def __init__(self):
        self.data_agent = DataAgent()
        self.profile_agent = ProfileAgent()
        self.planning_agent = PlanningAgent()
        self.visualization_agent = VisualizationAgent()
        self.insights_agent = InsightsAgent()
        self.critique_agent = CritiqueAgent()
        self.debate_agent = DebateAgent()
        self.export_agent = ExportAgent()
        
        self.workflow = self._build_workflow()
        
    def _build_workflow(self) -> StateGraph:
        """Build the LangGraph workflow"""
        
        # Create the graph
        workflow = StateGraph(WorkflowState)
        
        # Add nodes for each agent
        workflow.add_node("data_agent", self._run_data_agent)
        workflow.add_node("profile_agent", self._run_profile_agent)
        workflow.add_node("planning_agent", self._run_planning_agent)
        workflow.add_node("visualization_agent", self._run_visualization_agent)
        workflow.add_node("insights_agent", self._run_insights_agent)
        workflow.add_node("critique_agent", self._run_critique_agent)
        workflow.add_node("debate_agent", self._run_debate_agent)
        workflow.add_node("export_agent", self._run_export_agent)
        
        # Define the workflow edges
        workflow.set_entry_point("data_agent")
        
        # Sequential flow: Data -> Profile -> Planning
        workflow.add_edge("data_agent", "profile_agent")
        workflow.add_edge("profile_agent", "planning_agent")
        
        # Conditional routing based on planning decision
        workflow.add_conditional_edges(
            "planning_agent",
            self._route_based_on_plan,
            {
                "visualization": "visualization_agent",
                "insights": "insights_agent"
            }
        )
        
        # Both paths lead to critique
        workflow.add_edge("visualization_agent", "critique_agent")
        workflow.add_edge("insights_agent", "critique_agent")
        
        # Critique -> Debate -> Export
        workflow.add_edge("critique_agent", "debate_agent")
        workflow.add_edge("debate_agent", "export_agent")
        
        # Export is the end
        workflow.add_edge("export_agent", END)
        
        return workflow.compile()
    
    async def _run_data_agent(self, state: WorkflowState) -> WorkflowState:
        """Execute the Data Agent"""
        try:
            result = await self.data_agent.execute(
                {
                    "file_path": state.get("file_path")
                },
                callback=state.get("callback")
            )
            
            state["processed_data"] = result.get("processed_data", {})
            state["current_agent"] = "data_agent"
            
            # Store connection statuses
            if "pinecone_status" in result:
                state["pinecone_connected"] = result["pinecone_status"]
            if "llm_status" in result:
                state["llm_connected"] = result["llm_status"]
                
        except Exception as e:
            state["errors"].append(f"Data Agent error: {str(e)}")
            
        return state
    
    async def _run_profile_agent(self, state: WorkflowState) -> WorkflowState:
        """Execute the Profile Agent"""
        try:
            result = await self.profile_agent.execute(
                {
                    "processed_data": state.get("processed_data", {})
                },
                callback=state.get("callback")
            )
            
            state["profile_report"] = result.get("profile_report", {})
            state["current_agent"] = "profile_agent"
            
        except Exception as e:
            state["errors"].append(f"Profile Agent error: {str(e)}")
            
        return state
    
    async def _run_planning_agent(self, state: WorkflowState) -> WorkflowState:
        """Execute the Planning Agent"""
        try:
            result = await self.planning_agent.execute(
                {
                    "query": state.get("query", ""),
                    "profile_report": state.get("profile_report", {}),
                    "processed_data": state.get("processed_data", {})
                },
                callback=state.get("callback")
            )
            
            state["plan"] = result.get("plan", {})
            state["selected_path"] = result.get("next_agent", "insights")
            state["current_agent"] = "planning_agent"
            
        except Exception as e:
            state["errors"].append(f"Planning Agent error: {str(e)}")
            state["selected_path"] = "insights"  # Default path
            
        return state
    
    def _route_based_on_plan(self, state: WorkflowState) -> str:
        """Determine routing based on planning agent's decision"""
        return state.get("selected_path", "insights")
    
    async def _run_visualization_agent(self, state: WorkflowState) -> WorkflowState:
        """Execute the Visualization Agent"""
        try:
            result = await self.visualization_agent.execute(
                {
                    "query": state.get("query", ""),
                    "profile_report": state.get("profile_report", {}),
                    "plan": state.get("plan", {}),
                    "processed_data": state.get("processed_data", {})
                },
                callback=state.get("callback")
            )
            
            state["original_response"] = result
            state["current_agent"] = "visualization_agent"
            
        except Exception as e:
            state["errors"].append(f"Visualization Agent error: {str(e)}")
            
        return state
    
    async def _run_insights_agent(self, state: WorkflowState) -> WorkflowState:
        """Execute the Insights Agent"""
        try:
            result = await self.insights_agent.execute(
                {
                    "query": state.get("query", ""),
                    "profile_report": state.get("profile_report", {}),
                    "processed_data": state.get("processed_data", {}),
                    "plan": state.get("plan", {})
                },
                callback=state.get("callback")
            )
            
            state["original_response"] = result
            state["current_agent"] = "insights_agent"
            
        except Exception as e:
            state["errors"].append(f"Insights Agent error: {str(e)}")
            
        return state
    
    async def _run_critique_agent(self, state: WorkflowState) -> WorkflowState:
        """Execute the Critique Agent"""
        try:
            # Determine which agent's output we're critiquing
            agent_type = state.get("selected_path", "insights")
            
            result = await self.critique_agent.execute(
                {
                    "previous_response": state.get("original_response", {}),
                    "agent_type": agent_type,
                    "query": state.get("query", "")
                },
                callback=state.get("callback")
            )
            
            state["critique_response"] = result
            state["current_agent"] = "critique_agent"
            
        except Exception as e:
            state["errors"].append(f"Critique Agent error: {str(e)}")
            
        return state
    
    async def _run_debate_agent(self, state: WorkflowState) -> WorkflowState:
        """Execute the Debate Agent"""
        try:
            result = await self.debate_agent.execute(
                {
                    "original_response": state.get("original_response", {}),
                    "critique_response": state.get("critique_response", {}),
                    "query": state.get("query", ""),
                    "agent_type": state.get("selected_path", "insights")
                },
                callback=state.get("callback")
            )
            
            state["debate_response"] = result
            state["current_agent"] = "debate_agent"
            
        except Exception as e:
            state["errors"].append(f"Debate Agent error: {str(e)}")
            
        return state
    
    async def _run_export_agent(self, state: WorkflowState) -> WorkflowState:
        """Execute the Export Agent"""
        try:
            result = await self.export_agent.execute(
                {
                    "format": "json",  # Default format, can be parameterized
                    "debate_response": state.get("debate_response", {}),
                    "original_data": state.get("processed_data", {}),
                    "query": state.get("query", "")
                },
                callback=state.get("callback")
            )
            
            state["export_response"] = result
            state["final_output"] = {
                "export": result,
                "synthesis": state.get("debate_response", {}).get("final_synthesis", ""),
                "errors": state.get("errors", [])
            }
            state["current_agent"] = "export_agent"
            
        except Exception as e:
            state["errors"].append(f"Export Agent error: {str(e)}")
            
        return state
    
    async def execute(
        self, 
        query: str,
        file_path: Optional[str] = None,
        callback: Optional[Callable] = None,
        export_format: str = "json"
    ) -> Dict[str, Any]:
        """Execute the complete workflow"""
        
        # Initialize state
        initial_state: WorkflowState = {
            "file_path": file_path,
            "query": query,
            "current_agent": "starting",
            "processed_data": {},
            "profile_report": {},
            "plan": {},
            "selected_path": "",
            "original_response": {},
            "critique_response": {},
            "debate_response": {},
            "export_response": {},
            "final_output": {},
            "errors": [],
            "callback": callback
        }
        
        try:
            # Execute the workflow
            final_state = await self.workflow.ainvoke(initial_state)
            
            # Return the final output
            return {
                "success": True,
                "final_output": final_state.get("final_output", {}),
                "selected_path": final_state.get("selected_path", ""),
                "errors": final_state.get("errors", [])
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "errors": initial_state.get("errors", [])
            }


def create_agent_workflow() -> AgentWorkflow:
    """Factory function to create the agent workflow"""
    return AgentWorkflow()
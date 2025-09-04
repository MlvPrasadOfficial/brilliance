from typing import Dict, Any, Optional, Callable
from agents.base_agent import BaseAgent
from services.ollama_service import OllamaService

class PlanningAgent(BaseAgent):
    """Agent responsible for planning whether to use visualization or insights agent"""
    
    def __init__(self):
        super().__init__("Planning Agent")
        self.llm_service = OllamaService()
        
    async def execute(self, input_data: Dict[str, Any], callback: Optional[Callable] = None) -> Dict[str, Any]:
        """Analyze query and decide next agent"""
        await self.pre_execute(callback)
        
        try:
            query = input_data.get("query", "")
            profile_report = input_data.get("profile_report", {})
            
            await self.update_status("processing", "Analyzing query intent...", callback)
            
            # Analyze query to determine intent
            intent = await self._analyze_query_intent(query, profile_report)
            
            # Decide which agent to use
            decision = await self._make_routing_decision(intent, query)
            
            # Create execution plan
            plan = await self._create_execution_plan(decision, query, profile_report)
            
            result = {
                "status": "success",
                "query": query,
                "intent": intent,
                "decision": decision,
                "plan": plan,
                "next_agent": decision["selected_agent"]
            }
            
            await self.post_execute(True, callback)
            return result
            
        except Exception as e:
            await self.post_execute(False, callback)
            return {
                "status": "error",
                "error": str(e),
                "next_agent": "insights"  # Default fallback
            }
    
    async def _analyze_query_intent(self, query: str, profile_report: Dict) -> Dict[str, Any]:
        """Analyze the user's query to understand intent"""
        
        # Keywords for visualization
        viz_keywords = [
            "chart", "graph", "plot", "visualize", "show", "display",
            "trend", "distribution", "correlation", "compare", "pattern"
        ]
        
        # Keywords for insights
        insight_keywords = [
            "analyze", "explain", "why", "what", "insights", "summary",
            "understand", "meaning", "significance", "interpret", "predict"
        ]
        
        query_lower = query.lower()
        
        viz_score = sum(1 for keyword in viz_keywords if keyword in query_lower)
        insight_score = sum(1 for keyword in insight_keywords if keyword in query_lower)
        
        # Use LLM for more sophisticated intent analysis
        llm_prompt = f"""
        Analyze this query and determine if the user wants:
        1. A visualization (chart, graph, plot)
        2. Analytical insights (explanations, interpretations, predictions)
        
        Query: {query}
        Data profile: {str(profile_report)[:500]}
        
        Respond with either "VISUALIZATION" or "INSIGHTS" and explain why.
        """
        
        try:
            llm_analysis = await self.llm_service.generate(llm_prompt)
        except:
            llm_analysis = ""
        
        return {
            "viz_score": viz_score,
            "insight_score": insight_score,
            "llm_analysis": llm_analysis,
            "primary_intent": "visualization" if viz_score > insight_score else "insights"
        }
    
    async def _make_routing_decision(self, intent: Dict, query: str) -> Dict[str, Any]:
        """Make the routing decision based on intent analysis"""
        
        primary_intent = intent.get("primary_intent", "insights")
        viz_score = intent.get("viz_score", 0)
        insight_score = intent.get("insight_score", 0)
        
        # Decision logic
        if viz_score > insight_score * 1.5:  # Strong visualization signal
            selected = "visualization"
            confidence = "high"
        elif insight_score > viz_score * 1.5:  # Strong insights signal
            selected = "insights"
            confidence = "high"
        elif "VISUALIZATION" in intent.get("llm_analysis", ""):
            selected = "visualization"
            confidence = "medium"
        elif "INSIGHTS" in intent.get("llm_analysis", ""):
            selected = "insights"
            confidence = "medium"
        else:
            # Default to insights for ambiguous cases
            selected = "insights"
            confidence = "low"
        
        return {
            "selected_agent": selected,
            "confidence": confidence,
            "reasoning": f"Based on keyword analysis (viz: {viz_score}, insights: {insight_score}) and LLM analysis"
        }
    
    async def _create_execution_plan(self, decision: Dict, query: str, profile_report: Dict) -> Dict[str, Any]:
        """Create detailed execution plan for the selected agent"""
        
        selected_agent = decision.get("selected_agent", "insights")
        
        if selected_agent == "visualization":
            plan = {
                "agent": "visualization",
                "tasks": [
                    "Determine appropriate chart type based on data",
                    "Extract relevant data for visualization",
                    "Configure chart parameters",
                    "Generate visualization configuration"
                ],
                "expected_output": "Chart configuration and data",
                "parameters": {
                    "chart_types": self._suggest_chart_types(profile_report),
                    "focus_areas": self._identify_focus_areas(query)
                }
            }
        else:
            plan = {
                "agent": "insights",
                "tasks": [
                    "Perform statistical analysis",
                    "Identify patterns and anomalies",
                    "Generate narrative insights",
                    "Provide recommendations"
                ],
                "expected_output": "Analytical insights and recommendations",
                "parameters": {
                    "analysis_depth": "comprehensive",
                    "focus_areas": self._identify_focus_areas(query)
                }
            }
        
        return plan
    
    def _suggest_chart_types(self, profile_report: Dict) -> list:
        """Suggest appropriate chart types based on data profile"""
        suggestions = []
        
        if "data_shape" in profile_report:
            columns = profile_report.get("data_shape", {}).get("columns", 0)
            if columns >= 2:
                suggestions.extend(["line", "bar", "scatter"])
            if columns >= 3:
                suggestions.append("bubble")
        
        if "text_statistics" in profile_report:
            suggestions.append("wordcloud")
        
        if "structure" in profile_report:
            suggestions.extend(["tree", "network"])
        
        return suggestions if suggestions else ["bar", "line", "pie"]
    
    def _identify_focus_areas(self, query: str) -> list:
        """Identify specific areas to focus on from the query"""
        focus_areas = []
        
        # Time-related
        if any(word in query.lower() for word in ["trend", "time", "period", "date"]):
            focus_areas.append("temporal_analysis")
        
        # Comparison
        if any(word in query.lower() for word in ["compare", "versus", "difference"]):
            focus_areas.append("comparison")
        
        # Distribution
        if any(word in query.lower() for word in ["distribution", "spread", "range"]):
            focus_areas.append("distribution")
        
        # Correlation
        if any(word in query.lower() for word in ["correlation", "relationship", "impact"]):
            focus_areas.append("correlation")
        
        return focus_areas if focus_areas else ["general"]
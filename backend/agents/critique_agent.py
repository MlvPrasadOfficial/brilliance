from typing import Dict, Any, Optional, Callable, List
import json

from agents.base_agent import BaseAgent
from services.ollama_service import OllamaService

class CritiqueAgent(BaseAgent):
    """Agent responsible for critiquing the output from visualization or insights agent"""
    
    def __init__(self):
        super().__init__("Critique Agent")
        self.llm_service = OllamaService()
        
    async def execute(self, input_data: Dict[str, Any], callback: Optional[Callable] = None) -> Dict[str, Any]:
        """Critique the previous agent's response"""
        await self.pre_execute(callback)
        
        try:
            previous_response = input_data.get("previous_response", {})
            agent_type = input_data.get("agent_type", "unknown")
            query = input_data.get("query", "")
            
            await self.update_status("processing", "Analyzing previous response...", callback)
            analysis = await self._analyze_response(previous_response, agent_type)
            
            await self.update_status("processing", "Identifying strengths...", callback)
            strengths = await self._identify_strengths(previous_response, agent_type, analysis)
            
            await self.update_status("processing", "Identifying weaknesses...", callback)
            weaknesses = await self._identify_weaknesses(previous_response, agent_type, analysis)
            
            await self.update_status("processing", "Generating improvement suggestions...", callback)
            improvements = await self._generate_improvements(weaknesses, previous_response)
            
            await self.update_status("processing", "Creating critique summary...", callback)
            critique_summary = await self._generate_critique_summary(
                strengths, weaknesses, improvements, query
            )
            
            result = {
                "status": "success",
                "analysis": analysis,
                "strengths": strengths,
                "weaknesses": weaknesses,
                "improvements": improvements,
                "critique_summary": critique_summary,
                "quality_score": self._calculate_quality_score(strengths, weaknesses),
                "recommendation": self._generate_recommendation(analysis, improvements)
            }
            
            await self.post_execute(True, callback)
            return result
            
        except Exception as e:
            await self.post_execute(False, callback)
            return {
                "status": "error",
                "error": str(e)
            }
    
    async def _analyze_response(self, response: Dict, agent_type: str) -> Dict[str, Any]:
        """Analyze the structure and content of the response"""
        
        analysis = {
            "completeness": self._check_completeness(response, agent_type),
            "accuracy_indicators": self._check_accuracy_indicators(response),
            "clarity": self._assess_clarity(response),
            "relevance": self._assess_relevance(response),
            "technical_quality": self._assess_technical_quality(response, agent_type)
        }
        
        return analysis
    
    def _check_completeness(self, response: Dict, agent_type: str) -> Dict[str, Any]:
        """Check if the response is complete"""
        
        required_fields = {
            "visualization": ["chart_type", "chart_config", "viz_data"],
            "insights": ["statistical_analysis", "narrative_insights", "recommendations"]
        }
        
        fields = required_fields.get(agent_type, [])
        present_fields = [f for f in fields if f in response]
        missing_fields = [f for f in fields if f not in response]
        
        return {
            "score": len(present_fields) / len(fields) if fields else 1.0,
            "present_fields": present_fields,
            "missing_fields": missing_fields,
            "is_complete": len(missing_fields) == 0
        }
    
    def _check_accuracy_indicators(self, response: Dict) -> Dict[str, Any]:
        """Check indicators of accuracy in the response"""
        
        indicators = {
            "has_confidence_score": "confidence_score" in response,
            "has_error_handling": "error" not in response or response.get("status") != "error",
            "has_data_validation": any(k for k in response.keys() if "validation" in k.lower()),
            "has_source_references": any(k for k in response.keys() if "source" in k.lower() or "reference" in k.lower())
        }
        
        score = sum(1 for v in indicators.values() if v) / len(indicators)
        
        return {
            "score": score,
            "indicators": indicators
        }
    
    def _assess_clarity(self, response: Dict) -> Dict[str, Any]:
        """Assess the clarity of the response"""
        
        clarity_checks = {
            "has_summary": any(k for k in response.keys() if "summary" in k.lower()),
            "has_structured_output": isinstance(response, dict) and len(response) > 0,
            "has_explanations": any(k for k in response.keys() if "insight" in k.lower() or "explanation" in k.lower()),
            "has_recommendations": "recommendations" in response
        }
        
        score = sum(1 for v in clarity_checks.values() if v) / len(clarity_checks)
        
        return {
            "score": score,
            "checks": clarity_checks
        }
    
    def _assess_relevance(self, response: Dict) -> Dict[str, Any]:
        """Assess the relevance of the response"""
        
        # Basic relevance assessment
        relevance_score = 0.7  # Base score
        
        if response.get("status") == "success":
            relevance_score += 0.1
        
        if "insights" in response or "chart_config" in response:
            relevance_score += 0.1
        
        if "recommendations" in response:
            relevance_score += 0.1
        
        return {
            "score": min(relevance_score, 1.0),
            "has_actionable_content": "recommendations" in response or "next_steps" in response
        }
    
    def _assess_technical_quality(self, response: Dict, agent_type: str) -> Dict[str, Any]:
        """Assess technical quality of the response"""
        
        quality_metrics = {}
        
        if agent_type == "visualization":
            quality_metrics = {
                "has_valid_chart_type": response.get("chart_type") in ["line", "bar", "pie", "scatter"],
                "has_data": "viz_data" in response and response["viz_data"],
                "has_config": "chart_config" in response,
                "has_insights": "insights" in response
            }
        elif agent_type == "insights":
            quality_metrics = {
                "has_statistical_analysis": "statistical_analysis" in response,
                "has_narrative": "narrative_insights" in response,
                "has_patterns": "patterns_anomalies" in response,
                "has_recommendations": "recommendations" in response and len(response["recommendations"]) > 0
            }
        
        score = sum(1 for v in quality_metrics.values() if v) / len(quality_metrics) if quality_metrics else 0.5
        
        return {
            "score": score,
            "metrics": quality_metrics
        }
    
    async def _identify_strengths(self, response: Dict, agent_type: str, analysis: Dict) -> List[str]:
        """Identify strengths in the response"""
        
        strengths = []
        
        if analysis["completeness"]["is_complete"]:
            strengths.append("Response contains all required fields")
        
        if analysis["accuracy_indicators"]["score"] > 0.7:
            strengths.append("Good accuracy indicators present")
        
        if analysis["clarity"]["score"] > 0.7:
            strengths.append("Clear and well-structured output")
        
        if analysis["relevance"]["score"] > 0.8:
            strengths.append("Highly relevant to the query")
        
        if analysis["technical_quality"]["score"] > 0.8:
            strengths.append(f"Excellent technical quality for {agent_type} analysis")
        
        # Agent-specific strengths
        if agent_type == "visualization" and "chart_config" in response:
            strengths.append("Proper visualization configuration provided")
        
        if agent_type == "insights" and "recommendations" in response:
            if len(response["recommendations"]) > 3:
                strengths.append("Comprehensive recommendations provided")
        
        return strengths if strengths else ["Basic requirements met"]
    
    async def _identify_weaknesses(self, response: Dict, agent_type: str, analysis: Dict) -> List[str]:
        """Identify weaknesses in the response"""
        
        weaknesses = []
        
        if not analysis["completeness"]["is_complete"]:
            missing = analysis["completeness"]["missing_fields"]
            weaknesses.append(f"Missing required fields: {', '.join(missing)}")
        
        if analysis["accuracy_indicators"]["score"] < 0.5:
            weaknesses.append("Lacks sufficient accuracy indicators")
        
        if analysis["clarity"]["score"] < 0.5:
            weaknesses.append("Output lacks clarity and structure")
        
        if analysis["relevance"]["score"] < 0.6:
            weaknesses.append("Response may not be fully relevant to the query")
        
        if analysis["technical_quality"]["score"] < 0.6:
            weaknesses.append("Technical quality could be improved")
        
        # Agent-specific weaknesses
        if agent_type == "visualization":
            if "viz_data" in response and not response["viz_data"]:
                weaknesses.append("Visualization data is empty or invalid")
        
        if agent_type == "insights":
            if "narrative_insights" in response and len(response.get("narrative_insights", "")) < 100:
                weaknesses.append("Narrative insights are too brief")
        
        return weaknesses if weaknesses else []
    
    async def _generate_improvements(self, weaknesses: List[str], response: Dict) -> List[Dict[str, str]]:
        """Generate specific improvement suggestions"""
        
        improvements = []
        
        for weakness in weaknesses:
            if "Missing required fields" in weakness:
                improvements.append({
                    "issue": weakness,
                    "suggestion": "Ensure all required fields are populated with relevant data",
                    "priority": "high"
                })
            
            elif "accuracy indicators" in weakness:
                improvements.append({
                    "issue": weakness,
                    "suggestion": "Add confidence scores, data validation, and source references",
                    "priority": "medium"
                })
            
            elif "lacks clarity" in weakness:
                improvements.append({
                    "issue": weakness,
                    "suggestion": "Restructure output with clear sections and summaries",
                    "priority": "medium"
                })
            
            elif "not be fully relevant" in weakness:
                improvements.append({
                    "issue": weakness,
                    "suggestion": "Better align response with user query intent",
                    "priority": "high"
                })
            
            elif "Technical quality" in weakness:
                improvements.append({
                    "issue": weakness,
                    "suggestion": "Enhance data processing and analysis algorithms",
                    "priority": "medium"
                })
        
        # General improvements
        improvements.extend([
            {
                "issue": "General enhancement",
                "suggestion": "Consider adding more context and explanations",
                "priority": "low"
            },
            {
                "issue": "User experience",
                "suggestion": "Include interactive elements or drill-down capabilities",
                "priority": "low"
            }
        ])
        
        return improvements[:5]  # Return top 5 improvements
    
    async def _generate_critique_summary(
        self, 
        strengths: List[str],
        weaknesses: List[str],
        improvements: List[Dict],
        query: str
    ) -> str:
        """Generate a comprehensive critique summary using LLM"""
        
        prompt = f"""
        Generate a professional critique summary based on:
        
        Original Query: {query}
        
        Strengths:
        {json.dumps(strengths, indent=2)}
        
        Weaknesses:
        {json.dumps(weaknesses, indent=2)}
        
        Suggested Improvements:
        {json.dumps(improvements, indent=2)}
        
        Provide a balanced, constructive critique that:
        1. Acknowledges what was done well
        2. Identifies areas for improvement
        3. Suggests specific next steps
        4. Maintains a professional, helpful tone
        """
        
        try:
            summary = await self.llm_service.generate(prompt)
            return summary
        except:
            # Fallback summary
            return self._generate_fallback_summary(strengths, weaknesses, improvements)
    
    def _calculate_quality_score(self, strengths: List[str], weaknesses: List[str]) -> float:
        """Calculate overall quality score"""
        
        # Weight strengths positively and weaknesses negatively
        strength_score = len(strengths) * 0.2
        weakness_penalty = len(weaknesses) * 0.15
        
        base_score = 0.5
        final_score = base_score + strength_score - weakness_penalty
        
        return max(0.0, min(1.0, final_score))
    
    def _generate_recommendation(self, analysis: Dict, improvements: List[Dict]) -> str:
        """Generate final recommendation based on critique"""
        
        avg_score = sum([
            analysis["completeness"]["score"],
            analysis["accuracy_indicators"]["score"],
            analysis["clarity"]["score"],
            analysis["relevance"]["score"],
            analysis["technical_quality"]["score"]
        ]) / 5
        
        if avg_score > 0.8:
            return "Response is excellent. Minor refinements could enhance it further."
        elif avg_score > 0.6:
            return "Response is good but would benefit from the suggested improvements."
        elif avg_score > 0.4:
            return "Response needs significant improvements. Focus on high-priority issues."
        else:
            return "Response requires major revisions. Consider regenerating with better parameters."
    
    def _generate_fallback_summary(
        self, 
        strengths: List[str],
        weaknesses: List[str],
        improvements: List[Dict]
    ) -> str:
        """Generate fallback summary when LLM is unavailable"""
        
        summary = ["## Critique Summary\n"]
        
        summary.append("### Strengths")
        for strength in strengths:
            summary.append(f"- {strength}")
        
        if weaknesses:
            summary.append("\n### Areas for Improvement")
            for weakness in weaknesses:
                summary.append(f"- {weakness}")
        
        summary.append("\n### Recommendations")
        for imp in improvements[:3]:
            summary.append(f"- {imp['suggestion']} (Priority: {imp['priority']})")
        
        return "\n".join(summary)
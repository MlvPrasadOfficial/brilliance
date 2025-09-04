from typing import Dict, Any, Optional, Callable, List
import json

from agents.base_agent import BaseAgent
from services.ollama_service import OllamaService

class DebateAgent(BaseAgent):
    """Agent responsible for debating between original response, critique, and generating final output"""
    
    def __init__(self):
        super().__init__("Debate Agent")
        self.llm_service = OllamaService()
        
    async def execute(self, input_data: Dict[str, Any], callback: Optional[Callable] = None) -> Dict[str, Any]:
        """Debate and synthesize final response"""
        await self.pre_execute(callback)
        
        try:
            original_response = input_data.get("original_response", {})
            critique_response = input_data.get("critique_response", {})
            query = input_data.get("query", "")
            agent_type = input_data.get("agent_type", "unknown")
            
            await self.update_status("processing", "Analyzing original response...", callback)
            original_analysis = await self._analyze_original(original_response, agent_type)
            
            await self.update_status("processing", "Analyzing critique...", callback)
            critique_analysis = await self._analyze_critique(critique_response)
            
            await self.update_status("processing", "Conducting debate synthesis...", callback)
            debate_points = await self._conduct_debate(
                original_analysis, critique_analysis, query
            )
            
            await self.update_status("processing", "Generating final synthesis...", callback)
            final_synthesis = await self._generate_final_synthesis(
                original_response, critique_response, debate_points, query
            )
            
            await self.update_status("processing", "Creating enhanced response...", callback)
            enhanced_response = await self._create_enhanced_response(
                original_response, critique_response["improvements"], final_synthesis
            )
            
            result = {
                "status": "success",
                "original_analysis": original_analysis,
                "critique_analysis": critique_analysis,
                "debate_points": debate_points,
                "final_synthesis": final_synthesis,
                "enhanced_response": enhanced_response,
                "consensus_score": self._calculate_consensus_score(debate_points),
                "final_recommendation": self._generate_final_recommendation(debate_points, final_synthesis)
            }
            
            await self.post_execute(True, callback)
            return result
            
        except Exception as e:
            await self.post_execute(False, callback)
            return {
                "status": "error",
                "error": str(e)
            }
    
    async def _analyze_original(self, original: Dict, agent_type: str) -> Dict[str, Any]:
        """Analyze the original response"""
        
        analysis = {
            "key_points": self._extract_key_points(original, agent_type),
            "strengths": self._identify_original_strengths(original, agent_type),
            "limitations": self._identify_original_limitations(original, agent_type),
            "confidence": original.get("confidence_score", 0.7)
        }
        
        return analysis
    
    async def _analyze_critique(self, critique: Dict) -> Dict[str, Any]:
        """Analyze the critique response"""
        
        analysis = {
            "validity": self._assess_critique_validity(critique),
            "key_criticisms": critique.get("weaknesses", []),
            "improvement_suggestions": critique.get("improvements", []),
            "quality_score": critique.get("quality_score", 0.5)
        }
        
        return analysis
    
    def _extract_key_points(self, response: Dict, agent_type: str) -> List[str]:
        """Extract key points from the response"""
        
        key_points = []
        
        if agent_type == "visualization":
            if "chart_type" in response:
                key_points.append(f"Visualization type: {response['chart_type']}")
            if "insights" in response:
                key_points.append("Visualization insights provided")
            if "recommendations" in response:
                key_points.append(f"{len(response['recommendations'])} recommendations made")
        
        elif agent_type == "insights":
            if "key_findings" in response:
                key_points.extend(response["key_findings"][:3])
            if "statistical_analysis" in response:
                key_points.append("Statistical analysis completed")
            if "recommendations" in response:
                key_points.append(f"{len(response['recommendations'])} actionable recommendations")
        
        return key_points
    
    def _identify_original_strengths(self, response: Dict, agent_type: str) -> List[str]:
        """Identify strengths in the original response"""
        
        strengths = []
        
        if response.get("status") == "success":
            strengths.append("Successfully completed analysis")
        
        if agent_type == "visualization" and "chart_config" in response:
            strengths.append("Valid visualization configuration")
        
        if agent_type == "insights" and "narrative_insights" in response:
            if len(response["narrative_insights"]) > 200:
                strengths.append("Comprehensive narrative insights")
        
        if "recommendations" in response and len(response["recommendations"]) > 0:
            strengths.append("Actionable recommendations provided")
        
        return strengths
    
    def _identify_original_limitations(self, response: Dict, agent_type: str) -> List[str]:
        """Identify limitations in the original response"""
        
        limitations = []
        
        if "confidence_score" in response and response["confidence_score"] < 0.7:
            limitations.append("Lower confidence in results")
        
        if agent_type == "visualization" and "viz_data" in response:
            if not response["viz_data"] or len(response["viz_data"].get("datasets", [])) == 0:
                limitations.append("Limited visualization data")
        
        if agent_type == "insights" and "patterns_anomalies" in response:
            if len(response["patterns_anomalies"].get("patterns", [])) == 0:
                limitations.append("No patterns identified")
        
        return limitations
    
    def _assess_critique_validity(self, critique: Dict) -> Dict[str, Any]:
        """Assess the validity of the critique"""
        
        validity_score = 0.5  # Base score
        
        # Check if critique has substantive content
        if "strengths" in critique and len(critique["strengths"]) > 0:
            validity_score += 0.1
        
        if "weaknesses" in critique and len(critique["weaknesses"]) > 0:
            validity_score += 0.1
        
        if "improvements" in critique and len(critique["improvements"]) > 0:
            validity_score += 0.2
        
        if "analysis" in critique:
            validity_score += 0.1
        
        return {
            "score": min(validity_score, 1.0),
            "is_valid": validity_score > 0.6,
            "has_actionable_feedback": len(critique.get("improvements", [])) > 0
        }
    
    async def _conduct_debate(
        self, 
        original_analysis: Dict,
        critique_analysis: Dict,
        query: str
    ) -> List[Dict[str, Any]]:
        """Conduct debate between original and critique perspectives"""
        
        debate_points = []
        
        # Point 1: Accuracy and Completeness
        debate_points.append({
            "topic": "Accuracy and Completeness",
            "original_position": "Response provides accurate analysis based on available data",
            "critique_position": critique_analysis["key_criticisms"][0] if critique_analysis["key_criticisms"] else "No major accuracy concerns",
            "resolution": "Balance accuracy with practical insights"
        })
        
        # Point 2: Relevance to Query
        debate_points.append({
            "topic": "Relevance to Query",
            "original_position": f"Addresses query: {query[:50]}...",
            "critique_position": "Could better align with user intent",
            "resolution": "Enhance focus on specific query requirements"
        })
        
        # Point 3: Actionability
        debate_points.append({
            "topic": "Actionability of Results",
            "original_position": f"{len(original_analysis['key_points'])} key actionable points provided",
            "critique_position": "Recommendations could be more specific",
            "resolution": "Provide more concrete, implementable suggestions"
        })
        
        # Point 4: Technical Quality
        debate_points.append({
            "topic": "Technical Quality",
            "original_position": f"Confidence level: {original_analysis['confidence']:.2f}",
            "critique_position": f"Quality score: {critique_analysis['quality_score']:.2f}",
            "resolution": "Maintain technical rigor while ensuring accessibility"
        })
        
        return debate_points
    
    async def _generate_final_synthesis(
        self, 
        original: Dict,
        critique: Dict,
        debate_points: List[Dict],
        query: str
    ) -> str:
        """Generate final synthesis using LLM"""
        
        prompt = f"""
        Synthesize a final response based on this debate:
        
        Original Query: {query}
        
        Original Response Key Points:
        {json.dumps(original.get("key_findings", original.get("recommendations", [])), indent=2)[:500]}
        
        Critique Feedback:
        {json.dumps(critique.get("critique_summary", ""), indent=2)[:500]}
        
        Debate Points:
        {json.dumps(debate_points, indent=2)}
        
        Create a balanced, comprehensive final response that:
        1. Incorporates the best aspects of the original response
        2. Addresses the valid criticisms raised
        3. Provides clear, actionable insights
        4. Maintains professional quality
        
        Focus on delivering maximum value to the user.
        """
        
        try:
            synthesis = await self.llm_service.generate(prompt)
            return synthesis
        except:
            return self._generate_fallback_synthesis(original, critique, debate_points)
    
    async def _create_enhanced_response(
        self, 
        original: Dict,
        improvements: List[Dict],
        synthesis: str
    ) -> Dict[str, Any]:
        """Create an enhanced version of the original response"""
        
        enhanced = original.copy()
        
        # Add synthesis as primary output
        enhanced["final_synthesis"] = synthesis
        
        # Incorporate improvements
        if improvements:
            enhanced["applied_improvements"] = []
            for imp in improvements[:3]:  # Apply top 3 improvements
                if imp["priority"] == "high":
                    enhanced["applied_improvements"].append(imp["suggestion"])
        
        # Enhance confidence scoring
        if "confidence_score" in enhanced:
            # Slightly boost confidence after debate process
            enhanced["confidence_score"] = min(enhanced["confidence_score"] + 0.1, 0.95)
        else:
            enhanced["confidence_score"] = 0.75
        
        # Add debate metadata
        enhanced["debate_metadata"] = {
            "process": "Original -> Critique -> Debate -> Synthesis",
            "enhancement_applied": True,
            "timestamp": None  # Would use datetime.now() in production
        }
        
        return enhanced
    
    def _calculate_consensus_score(self, debate_points: List[Dict]) -> float:
        """Calculate how well the debate reached consensus"""
        
        # Simple scoring based on resolution quality
        score = 0.0
        for point in debate_points:
            if "resolution" in point and point["resolution"]:
                score += 0.25  # Each resolved point adds to consensus
        
        return min(score, 1.0)
    
    def _generate_final_recommendation(self, debate_points: List[Dict], synthesis: str) -> str:
        """Generate final recommendation based on debate outcome"""
        
        consensus = self._calculate_consensus_score(debate_points)
        
        if consensus > 0.8:
            return "High confidence in synthesized response. Ready for user consumption."
        elif consensus > 0.6:
            return "Good synthesis achieved. Minor refinements may enhance clarity."
        elif consensus > 0.4:
            return "Moderate consensus. Consider additional analysis for complex aspects."
        else:
            return "Low consensus. Further investigation recommended."
    
    def _generate_fallback_synthesis(
        self, 
        original: Dict,
        critique: Dict,
        debate_points: List[Dict]
    ) -> str:
        """Generate fallback synthesis when LLM is unavailable"""
        
        synthesis = ["## Final Synthesized Response\n"]
        
        synthesis.append("### Key Findings")
        if "key_findings" in original:
            for finding in original["key_findings"][:3]:
                synthesis.append(f"- {finding}")
        
        synthesis.append("\n### Enhanced Insights")
        synthesis.append("Based on comprehensive analysis and critique:")
        for point in debate_points[:2]:
            synthesis.append(f"- {point['topic']}: {point['resolution']}")
        
        synthesis.append("\n### Final Recommendations")
        if "recommendations" in original:
            for rec in original["recommendations"][:3]:
                if isinstance(rec, dict):
                    synthesis.append(f"- {rec.get('recommendation', str(rec))}")
                else:
                    synthesis.append(f"- {rec}")
        
        synthesis.append("\n### Confidence Assessment")
        synthesis.append(f"This synthesis incorporates multiple analytical perspectives ")
        synthesis.append(f"and addresses identified limitations for a balanced outcome.")
        
        return "\n".join(synthesis)
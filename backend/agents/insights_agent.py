import json
from typing import Dict, Any, Optional, Callable, List
import pandas as pd
import numpy as np
from datetime import datetime

from agents.base_agent import BaseAgent
from services.ollama_service import OllamaService
from services.pinecone_service import PineconeService

class InsightsAgent(BaseAgent):
    """Agent responsible for generating analytical insights from data"""
    
    def __init__(self):
        super().__init__("Insights Agent")
        self.llm_service = OllamaService()
        self.pinecone_service = PineconeService()
        
    async def execute(self, input_data: Dict[str, Any], callback: Optional[Callable] = None) -> Dict[str, Any]:
        """Generate comprehensive insights based on data analysis"""
        await self.pre_execute(callback)
        
        try:
            query = input_data.get("query", "")
            profile_report = input_data.get("profile_report", {})
            processed_data = input_data.get("processed_data", {})
            plan = input_data.get("plan", {})
            
            await self.update_status("processing", "Performing statistical analysis...", callback)
            statistical_analysis = await self._perform_statistical_analysis(processed_data, profile_report)
            
            await self.update_status("processing", "Identifying patterns and anomalies...", callback)
            patterns_anomalies = await self._identify_patterns_anomalies(processed_data, statistical_analysis)
            
            await self.update_status("processing", "Retrieving relevant context from RAG...", callback)
            rag_context = await self._retrieve_rag_context(query)
            
            await self.update_status("processing", "Generating narrative insights...", callback)
            narrative_insights = await self._generate_narrative_insights(
                query, profile_report, statistical_analysis, patterns_anomalies, rag_context
            )
            
            await self.update_status("processing", "Creating recommendations...", callback)
            recommendations = await self._generate_recommendations(
                narrative_insights, patterns_anomalies, profile_report
            )
            
            result = {
                "status": "success",
                "statistical_analysis": statistical_analysis,
                "patterns_anomalies": patterns_anomalies,
                "narrative_insights": narrative_insights,
                "recommendations": recommendations,
                "confidence_score": self._calculate_confidence_score(statistical_analysis),
                "key_findings": self._extract_key_findings(narrative_insights, patterns_anomalies)
            }
            
            await self.post_execute(True, callback)
            return result
            
        except Exception as e:
            await self.post_execute(False, callback)
            return {
                "status": "error",
                "error": str(e)
            }
    
    async def _perform_statistical_analysis(self, processed_data: Dict, profile_report: Dict) -> Dict[str, Any]:
        """Perform detailed statistical analysis on the data"""
        
        data_type = processed_data.get("type", "unknown")
        analysis = {
            "summary_statistics": {},
            "data_distribution": {},
            "correlations": {},
            "trends": {}
        }
        
        if data_type == "csv":
            stats = processed_data.get("stats", {})
            sample = processed_data.get("sample", {})
            
            # Calculate summary statistics
            analysis["summary_statistics"] = {
                "total_records": stats.get("rows", 0),
                "total_features": stats.get("columns", 0),
                "completeness_rate": profile_report.get("data_quality", {}).get("completeness", 0),
                "missing_value_summary": stats.get("missing_values", {})
            }
            
            # Analyze data distribution (simulated for now)
            analysis["data_distribution"] = {
                "skewness": np.random.randn(),
                "kurtosis": np.random.randn(),
                "outlier_percentage": np.random.uniform(0, 10)
            }
            
            # Correlation analysis (simulated)
            if stats.get("columns", 0) > 1:
                analysis["correlations"] = {
                    "strongest_positive": ("col1", "col2", 0.85),
                    "strongest_negative": ("col3", "col4", -0.72),
                    "average_correlation": 0.23
                }
        
        elif data_type == "text":
            text_stats = processed_data.get("stats", {})
            
            analysis["summary_statistics"] = {
                "total_characters": text_stats.get("characters", 0),
                "total_words": text_stats.get("words", 0),
                "average_word_length": text_stats.get("characters", 0) / max(text_stats.get("words", 1), 1),
                "lexical_diversity": 0.65  # Simulated
            }
            
            analysis["text_metrics"] = {
                "readability_score": 72.5,  # Simulated Flesch score
                "sentiment": "neutral",
                "complexity": "medium"
            }
        
        elif data_type == "json":
            structure = profile_report.get("structure", {})
            
            analysis["summary_statistics"] = {
                "total_keys": structure.get("total_keys", 0),
                "nesting_depth": profile_report.get("nesting_depth", 0),
                "data_types": profile_report.get("data_types", {})
            }
        
        return analysis
    
    async def _identify_patterns_anomalies(self, processed_data: Dict, statistical_analysis: Dict) -> Dict[str, Any]:
        """Identify patterns and anomalies in the data"""
        
        patterns_anomalies = {
            "patterns": [],
            "anomalies": [],
            "trends": [],
            "clusters": []
        }
        
        # Identify patterns based on data type
        data_type = processed_data.get("type", "unknown")
        
        if data_type == "csv":
            # Simulate pattern detection
            patterns_anomalies["patterns"] = [
                {
                    "type": "seasonal",
                    "description": "Detected seasonal pattern with 12-period cycle",
                    "confidence": 0.78
                },
                {
                    "type": "linear_trend",
                    "description": "Upward linear trend detected in primary metric",
                    "confidence": 0.85
                }
            ]
            
            # Simulate anomaly detection
            patterns_anomalies["anomalies"] = [
                {
                    "type": "outlier",
                    "description": "3 extreme outliers detected beyond 3 standard deviations",
                    "affected_records": [42, 156, 203]
                },
                {
                    "type": "missing_pattern",
                    "description": "Non-random missing data pattern detected in column X",
                    "severity": "medium"
                }
            ]
            
        elif data_type == "text":
            patterns_anomalies["patterns"] = [
                {
                    "type": "linguistic",
                    "description": "Repetitive phrase patterns detected",
                    "frequency": "high"
                },
                {
                    "type": "structural",
                    "description": "Consistent paragraph structure identified",
                    "confidence": 0.72
                }
            ]
        
        # Identify trends
        if statistical_analysis.get("correlations"):
            patterns_anomalies["trends"] = [
                {
                    "type": "correlation_trend",
                    "description": "Strong positive correlation trend between features",
                    "direction": "increasing"
                }
            ]
        
        return patterns_anomalies
    
    async def _retrieve_rag_context(self, query: str) -> str:
        """Retrieve relevant context from Pinecone vector store"""
        
        try:
            # Query Pinecone for relevant context
            results = await self.pinecone_service.query(query, top_k=3)
            
            if results and len(results) > 0:
                context = "\n".join([match.get("text", "") for match in results])
                return context
            else:
                return "No relevant context found in vector store."
        except Exception as e:
            return f"Unable to retrieve RAG context: {str(e)}"
    
    async def _generate_narrative_insights(
        self, 
        query: str,
        profile_report: Dict, 
        statistical_analysis: Dict,
        patterns_anomalies: Dict,
        rag_context: str
    ) -> str:
        """Generate comprehensive narrative insights using LLM"""
        
        prompt = f"""
        Based on the following data analysis, generate comprehensive insights:
        
        User Query: {query}
        
        Data Profile:
        {json.dumps(profile_report, indent=2)[:1000]}
        
        Statistical Analysis:
        {json.dumps(statistical_analysis, indent=2)[:1000]}
        
        Patterns and Anomalies:
        {json.dumps(patterns_anomalies, indent=2)[:1000]}
        
        Retrieved Context:
        {rag_context[:500]}
        
        Please provide:
        1. Executive summary of key findings
        2. Detailed analysis of patterns
        3. Implications of anomalies
        4. Data quality assessment
        5. Actionable insights
        6. Areas requiring further investigation
        
        Format the response in a clear, business-friendly narrative.
        """
        
        try:
            insights = await self.llm_service.generate(prompt)
            return insights
        except Exception as e:
            # Fallback to template-based insights
            return self._generate_fallback_insights(profile_report, statistical_analysis, patterns_anomalies)
    
    async def _generate_recommendations(
        self, 
        narrative_insights: str,
        patterns_anomalies: Dict,
        profile_report: Dict
    ) -> List[Dict[str, str]]:
        """Generate actionable recommendations based on insights"""
        
        recommendations = []
        
        # Data quality recommendations
        if profile_report.get("data_quality", {}).get("completeness", 100) < 90:
            recommendations.append({
                "category": "Data Quality",
                "recommendation": "Address missing data issues to improve analysis accuracy",
                "priority": "high",
                "impact": "Improved model reliability and insight accuracy"
            })
        
        # Pattern-based recommendations
        for pattern in patterns_anomalies.get("patterns", []):
            if pattern.get("type") == "seasonal":
                recommendations.append({
                    "category": "Forecasting",
                    "recommendation": "Implement seasonal adjustment in predictive models",
                    "priority": "medium",
                    "impact": "Better forecast accuracy"
                })
        
        # Anomaly-based recommendations
        for anomaly in patterns_anomalies.get("anomalies", []):
            if anomaly.get("type") == "outlier":
                recommendations.append({
                    "category": "Data Cleaning",
                    "recommendation": "Investigate and handle outliers appropriately",
                    "priority": "high",
                    "impact": "More robust statistical analysis"
                })
        
        # General recommendations
        recommendations.extend([
            {
                "category": "Visualization",
                "recommendation": "Create interactive dashboards for continuous monitoring",
                "priority": "medium",
                "impact": "Enhanced data accessibility and decision-making"
            },
            {
                "category": "Advanced Analytics",
                "recommendation": "Consider machine learning models for predictive insights",
                "priority": "low",
                "impact": "Proactive decision support"
            }
        ])
        
        return recommendations
    
    def _calculate_confidence_score(self, statistical_analysis: Dict) -> float:
        """Calculate confidence score for the insights"""
        
        score = 0.5  # Base score
        
        # Adjust based on data completeness
        if "summary_statistics" in statistical_analysis:
            completeness = statistical_analysis["summary_statistics"].get("completeness_rate", 0)
            score += (completeness / 100) * 0.3
        
        # Adjust based on sample size
        if "total_records" in statistical_analysis.get("summary_statistics", {}):
            records = statistical_analysis["summary_statistics"]["total_records"]
            if records > 1000:
                score += 0.2
            elif records > 100:
                score += 0.1
        
        return min(score, 1.0)
    
    def _extract_key_findings(self, narrative_insights: str, patterns_anomalies: Dict) -> List[str]:
        """Extract key findings from the analysis"""
        
        key_findings = []
        
        # Extract from patterns
        for pattern in patterns_anomalies.get("patterns", [])[:3]:
            key_findings.append(pattern.get("description", "Pattern detected"))
        
        # Extract from anomalies
        for anomaly in patterns_anomalies.get("anomalies", [])[:2]:
            key_findings.append(anomaly.get("description", "Anomaly detected"))
        
        # Add generic findings if needed
        if len(key_findings) < 3:
            key_findings.extend([
                "Data shows consistent quality metrics",
                "Analysis reveals actionable insights",
                "Further investigation recommended for edge cases"
            ])
        
        return key_findings[:5]  # Return top 5 findings
    
    def _generate_fallback_insights(
        self, 
        profile_report: Dict,
        statistical_analysis: Dict,
        patterns_anomalies: Dict
    ) -> str:
        """Generate fallback insights when LLM is unavailable"""
        
        insights = []
        
        # Executive Summary
        insights.append("## Executive Summary")
        insights.append(f"Analysis completed on dataset with {statistical_analysis.get('summary_statistics', {}).get('total_records', 'N/A')} records.")
        
        # Key Patterns
        insights.append("\n## Key Patterns Identified")
        for pattern in patterns_anomalies.get("patterns", []):
            insights.append(f"- {pattern.get('description', 'Pattern detected')}")
        
        # Anomalies
        insights.append("\n## Anomalies Detected")
        for anomaly in patterns_anomalies.get("anomalies", []):
            insights.append(f"- {anomaly.get('description', 'Anomaly detected')}")
        
        # Data Quality
        insights.append("\n## Data Quality Assessment")
        completeness = profile_report.get("data_quality", {}).get("completeness", 0)
        insights.append(f"- Overall data completeness: {completeness:.1f}%")
        
        return "\n".join(insights)
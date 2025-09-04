import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, Callable
import json

from agents.base_agent import BaseAgent
from services.ollama_service import OllamaService

class ProfileAgent(BaseAgent):
    """Agent responsible for analyzing data and creating insights profile"""
    
    def __init__(self):
        super().__init__("Profile Agent")
        self.llm_service = OllamaService()
        
    async def execute(self, input_data: Dict[str, Any], callback: Optional[Callable] = None) -> Dict[str, Any]:
        """Analyze the data and create a comprehensive profile"""
        await self.pre_execute(callback)
        
        try:
            processed_data = input_data.get("processed_data", {})
            data_type = processed_data.get("type", "unknown")
            
            await self.update_status("processing", "Analyzing data structure...", callback)
            
            profile_report = {}
            
            if data_type == "csv":
                profile_report = await self._profile_csv_data(processed_data)
            elif data_type == "json":
                profile_report = await self._profile_json_data(processed_data)
            elif data_type == "text":
                profile_report = await self._profile_text_data(processed_data)
            
            # Generate insights using LLM
            await self.update_status("processing", "Generating insights with LLM...", callback)
            insights = await self._generate_insights(profile_report)
            
            result = {
                "status": "success",
                "profile_report": profile_report,
                "insights": insights,
                "data_type": data_type,
                "summary": self._create_summary(profile_report)
            }
            
            await self.post_execute(True, callback)
            return result
            
        except Exception as e:
            await self.post_execute(False, callback)
            return {
                "status": "error",
                "error": str(e)
            }
    
    async def _profile_csv_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create profile for CSV data"""
        stats = data.get("stats", {})
        sample = data.get("sample", {})
        
        profile = {
            "data_shape": {
                "rows": stats.get("rows", 0),
                "columns": stats.get("columns", 0)
            },
            "columns_info": [],
            "data_quality": {
                "completeness": 0,
                "missing_values": stats.get("missing_values", {}),
                "duplicates": 0
            },
            "statistical_summary": {}
        }
        
        # Analyze each column
        for col in stats.get("column_names", []):
            col_info = {
                "name": col,
                "dtype": str(stats.get("dtypes", {}).get(col, "unknown")),
                "missing": stats.get("missing_values", {}).get(col, 0),
                "unique_values": 0  # Would need actual data to compute
            }
            profile["columns_info"].append(col_info)
        
        # Calculate completeness
        total_cells = stats.get("rows", 0) * stats.get("columns", 0)
        missing_cells = sum(stats.get("missing_values", {}).values())
        if total_cells > 0:
            profile["data_quality"]["completeness"] = (1 - missing_cells / total_cells) * 100
        
        return profile
    
    async def _profile_json_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create profile for JSON data"""
        stats = data.get("stats", {})
        sample = data.get("sample", {})
        
        profile = {
            "structure": {
                "total_keys": stats.get("keys", 0),
                "sample_keys": stats.get("structure", [])
            },
            "data_types": self._analyze_json_types(sample),
            "nesting_depth": self._calculate_nesting_depth(sample),
            "sample_values": sample
        }
        
        return profile
    
    async def _profile_text_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create profile for text data"""
        stats = data.get("stats", {})
        sample = data.get("sample", "")
        
        profile = {
            "text_statistics": {
                "total_characters": stats.get("characters", 0),
                "total_words": stats.get("words", 0),
                "total_lines": stats.get("lines", 0),
                "chunks_created": stats.get("chunks", 0)
            },
            "average_metrics": {
                "avg_word_length": 0,
                "avg_line_length": 0
            },
            "sample_text": sample[:200] + "..." if len(sample) > 200 else sample
        }
        
        # Calculate averages
        if stats.get("words", 0) > 0:
            profile["average_metrics"]["avg_word_length"] = stats.get("characters", 0) / stats.get("words", 0)
        if stats.get("lines", 0) > 0:
            profile["average_metrics"]["avg_line_length"] = stats.get("characters", 0) / stats.get("lines", 0)
        
        return profile
    
    async def _generate_insights(self, profile_report: Dict[str, Any]) -> str:
        """Generate insights using LLM"""
        prompt = f"""
        Analyze the following data profile and provide key insights:
        
        {json.dumps(profile_report, indent=2)}
        
        Please provide:
        1. Key observations about the data
        2. Data quality assessment
        3. Potential use cases for this data
        4. Recommendations for further analysis
        """
        
        try:
            insights = await self.llm_service.generate(prompt)
            return insights
        except Exception as e:
            return f"Unable to generate LLM insights: {str(e)}"
    
    def _analyze_json_types(self, sample: Dict) -> Dict[str, int]:
        """Analyze data types in JSON sample"""
        type_counts = {
            "string": 0,
            "number": 0,
            "boolean": 0,
            "null": 0,
            "array": 0,
            "object": 0
        }
        
        for value in sample.values():
            if isinstance(value, str):
                type_counts["string"] += 1
            elif isinstance(value, (int, float)):
                type_counts["number"] += 1
            elif isinstance(value, bool):
                type_counts["boolean"] += 1
            elif value is None:
                type_counts["null"] += 1
            elif isinstance(value, list):
                type_counts["array"] += 1
            elif isinstance(value, dict):
                type_counts["object"] += 1
        
        return type_counts
    
    def _calculate_nesting_depth(self, obj: Any, current_depth: int = 0) -> int:
        """Calculate maximum nesting depth of JSON structure"""
        if not isinstance(obj, (dict, list)):
            return current_depth
        
        if isinstance(obj, dict):
            if not obj:
                return current_depth
            return max(self._calculate_nesting_depth(v, current_depth + 1) for v in obj.values())
        
        if isinstance(obj, list):
            if not obj:
                return current_depth
            return max(self._calculate_nesting_depth(item, current_depth + 1) for item in obj)
    
    def _create_summary(self, profile_report: Dict[str, Any]) -> str:
        """Create a text summary of the profile"""
        summary_parts = []
        
        # Add data shape info if available
        if "data_shape" in profile_report:
            shape = profile_report["data_shape"]
            summary_parts.append(f"Dataset contains {shape.get('rows', 0)} rows and {shape.get('columns', 0)} columns")
        
        # Add completeness info if available
        if "data_quality" in profile_report:
            quality = profile_report["data_quality"]
            completeness = quality.get("completeness", 0)
            summary_parts.append(f"Data completeness: {completeness:.1f}%")
        
        # Add text statistics if available
        if "text_statistics" in profile_report:
            text_stats = profile_report["text_statistics"]
            summary_parts.append(f"Text contains {text_stats.get('total_words', 0)} words in {text_stats.get('total_lines', 0)} lines")
        
        # Add JSON structure info if available
        if "structure" in profile_report:
            structure = profile_report["structure"]
            summary_parts.append(f"JSON structure contains {structure.get('total_keys', 0)} keys")
        
        return ". ".join(summary_parts) if summary_parts else "Data profiled successfully"
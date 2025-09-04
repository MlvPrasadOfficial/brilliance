import json
from typing import Dict, Any, Optional, Callable, List
import pandas as pd
import numpy as np

from agents.base_agent import BaseAgent
from services.ollama_service import OllamaService

class VisualizationAgent(BaseAgent):
    """Agent responsible for creating data visualizations"""
    
    def __init__(self):
        super().__init__("Visualization Agent")
        self.llm_service = OllamaService()
        
    async def execute(self, input_data: Dict[str, Any], callback: Optional[Callable] = None) -> Dict[str, Any]:
        """Generate visualization configuration based on data and query"""
        await self.pre_execute(callback)
        
        try:
            query = input_data.get("query", "")
            profile_report = input_data.get("profile_report", {})
            plan = input_data.get("plan", {})
            processed_data = input_data.get("processed_data", {})
            
            await self.update_status("processing", "Determining chart type...", callback)
            chart_type = await self._determine_chart_type(query, profile_report, plan)
            
            await self.update_status("processing", "Preparing visualization data...", callback)
            viz_data = await self._prepare_viz_data(chart_type, processed_data, profile_report)
            
            await self.update_status("processing", "Generating chart configuration...", callback)
            chart_config = await self._generate_chart_config(chart_type, viz_data)
            
            await self.update_status("processing", "Creating visualization insights...", callback)
            viz_insights = await self._generate_viz_insights(chart_type, viz_data)
            
            result = {
                "status": "success",
                "chart_type": chart_type,
                "chart_config": chart_config,
                "viz_data": viz_data,
                "insights": viz_insights,
                "recommendations": self._get_viz_recommendations(chart_type)
            }
            
            await self.post_execute(True, callback)
            return result
            
        except Exception as e:
            await self.post_execute(False, callback)
            return {
                "status": "error",
                "error": str(e)
            }
    
    async def _determine_chart_type(self, query: str, profile: Dict, plan: Dict) -> str:
        """Determine the most appropriate chart type"""
        
        suggested_types = plan.get("parameters", {}).get("chart_types", [])
        focus_areas = plan.get("parameters", {}).get("focus_areas", [])
        
        # Chart type selection logic
        if "temporal_analysis" in focus_areas:
            return "line"
        elif "comparison" in focus_areas:
            return "bar"
        elif "distribution" in focus_areas:
            return "histogram"
        elif "correlation" in focus_areas:
            return "scatter"
        elif profile.get("data_type") == "text":
            return "wordcloud"
        elif len(suggested_types) > 0:
            return suggested_types[0]
        else:
            return "bar"  # Default
    
    async def _prepare_viz_data(self, chart_type: str, processed_data: Dict, profile: Dict) -> Dict[str, Any]:
        """Prepare data for visualization"""
        
        data_type = processed_data.get("type", "unknown")
        
        if data_type == "csv":
            return self._prepare_csv_viz_data(chart_type, processed_data, profile)
        elif data_type == "json":
            return self._prepare_json_viz_data(chart_type, processed_data, profile)
        elif data_type == "text":
            return self._prepare_text_viz_data(chart_type, processed_data, profile)
        else:
            return self._prepare_default_viz_data()
    
    def _prepare_csv_viz_data(self, chart_type: str, data: Dict, profile: Dict) -> Dict[str, Any]:
        """Prepare CSV data for visualization"""
        
        sample = data.get("sample", {})
        stats = data.get("stats", {})
        
        if chart_type == "line":
            # Create line chart data
            labels = list(range(min(10, stats.get("rows", 10))))
            datasets = []
            
            for i, col in enumerate(stats.get("column_names", [])[:2]):
                datasets.append({
                    "label": col,
                    "data": [np.random.randint(0, 100) for _ in labels],
                    "borderColor": self._get_color(i),
                    "backgroundColor": self._get_color(i, alpha=0.1)
                })
            
            return {
                "labels": labels,
                "datasets": datasets
            }
            
        elif chart_type == "bar":
            # Create bar chart data
            columns = stats.get("column_names", [])[:5]
            return {
                "labels": columns,
                "datasets": [{
                    "label": "Values",
                    "data": [np.random.randint(10, 100) for _ in columns],
                    "backgroundColor": [self._get_color(i, alpha=0.5) for i in range(len(columns))],
                    "borderColor": [self._get_color(i) for i in range(len(columns))],
                    "borderWidth": 1
                }]
            }
            
        elif chart_type == "scatter":
            # Create scatter plot data
            num_points = min(50, stats.get("rows", 50))
            return {
                "datasets": [{
                    "label": "Data Points",
                    "data": [{"x": np.random.randn(), "y": np.random.randn()} for _ in range(num_points)],
                    "backgroundColor": self._get_color(0, alpha=0.5)
                }]
            }
            
        else:
            return self._prepare_default_viz_data()
    
    def _prepare_json_viz_data(self, chart_type: str, data: Dict, profile: Dict) -> Dict[str, Any]:
        """Prepare JSON data for visualization"""
        
        sample = data.get("sample", {})
        
        if chart_type == "pie":
            # Create pie chart from JSON keys
            keys = list(sample.keys())[:5]
            values = [len(str(sample[k])) for k in keys]  # Use string length as proxy
            
            return {
                "labels": keys,
                "datasets": [{
                    "data": values,
                    "backgroundColor": [self._get_color(i, alpha=0.5) for i in range(len(keys))],
                    "borderColor": [self._get_color(i) for i in range(len(keys))],
                    "borderWidth": 1
                }]
            }
        else:
            return self._prepare_default_viz_data()
    
    def _prepare_text_viz_data(self, chart_type: str, data: Dict, profile: Dict) -> Dict[str, Any]:
        """Prepare text data for visualization"""
        
        stats = data.get("stats", {})
        
        if chart_type == "wordcloud":
            # Prepare word frequency data
            sample_text = data.get("sample", "")
            words = sample_text.split()[:50]
            word_freq = {}
            for word in words:
                word_freq[word] = word_freq.get(word, 0) + 1
            
            return {
                "words": list(word_freq.items()),
                "max_words": 50
            }
        else:
            # Bar chart of text statistics
            return {
                "labels": ["Characters", "Words", "Lines", "Chunks"],
                "datasets": [{
                    "label": "Text Statistics",
                    "data": [
                        stats.get("characters", 0) / 100,  # Scale down
                        stats.get("words", 0),
                        stats.get("lines", 0),
                        stats.get("chunks", 0)
                    ],
                    "backgroundColor": [self._get_color(i, alpha=0.5) for i in range(4)],
                    "borderColor": [self._get_color(i) for i in range(4)],
                    "borderWidth": 1
                }]
            }
    
    def _prepare_default_viz_data(self) -> Dict[str, Any]:
        """Prepare default visualization data"""
        return {
            "labels": ["A", "B", "C", "D", "E"],
            "datasets": [{
                "label": "Sample Data",
                "data": [12, 19, 3, 5, 2],
                "backgroundColor": [self._get_color(i, alpha=0.5) for i in range(5)],
                "borderColor": [self._get_color(i) for i in range(5)],
                "borderWidth": 1
            }]
        }
    
    async def _generate_chart_config(self, chart_type: str, viz_data: Dict) -> Dict[str, Any]:
        """Generate Chart.js configuration"""
        
        base_config = {
            "type": chart_type,
            "data": viz_data,
            "options": {
                "responsive": True,
                "maintainAspectRatio": False,
                "plugins": {
                    "legend": {
                        "display": True,
                        "position": "top",
                        "labels": {
                            "color": "rgba(255, 255, 255, 0.8)"
                        }
                    },
                    "tooltip": {
                        "enabled": True,
                        "backgroundColor": "rgba(0, 0, 0, 0.8)",
                        "titleColor": "white",
                        "bodyColor": "white"
                    }
                }
            }
        }
        
        # Add chart-specific configurations
        if chart_type in ["line", "bar"]:
            base_config["options"]["scales"] = {
                "x": {
                    "ticks": {"color": "rgba(255, 255, 255, 0.6)"},
                    "grid": {"color": "rgba(255, 255, 255, 0.1)"}
                },
                "y": {
                    "ticks": {"color": "rgba(255, 255, 255, 0.6)"},
                    "grid": {"color": "rgba(255, 255, 255, 0.1)"}
                }
            }
        
        if chart_type == "line":
            base_config["options"]["elements"] = {
                "line": {"tension": 0.4}
            }
        
        return base_config
    
    async def _generate_viz_insights(self, chart_type: str, viz_data: Dict) -> str:
        """Generate insights about the visualization"""
        
        prompt = f"""
        Generate insights about this {chart_type} chart visualization:
        
        Data summary: {json.dumps(viz_data, indent=2)[:500]}
        
        Provide:
        1. Key patterns visible in the data
        2. Notable outliers or anomalies
        3. Trends or relationships
        4. Recommendations for further analysis
        """
        
        try:
            insights = await self.llm_service.generate(prompt)
            return insights
        except:
            return f"Generated {chart_type} chart with {len(viz_data.get('datasets', []))} dataset(s)"
    
    def _get_viz_recommendations(self, chart_type: str) -> List[str]:
        """Get visualization recommendations"""
        
        recommendations = {
            "line": [
                "Consider adding trend lines for better pattern recognition",
                "Enable data point tooltips for detailed values",
                "Add axis labels for clarity"
            ],
            "bar": [
                "Sort bars by value for easier comparison",
                "Add value labels on top of bars",
                "Consider grouping similar categories"
            ],
            "scatter": [
                "Add regression line to show correlation",
                "Use color coding for categories",
                "Enable zoom for detailed exploration"
            ],
            "pie": [
                "Show percentages on slices",
                "Limit to 5-7 categories for clarity",
                "Consider donut chart for modern look"
            ]
        }
        
        return recommendations.get(chart_type, ["Customize colors for brand consistency", "Add interactive tooltips"])
    
    def _get_color(self, index: int, alpha: float = 1.0) -> str:
        """Get color for chart elements"""
        colors = [
            (59, 130, 246),   # Blue
            (168, 85, 247),   # Purple
            (34, 197, 94),    # Green
            (251, 146, 60),   # Orange
            (239, 68, 68),    # Red
            (245, 158, 11),   # Amber
            (6, 182, 212),    # Cyan
            (236, 72, 153),   # Pink
        ]
        
        color = colors[index % len(colors)]
        
        if alpha < 1.0:
            return f"rgba({color[0]}, {color[1]}, {color[2]}, {alpha})"
        else:
            return f"rgb({color[0]}, {color[1]}, {color[2]})"
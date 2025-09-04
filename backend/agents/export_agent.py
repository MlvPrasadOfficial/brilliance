import json
import csv
import io
from typing import Dict, Any, Optional, Callable, List
from datetime import datetime
import pandas as pd

from agents.base_agent import BaseAgent

class ExportAgent(BaseAgent):
    """Agent responsible for exporting data in various formats"""
    
    def __init__(self):
        super().__init__("Export Agent")
        self.supported_formats = ["json", "csv", "txt", "md", "html", "pdf"]
        
    async def execute(self, input_data: Dict[str, Any], callback: Optional[Callable] = None) -> Dict[str, Any]:
        """Export the final results in requested format"""
        await self.pre_execute(callback)
        
        try:
            export_format = input_data.get("format", "json").lower()
            debate_response = input_data.get("debate_response", {})
            original_data = input_data.get("original_data", {})
            query = input_data.get("query", "")
            
            await self.update_status("processing", f"Preparing {export_format} export...", callback)
            
            # Validate format
            if export_format not in self.supported_formats:
                export_format = "json"
            
            # Prepare export data
            export_data = await self._prepare_export_data(
                debate_response, original_data, query
            )
            
            # Generate export based on format
            await self.update_status("processing", f"Generating {export_format} file...", callback)
            
            if export_format == "json":
                export_content = await self._export_json(export_data)
            elif export_format == "csv":
                export_content = await self._export_csv(export_data)
            elif export_format == "txt":
                export_content = await self._export_text(export_data)
            elif export_format == "md":
                export_content = await self._export_markdown(export_data)
            elif export_format == "html":
                export_content = await self._export_html(export_data)
            elif export_format == "pdf":
                export_content = await self._export_pdf_metadata(export_data)
            else:
                export_content = await self._export_json(export_data)
            
            # Create download metadata
            download_info = self._create_download_info(export_format, export_content)
            
            result = {
                "status": "success",
                "format": export_format,
                "content": export_content,
                "download_info": download_info,
                "export_summary": self._create_export_summary(export_data),
                "available_formats": self.supported_formats
            }
            
            await self.post_execute(True, callback)
            return result
            
        except Exception as e:
            await self.post_execute(False, callback)
            return {
                "status": "error",
                "error": str(e)
            }
    
    async def _prepare_export_data(
        self, 
        debate_response: Dict,
        original_data: Dict,
        query: str
    ) -> Dict[str, Any]:
        """Prepare data for export"""
        
        export_data = {
            "metadata": {
                "query": query,
                "timestamp": datetime.now().isoformat(),
                "export_version": "1.0"
            },
            "analysis_results": {
                "final_synthesis": debate_response.get("final_synthesis", ""),
                "enhanced_response": debate_response.get("enhanced_response", {}),
                "consensus_score": debate_response.get("consensus_score", 0),
                "final_recommendation": debate_response.get("final_recommendation", "")
            },
            "insights": {},
            "visualizations": {},
            "recommendations": [],
            "raw_data_summary": {}
        }
        
        # Extract insights
        if "enhanced_response" in debate_response:
            enhanced = debate_response["enhanced_response"]
            if "narrative_insights" in enhanced:
                export_data["insights"]["narrative"] = enhanced["narrative_insights"]
            if "key_findings" in enhanced:
                export_data["insights"]["key_findings"] = enhanced["key_findings"]
            if "statistical_analysis" in enhanced:
                export_data["insights"]["statistics"] = enhanced["statistical_analysis"]
        
        # Extract visualizations
        if "chart_config" in debate_response.get("enhanced_response", {}):
            export_data["visualizations"] = {
                "chart_type": debate_response["enhanced_response"].get("chart_type", ""),
                "chart_config": debate_response["enhanced_response"].get("chart_config", {}),
                "viz_data": debate_response["enhanced_response"].get("viz_data", {})
            }
        
        # Extract recommendations
        if "recommendations" in debate_response.get("enhanced_response", {}):
            export_data["recommendations"] = debate_response["enhanced_response"]["recommendations"]
        
        # Add raw data summary
        if original_data:
            export_data["raw_data_summary"] = {
                "type": original_data.get("type", "unknown"),
                "stats": original_data.get("stats", {}),
                "sample": original_data.get("sample", {})
            }
        
        return export_data
    
    async def _export_json(self, data: Dict) -> str:
        """Export as JSON"""
        return json.dumps(data, indent=2, ensure_ascii=False)
    
    async def _export_csv(self, data: Dict) -> str:
        """Export as CSV"""
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write metadata
        writer.writerow(["Metadata"])
        writer.writerow(["Query", data["metadata"]["query"]])
        writer.writerow(["Timestamp", data["metadata"]["timestamp"]])
        writer.writerow([])
        
        # Write key findings
        writer.writerow(["Key Findings"])
        for finding in data["insights"].get("key_findings", []):
            writer.writerow([finding])
        writer.writerow([])
        
        # Write recommendations
        writer.writerow(["Recommendations"])
        writer.writerow(["Category", "Recommendation", "Priority", "Impact"])
        for rec in data["recommendations"]:
            if isinstance(rec, dict):
                writer.writerow([
                    rec.get("category", ""),
                    rec.get("recommendation", ""),
                    rec.get("priority", ""),
                    rec.get("impact", "")
                ])
        writer.writerow([])
        
        # Write analysis results
        writer.writerow(["Analysis Results"])
        writer.writerow(["Consensus Score", data["analysis_results"]["consensus_score"]])
        writer.writerow(["Final Recommendation", data["analysis_results"]["final_recommendation"]])
        
        return output.getvalue()
    
    async def _export_text(self, data: Dict) -> str:
        """Export as plain text"""
        lines = []
        
        lines.append("=" * 60)
        lines.append("AGENTIC BRILLIANCE - ANALYSIS EXPORT")
        lines.append("=" * 60)
        lines.append("")
        
        # Metadata
        lines.append(f"Query: {data['metadata']['query']}")
        lines.append(f"Generated: {data['metadata']['timestamp']}")
        lines.append("")
        
        # Final Synthesis
        lines.append("FINAL SYNTHESIS")
        lines.append("-" * 40)
        lines.append(data["analysis_results"]["final_synthesis"])
        lines.append("")
        
        # Key Findings
        if data["insights"].get("key_findings"):
            lines.append("KEY FINDINGS")
            lines.append("-" * 40)
            for i, finding in enumerate(data["insights"]["key_findings"], 1):
                lines.append(f"{i}. {finding}")
            lines.append("")
        
        # Recommendations
        if data["recommendations"]:
            lines.append("RECOMMENDATIONS")
            lines.append("-" * 40)
            for rec in data["recommendations"]:
                if isinstance(rec, dict):
                    lines.append(f"• {rec.get('recommendation', str(rec))}")
                    if rec.get("priority"):
                        lines.append(f"  Priority: {rec['priority']}")
                    if rec.get("impact"):
                        lines.append(f"  Impact: {rec['impact']}")
                else:
                    lines.append(f"• {rec}")
            lines.append("")
        
        # Final Assessment
        lines.append("FINAL ASSESSMENT")
        lines.append("-" * 40)
        lines.append(f"Consensus Score: {data['analysis_results']['consensus_score']:.2f}")
        lines.append(f"Recommendation: {data['analysis_results']['final_recommendation']}")
        
        return "\n".join(lines)
    
    async def _export_markdown(self, data: Dict) -> str:
        """Export as Markdown"""
        md_lines = []
        
        md_lines.append("# Agentic Brilliance - Analysis Report")
        md_lines.append("")
        
        # Metadata
        md_lines.append("## Metadata")
        md_lines.append(f"- **Query**: {data['metadata']['query']}")
        md_lines.append(f"- **Generated**: {data['metadata']['timestamp']}")
        md_lines.append("")
        
        # Executive Summary
        md_lines.append("## Executive Summary")
        md_lines.append(data["analysis_results"]["final_synthesis"])
        md_lines.append("")
        
        # Key Findings
        if data["insights"].get("key_findings"):
            md_lines.append("## Key Findings")
            for finding in data["insights"]["key_findings"]:
                md_lines.append(f"- {finding}")
            md_lines.append("")
        
        # Visualizations
        if data["visualizations"]:
            md_lines.append("## Visualizations")
            md_lines.append(f"- **Chart Type**: {data['visualizations'].get('chart_type', 'N/A')}")
            md_lines.append("- **Configuration**: Available in JSON export")
            md_lines.append("")
        
        # Recommendations
        if data["recommendations"]:
            md_lines.append("## Recommendations")
            md_lines.append("")
            md_lines.append("| Category | Recommendation | Priority | Impact |")
            md_lines.append("|----------|---------------|----------|--------|")
            for rec in data["recommendations"]:
                if isinstance(rec, dict):
                    md_lines.append(f"| {rec.get('category', '')} | {rec.get('recommendation', '')} | {rec.get('priority', '')} | {rec.get('impact', '')} |")
            md_lines.append("")
        
        # Insights
        if data["insights"].get("narrative"):
            md_lines.append("## Detailed Insights")
            md_lines.append(data["insights"]["narrative"])
            md_lines.append("")
        
        # Final Assessment
        md_lines.append("## Final Assessment")
        md_lines.append(f"- **Consensus Score**: {data['analysis_results']['consensus_score']:.2%}")
        md_lines.append(f"- **Recommendation**: {data['analysis_results']['final_recommendation']}")
        
        return "\n".join(md_lines)
    
    async def _export_html(self, data: Dict) -> str:
        """Export as HTML"""
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Agentic Brilliance - Analysis Report</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }}
        .container {{
            background: rgba(255, 255, 255, 0.95);
            border-radius: 20px;
            padding: 40px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
        }}
        h1 {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 30px;
        }}
        h2 {{
            color: #667eea;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
            margin-top: 30px;
        }}
        .metadata {{
            background: #f8f9fa;
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 20px;
        }}
        .finding {{
            background: #e8f4f8;
            padding: 10px;
            margin: 10px 0;
            border-left: 4px solid #667eea;
            border-radius: 5px;
        }}
        .recommendation {{
            background: #fff3cd;
            padding: 15px;
            margin: 10px 0;
            border-radius: 10px;
            border: 1px solid #ffc107;
        }}
        .assessment {{
            background: #d4edda;
            padding: 20px;
            border-radius: 10px;
            margin-top: 30px;
            border: 1px solid #28a745;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }}
        th, td {{
            text-align: left;
            padding: 12px;
            border-bottom: 1px solid #ddd;
        }}
        th {{
            background: #667eea;
            color: white;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>Agentic Brilliance - Analysis Report</h1>
        
        <div class="metadata">
            <strong>Query:</strong> {data['metadata']['query']}<br>
            <strong>Generated:</strong> {data['metadata']['timestamp']}
        </div>
        
        <h2>Executive Summary</h2>
        <p>{data['analysis_results']['final_synthesis']}</p>
"""
        
        # Add key findings
        if data["insights"].get("key_findings"):
            html += "<h2>Key Findings</h2>"
            for finding in data["insights"]["key_findings"]:
                html += f'<div class="finding">{finding}</div>'
        
        # Add recommendations table
        if data["recommendations"]:
            html += """
        <h2>Recommendations</h2>
        <table>
            <tr>
                <th>Category</th>
                <th>Recommendation</th>
                <th>Priority</th>
                <th>Impact</th>
            </tr>"""
            for rec in data["recommendations"]:
                if isinstance(rec, dict):
                    html += f"""
            <tr>
                <td>{rec.get('category', '')}</td>
                <td>{rec.get('recommendation', '')}</td>
                <td>{rec.get('priority', '')}</td>
                <td>{rec.get('impact', '')}</td>
            </tr>"""
            html += "</table>"
        
        # Add final assessment
        html += f"""
        <div class="assessment">
            <h2>Final Assessment</h2>
            <p><strong>Consensus Score:</strong> {data['analysis_results']['consensus_score']:.2%}</p>
            <p><strong>Recommendation:</strong> {data['analysis_results']['final_recommendation']}</p>
        </div>
    </div>
</body>
</html>"""
        
        return html
    
    async def _export_pdf_metadata(self, data: Dict) -> Dict[str, Any]:
        """Generate PDF export metadata (actual PDF generation would require additional library)"""
        return {
            "format": "pdf",
            "status": "metadata_only",
            "message": "PDF generation requires additional setup. Use HTML export and convert to PDF.",
            "content_structure": {
                "pages": [
                    "Title Page",
                    "Executive Summary",
                    "Key Findings",
                    "Visualizations",
                    "Recommendations",
                    "Detailed Analysis",
                    "Appendix"
                ],
                "estimated_pages": 8
            }
        }
    
    def _create_download_info(self, format: str, content: Any) -> Dict[str, Any]:
        """Create download information"""
        
        # Calculate content size
        if isinstance(content, str):
            size_bytes = len(content.encode('utf-8'))
        elif isinstance(content, dict):
            size_bytes = len(json.dumps(content).encode('utf-8'))
        else:
            size_bytes = 0
        
        return {
            "filename": f"agentic_brilliance_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{format}",
            "mime_type": self._get_mime_type(format),
            "size_bytes": size_bytes,
            "size_readable": self._format_file_size(size_bytes),
            "encoding": "utf-8"
        }
    
    def _get_mime_type(self, format: str) -> str:
        """Get MIME type for format"""
        mime_types = {
            "json": "application/json",
            "csv": "text/csv",
            "txt": "text/plain",
            "md": "text/markdown",
            "html": "text/html",
            "pdf": "application/pdf"
        }
        return mime_types.get(format, "application/octet-stream")
    
    def _format_file_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} TB"
    
    def _create_export_summary(self, data: Dict) -> str:
        """Create a summary of the export"""
        summary_parts = []
        
        if data["insights"].get("key_findings"):
            summary_parts.append(f"{len(data['insights']['key_findings'])} key findings")
        
        if data["recommendations"]:
            summary_parts.append(f"{len(data['recommendations'])} recommendations")
        
        if data["visualizations"]:
            summary_parts.append("visualization data")
        
        if data["analysis_results"].get("consensus_score"):
            score = data["analysis_results"]["consensus_score"]
            summary_parts.append(f"{score:.0%} consensus")
        
        return f"Export contains: {', '.join(summary_parts)}" if summary_parts else "Export completed"
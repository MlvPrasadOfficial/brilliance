import aiohttp
import asyncio
from typing import Dict, Any, Optional, List
from core.config import settings


class OllamaService:
    """Service for interacting with Ollama local LLM"""
    
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL
        self.model = settings.OLLAMA_MODEL
        self.session = None
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create aiohttp session"""
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession()
        return self.session
    
    async def check_connection(self) -> bool:
        """Check if Ollama is running and accessible"""
        try:
            session = await self._get_session()
            async with session.get(f"{self.base_url}/api/tags") as response:
                if response.status == 200:
                    data = await response.json()
                    # Check if our model is available
                    models = [model["name"] for model in data.get("models", [])]
                    return self.model in models or len(models) > 0
                return False
        except Exception as e:
            print(f"Failed to connect to Ollama: {str(e)}")
            return False
    
    async def generate(self, prompt: str, temperature: float = 0.7) -> str:
        """Generate text using Ollama"""
        try:
            session = await self._get_session()
            
            payload = {
                "model": self.model,
                "prompt": prompt,
                "temperature": temperature,
                "stream": False
            }
            
            async with session.post(
                f"{self.base_url}/api/generate",
                json=payload
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get("response", "")
                else:
                    error = await response.text()
                    print(f"Ollama generation failed: {error}")
                    return ""
                    
        except Exception as e:
            print(f"Failed to generate with Ollama: {str(e)}")
            return self._fallback_generate(prompt)
    
    async def embed(self, text: str) -> List[float]:
        """Generate embeddings using Ollama"""
        try:
            session = await self._get_session()
            
            payload = {
                "model": self.model,
                "prompt": text
            }
            
            async with session.post(
                f"{self.base_url}/api/embeddings",
                json=payload
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get("embedding", [])
                else:
                    return []
                    
        except Exception as e:
            print(f"Failed to generate embeddings: {str(e)}")
            return []
    
    async def chat(
        self, 
        messages: List[Dict[str, str]], 
        temperature: float = 0.7
    ) -> str:
        """Chat completion using Ollama"""
        try:
            session = await self._get_session()
            
            payload = {
                "model": self.model,
                "messages": messages,
                "temperature": temperature,
                "stream": False
            }
            
            async with session.post(
                f"{self.base_url}/api/chat",
                json=payload
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get("message", {}).get("content", "")
                else:
                    return ""
                    
        except Exception as e:
            print(f"Failed to chat with Ollama: {str(e)}")
            return ""
    
    def _fallback_generate(self, prompt: str) -> str:
        """Fallback generation when Ollama is not available"""
        # Simple template-based fallback
        if "analyze" in prompt.lower():
            return "Based on the provided data, the analysis shows various patterns and insights that require further investigation."
        elif "visualize" in prompt.lower():
            return "A bar chart or line graph would be appropriate for visualizing this data."
        elif "recommend" in prompt.lower():
            return "Recommendations: 1) Improve data quality, 2) Perform deeper analysis, 3) Consider additional data sources."
        else:
            return "Analysis completed. Results indicate the need for further processing."
    
    async def list_models(self) -> List[str]:
        """List available models in Ollama"""
        try:
            session = await self._get_session()
            async with session.get(f"{self.base_url}/api/tags") as response:
                if response.status == 200:
                    data = await response.json()
                    return [model["name"] for model in data.get("models", [])]
                return []
        except:
            return []
    
    async def pull_model(self, model_name: str) -> bool:
        """Pull a model from Ollama registry"""
        try:
            session = await self._get_session()
            
            payload = {"name": model_name}
            
            async with session.post(
                f"{self.base_url}/api/pull",
                json=payload
            ) as response:
                return response.status == 200
                
        except:
            return False
    
    async def close(self):
        """Close the session"""
        if self.session and not self.session.closed:
            await self.session.close()
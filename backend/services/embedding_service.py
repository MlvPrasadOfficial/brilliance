import numpy as np
from typing import List, Dict, Any, Optional
import hashlib
from services.ollama_service import OllamaService


class EmbeddingService:
    """Service for generating embeddings"""
    
    def __init__(self):
        self.ollama = OllamaService()
        self.cache = {}  # Simple in-memory cache
    
    async def create_embeddings(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create embeddings for processed data"""
        
        chunks = data.get("chunks", [])
        embeddings = []
        
        for chunk in chunks:
            text = chunk.get("text", "")
            metadata = chunk.get("metadata", {})
            
            # Generate embedding
            embedding = await self.generate_embedding(text)
            
            if embedding:
                embeddings.append({
                    "embedding": embedding,
                    "text": text,
                    "metadata": metadata
                })
        
        return embeddings
    
    async def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for a single text"""
        
        # Check cache
        text_hash = hashlib.md5(text.encode()).hexdigest()
        if text_hash in self.cache:
            return self.cache[text_hash]
        
        # Try to use Ollama
        embedding = await self.ollama.embed(text)
        
        if not embedding:
            # Fallback to random embedding for demo
            embedding = self._generate_random_embedding()
        
        # Cache the result
        self.cache[text_hash] = embedding
        
        return embedding
    
    def _generate_random_embedding(self, dimension: int = 1024) -> List[float]:
        """Generate random embedding as fallback"""
        # Create a normalized random vector
        vec = np.random.randn(dimension)
        vec = vec / np.linalg.norm(vec)
        return vec.tolist()
    
    def cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors"""
        a = np.array(vec1)
        b = np.array(vec2)
        
        dot_product = np.dot(a, b)
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        
        if norm_a == 0 or norm_b == 0:
            return 0.0
        
        return dot_product / (norm_a * norm_b)
    
    def find_similar(
        self, 
        query_embedding: List[float], 
        embeddings: List[Dict[str, Any]], 
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """Find similar embeddings"""
        
        similarities = []
        
        for emb_data in embeddings:
            emb = emb_data.get("embedding", [])
            similarity = self.cosine_similarity(query_embedding, emb)
            
            similarities.append({
                "text": emb_data.get("text", ""),
                "metadata": emb_data.get("metadata", {}),
                "similarity": similarity
            })
        
        # Sort by similarity
        similarities.sort(key=lambda x: x["similarity"], reverse=True)
        
        return similarities[:top_k]
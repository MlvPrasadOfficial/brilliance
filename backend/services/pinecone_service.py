import os
from typing import List, Dict, Any, Optional
import pinecone
from pinecone import Pinecone, ServerlessSpec
import asyncio
from core.config import settings


class PineconeService:
    """Service for interacting with Pinecone vector database"""
    
    def __init__(self):
        self.api_key = settings.PINECONE_API_KEY
        self.environment = settings.PINECONE_ENVIRONMENT
        self.index_name = settings.PINECONE_INDEX_NAME
        self.index = None
        self.pc = None
        
        if self.api_key:
            self._initialize()
    
    def _initialize(self):
        """Initialize Pinecone connection"""
        try:
            self.pc = Pinecone(api_key=self.api_key)
            
            # Check if index exists, create if not
            existing_indexes = [index.name for index in self.pc.list_indexes()]
            
            if self.index_name not in existing_indexes:
                self.pc.create_index(
                    name=self.index_name,
                    dimension=1024,  # Updated to match your index dimension
                    metric='cosine',
                    spec=ServerlessSpec(
                        cloud='aws',
                        region='us-east-1'
                    )
                )
            
            self.index = self.pc.Index(self.index_name)
            
        except Exception as e:
            print(f"Failed to initialize Pinecone: {str(e)}")
            self.index = None
    
    async def check_connection(self) -> bool:
        """Check if Pinecone is connected"""
        try:
            if self.index:
                stats = self.index.describe_index_stats()
                return True
            return False
        except:
            return False
    
    async def get_embed_count(self) -> int:
        """Get current number of embeddings in index"""
        try:
            if self.index:
                stats = self.index.describe_index_stats()
                return stats.total_vector_count
            return 0
        except:
            return 0
    
    async def upsert_embeddings(self, embeddings: List[Dict[str, Any]]) -> bool:
        """Insert or update embeddings in Pinecone"""
        try:
            if not self.index:
                return False
            
            # Format vectors for Pinecone
            vectors = []
            for i, emb in enumerate(embeddings):
                vectors.append({
                    "id": f"vec_{i}_{os.urandom(4).hex()}",
                    "values": emb.get("embedding", []),
                    "metadata": emb.get("metadata", {})
                })
            
            # Upsert in batches
            batch_size = 100
            for i in range(0, len(vectors), batch_size):
                batch = vectors[i:i + batch_size]
                self.index.upsert(vectors=batch)
            
            return True
            
        except Exception as e:
            print(f"Failed to upsert embeddings: {str(e)}")
            return False
    
    async def query(self, query_embedding: List[float], top_k: int = 5) -> List[Dict[str, Any]]:
        """Query similar vectors"""
        try:
            if not self.index:
                return []
            
            results = self.index.query(
                vector=query_embedding,
                top_k=top_k,
                include_metadata=True
            )
            
            matches = []
            for match in results.matches:
                matches.append({
                    "id": match.id,
                    "score": match.score,
                    "metadata": match.metadata
                })
            
            return matches
            
        except Exception as e:
            print(f"Failed to query: {str(e)}")
            return []
    
    async def delete_all(self) -> bool:
        """Delete all vectors from index"""
        try:
            if self.index:
                self.index.delete(delete_all=True)
                return True
            return False
        except:
            return False
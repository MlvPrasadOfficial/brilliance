import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, Callable
import asyncio
from pathlib import Path
import json

from agents.base_agent import BaseAgent
from services.pinecone_service import PineconeService
from services.ollama_service import OllamaService
from services.embedding_service import EmbeddingService

class DataAgent(BaseAgent):
    """Agent responsible for data upload and processing"""
    
    def __init__(self):
        super().__init__("Data Agent")
        self.pinecone_service = PineconeService()
        self.ollama_service = OllamaService()
        self.embedding_service = EmbeddingService()
        
    async def execute(self, input_data: Dict[str, Any], callback: Optional[Callable] = None) -> Dict[str, Any]:
        """Process uploaded data and prepare for analysis"""
        await self.pre_execute(callback)
        
        try:
            file_path = input_data.get("file_path")
            if not file_path:
                raise ValueError("No file path provided")
            
            # Step 1: Upload status
            await self.update_status("processing", "Validating file...", callback)
            file_info = await self._validate_file(file_path)
            
            # Step 2: Check Pinecone connection
            await self.update_status("processing", "Checking Pinecone connection...", callback)
            pinecone_status = await self.pinecone_service.check_connection()
            
            # Step 3: Check LLM connection
            await self.update_status("processing", "Checking LLM connection...", callback)
            llm_status = await self.ollama_service.check_connection()
            
            # Step 4: Get embed count before
            await self.update_status("processing", "Getting current embedding count...", callback)
            embed_count_before = await self.pinecone_service.get_embed_count()
            
            # Step 5: Process and embed data
            await self.update_status("processing", "Processing and embedding data...", callback)
            processed_data = await self._process_file(file_path)
            embeddings = await self.embedding_service.create_embeddings(processed_data)
            
            # Step 6: Upload to Pinecone
            await self.update_status("processing", "Uploading to Pinecone...", callback)
            upload_status = await self.pinecone_service.upsert_embeddings(embeddings)
            
            # Step 7: Get embed count after
            embed_count_after = await self.pinecone_service.get_embed_count()
            
            result = {
                "status": "success",
                "file_info": file_info,
                "pinecone_status": pinecone_status,
                "llm_status": llm_status,
                "embed_count_before": embed_count_before,
                "embed_count_after": embed_count_after,
                "upload_status": upload_status,
                "embeddings_created": embed_count_after - embed_count_before,
                "processed_data": processed_data
            }
            
            await self.post_execute(True, callback)
            return result
            
        except Exception as e:
            await self.post_execute(False, callback)
            return {
                "status": "error",
                "error": str(e)
            }
    
    async def _validate_file(self, file_path: str) -> Dict[str, Any]:
        """Validate the uploaded file"""
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        file_size = path.stat().st_size
        file_extension = path.suffix.lower()
        
        # Check file size
        if file_size > 10 * 1024 * 1024:  # 10MB limit
            raise ValueError("File size exceeds 10MB limit")
        
        # Check file extension
        allowed_extensions = ['.csv', '.txt', '.json']
        if file_extension not in allowed_extensions:
            raise ValueError(f"Unsupported file type: {file_extension}")
        
        return {
            "name": path.name,
            "size": file_size,
            "extension": file_extension,
            "path": str(path)
        }
    
    async def _process_file(self, file_path: str) -> Dict[str, Any]:
        """Process the file based on its type"""
        path = Path(file_path)
        extension = path.suffix.lower()
        
        if extension == '.csv':
            return await self._process_csv(file_path)
        elif extension == '.json':
            return await self._process_json(file_path)
        elif extension == '.txt':
            return await self._process_text(file_path)
        else:
            raise ValueError(f"Unsupported file type: {extension}")
    
    async def _process_csv(self, file_path: str) -> Dict[str, Any]:
        """Process CSV file"""
        df = pd.read_csv(file_path)
        
        # Basic statistics
        stats = {
            "rows": len(df),
            "columns": len(df.columns),
            "column_names": df.columns.tolist(),
            "dtypes": df.dtypes.to_dict(),
            "missing_values": df.isnull().sum().to_dict(),
            "memory_usage": df.memory_usage(deep=True).sum()
        }
        
        # Convert to chunks for embedding
        chunks = []
        for idx, row in df.iterrows():
            chunk = f"Row {idx}: " + ", ".join([f"{col}={val}" for col, val in row.items()])
            chunks.append({
                "text": chunk,
                "metadata": {
                    "row_index": idx,
                    "source": file_path
                }
            })
        
        return {
            "type": "csv",
            "stats": stats,
            "chunks": chunks,
            "sample": df.head(5).to_dict()
        }
    
    async def _process_json(self, file_path: str) -> Dict[str, Any]:
        """Process JSON file"""
        with open(file_path, 'r') as f:
            data = json.load(f)
        
        # Flatten JSON for processing
        def flatten_json(obj, parent_key='', sep='_'):
            items = []
            if isinstance(obj, dict):
                for k, v in obj.items():
                    new_key = f"{parent_key}{sep}{k}" if parent_key else k
                    if isinstance(v, (dict, list)):
                        items.extend(flatten_json(v, new_key, sep=sep))
                    else:
                        items.append((new_key, v))
            elif isinstance(obj, list):
                for i, item in enumerate(obj):
                    new_key = f"{parent_key}{sep}{i}"
                    if isinstance(item, (dict, list)):
                        items.extend(flatten_json(item, new_key, sep=sep))
                    else:
                        items.append((new_key, item))
            else:
                items.append((parent_key, obj))
            return items
        
        flattened = dict(flatten_json(data))
        
        # Create chunks
        chunks = []
        for key, value in flattened.items():
            chunk = f"{key}: {value}"
            chunks.append({
                "text": chunk,
                "metadata": {
                    "key": key,
                    "source": file_path
                }
            })
        
        return {
            "type": "json",
            "stats": {
                "keys": len(flattened),
                "structure": list(flattened.keys())[:10]  # First 10 keys
            },
            "chunks": chunks,
            "sample": dict(list(flattened.items())[:5])
        }
    
    async def _process_text(self, file_path: str) -> Dict[str, Any]:
        """Process text file"""
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()
        
        # Split into chunks
        chunk_size = 500
        chunks = []
        
        for i in range(0, len(text), chunk_size):
            chunk_text = text[i:i + chunk_size]
            chunks.append({
                "text": chunk_text,
                "metadata": {
                    "chunk_index": i // chunk_size,
                    "source": file_path
                }
            })
        
        return {
            "type": "text",
            "stats": {
                "characters": len(text),
                "words": len(text.split()),
                "lines": len(text.splitlines()),
                "chunks": len(chunks)
            },
            "chunks": chunks,
            "sample": text[:500]
        }
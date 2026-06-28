"""Semantic embedding and similarity service."""
import numpy as np
from typing import List, Dict, Optional
from sentence_transformers import SentenceTransformer, util
from app.config import get_settings

class EmbeddingService:
    """Handle semantic embeddings and similarity calculations."""
    
    def __init__(self):
        """Initialize embedding model."""
        settings = get_settings()
        try:
            self.model = SentenceTransformer(settings.EMBEDDING_MODEL)
        except Exception as e:
            print(f"Warning: Could not load embedding model: {e}")
            self.model = None
    
    def get_embeddings(self, text: str) -> Optional[List[float]]:
        """Generate embeddings for text."""
        if not self.model or not text:
            return None
        try:
            embeddings = self.model.encode(text, convert_to_tensor=False)
            return embeddings.tolist() if hasattr(embeddings, 'tolist') else embeddings
        except Exception as e:
            print(f"Error generating embeddings: {e}")
            return None
    
    def get_batch_embeddings(self, texts: List[str]) -> Optional[List[List[float]]]:
        """Generate embeddings for multiple texts."""
        if not self.model or not texts:
            return None
        try:
            embeddings = self.model.encode(texts, convert_to_tensor=False)
            return [e.tolist() if hasattr(e, 'tolist') else e for e in embeddings]
        except Exception as e:
            print(f"Error generating batch embeddings: {e}")
            return None
    
    def calculate_similarity(self, embedding1: List[float], embedding2: List[float]) -> float:
        """Calculate cosine similarity between two embeddings."""
        if not embedding1 or not embedding2:
            return 0.0
        try:
            # Convert to numpy arrays
            arr1 = np.array(embedding1)
            arr2 = np.array(embedding2)
            
            # Calculate cosine similarity
            dot_product = np.dot(arr1, arr2)
            norm1 = np.linalg.norm(arr1)
            norm2 = np.linalg.norm(arr2)
            
            if norm1 == 0 or norm2 == 0:
                return 0.0
            
            similarity = dot_product / (norm1 * norm2)
            return float(np.clip(similarity, 0.0, 1.0))
        except Exception as e:
            print(f"Error calculating similarity: {e}")
            return 0.0
    
    def find_similar_skills(self, job_skills: List[str], candidate_skills: List[str]) -> Dict[str, float]:
        """Find similarity scores between job and candidate skills."""
        if not self.model or not job_skills or not candidate_skills:
            return {}
        
        try:
            job_embeddings = self.get_batch_embeddings(job_skills)
            candidate_embeddings = self.get_batch_embeddings(candidate_skills)
            
            if not job_embeddings or not candidate_embeddings:
                return {}
            
            similarities = {}
            for job_skill, job_emb in zip(job_skills, job_embeddings):
                max_similarity = 0.0
                for cand_emb in candidate_embeddings:
                    similarity = self.calculate_similarity(job_emb, cand_emb)
                    max_similarity = max(max_similarity, similarity)
                similarities[job_skill] = max_similarity
            
            return similarities
        except Exception as e:
            print(f"Error finding similar skills: {e}")
            return {}

# Global instance
embedding_service = EmbeddingService()

import os
import logging
from typing import List, Dict, Any, Tuple
from langchain_community.vectorstores import FAISS
from src.config import FAISS_INDEX_PATH
from src.embeddings import get_embedding_model

logger = logging.getLogger(__name__)

_vector_store = None

def get_vector_store():
                                                          
    global _vector_store
    if _vector_store is not None:
        return _vector_store
        
    if not os.path.exists(FAISS_INDEX_PATH):
        logger.warning(f"FAISS index not found at {FAISS_INDEX_PATH}. Please run the ingestion process first.")
        return None
        
    try:
        embedding_model = get_embedding_model()
        logger.info(f"Loading FAISS index from {FAISS_INDEX_PATH}...")
        _vector_store = FAISS.load_local(
            str(FAISS_INDEX_PATH), 
            embedding_model, 
            allow_dangerous_deserialization=True                                                    
        )
        return _vector_store
    except Exception as e:
        logger.error(f"Error loading FAISS index: {e}")
        return None

def clear_vector_store_cache():
                                                                             
    global _vector_store
    _vector_store = None

def retrieve_relevant_chunks(query: str, k: int = 4) -> List[Dict[str, Any]]:
\
\
\
       
    db = get_vector_store()
    if db is None:
        return []
        
    try:
                                                                                 
        results = db.similarity_search_with_score(query, k=k)
        
        retrieved_items = []
        for doc, l2_distance in results:
                                                                                        
            cosine_similarity = 1.0 - (float(l2_distance) / 2.0)
                                                            
            confidence_score = max(0.0, min(1.0, cosine_similarity))
            
            metadata = doc.metadata
            item = {
                "content": doc.page_content,
                "source": metadata.get("source", "unknown"),
                "file_type": metadata.get("file_type", "unknown"),
                "section": metadata.get("section", "General"),
                "page_number": metadata.get("page_number", None),
                "confidence_score": round(confidence_score, 4)
            }
            retrieved_items.append(item)
            
        return retrieved_items
        
    except Exception as e:
        logger.error(f"Error during retrieval: {e}")
        return []

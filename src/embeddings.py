import logging
from langchain_core.embeddings import Embeddings
from src.config import EMBEDDING_PROVIDER, GEMINI_API_KEY, OPENAI_API_KEY, OPENROUTER_API_KEY

logger = logging.getLogger(__name__)

class LocalEmbeddings(Embeddings):
                                                                       
    def __init__(self, model_name="all-MiniLM-L6-v2"):
        try:
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(model_name)
        except ImportError as e:
            logger.error("Failed to import sentence-transformers. Please run pip install sentence-transformers.")
            raise e

    def embed_documents(self, texts):
        return self.model.encode(texts, show_progress_bar=False).tolist()

    def embed_query(self, text):
        return self.model.encode(text, show_progress_bar=False).tolist()

class OpenRouterEmbeddings(Embeddings):
                                                                        
    def __init__(self):
        if not OPENROUTER_API_KEY:
            raise ValueError("OPENROUTER_API_KEY must be set to use OpenRouter embeddings.")
        try:
            from openai import OpenAI
            self.client = OpenAI(
                base_url="https://openrouter.ai/api/v1",
                api_key=OPENROUTER_API_KEY
            )
            self.model_name = "openai/text-embedding-3-small"
        except ImportError as e:
            logger.error("Failed to import openai. Please run pip install openai.")
            raise e

    def embed_documents(self, texts):
        response = self.client.embeddings.create(input=texts, model=self.model_name)
        return [data.embedding for data in response.data]

    def embed_query(self, text):
        response = self.client.embeddings.create(input=[text], model=self.model_name)
        return response.data[0].embedding

class GeminiEmbeddings(Embeddings):
                                            
    def __init__(self):
        if not GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY must be set to use Gemini embeddings.")
        try:
            import google.generativeai as genai
            genai.configure(api_key=GEMINI_API_KEY)
            self.model_name = "models/embedding-001"
        except ImportError as e:
            logger.error("Failed to import google-generativeai. Please run pip install google-generativeai.")
            raise e

    def embed_documents(self, texts):
        import google.generativeai as genai
        embeddings = []
        chunk_size = 100
        for i in range(0, len(texts), chunk_size):
            batch = texts[i:i + chunk_size]
            result = genai.embed_content(
                model=self.model_name,
                content=batch,
                task_type="retrieval_document"
            )
            embeddings.extend(result['embedding'])
        return embeddings

    def embed_query(self, text):
        import google.generativeai as genai
        result = genai.embed_content(
            model=self.model_name,
            content=text,
            task_type="retrieval_query"
        )
        return result['embedding']

class OpenAIEmbeddings(Embeddings):
                                     
    def __init__(self):
        if not OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY must be set to use OpenAI embeddings.")
        try:
            from openai import OpenAI
            self.client = OpenAI(api_key=OPENAI_API_KEY)
            self.model_name = "text-embedding-3-small"
        except ImportError as e:
            logger.error("Failed to import openai. Please run pip install openai.")
            raise e

    def embed_documents(self, texts):
        response = self.client.embeddings.create(input=texts, model=self.model_name)
        return [data.embedding for data in response.data]

    def embed_query(self, text):
        response = self.client.embeddings.create(input=[text], model=self.model_name)
        return response.data[0].embedding

def get_embedding_model():
\
\
       
    provider = EMBEDDING_PROVIDER
    logger.info(f"Initializing embedding model: {provider}")
    
    if provider == "local":
        return LocalEmbeddings()
    elif provider == "openrouter":
        return OpenRouterEmbeddings()
    elif provider == "gemini":
        return GeminiEmbeddings()
    elif provider == "openai":
        return OpenAIEmbeddings()
    else:
        logger.warning(f"Unknown embedding provider '{provider}'. Falling back to OpenRouter embeddings.")
        return OpenRouterEmbeddings()

import os
import re
import logging
from typing import List
from langchain_core.documents import Document
from langchain_community.vectorstores import FAISS
from pypdf import PdfReader

from src.config import DATA_DIR, FAISS_INDEX_PATH
from src.embeddings import get_embedding_model

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CustomRecursiveSplitter:
    def __init__(self, chunk_size: int = 600, chunk_overlap: int = 120):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def split_documents(self, documents: List[Document]) -> List[Document]:
        split_docs = []
        for doc in documents:
            chunks = self.split_text(doc.page_content)
            for i, chunk in enumerate(chunks):
                                          
                meta = dict(doc.metadata)
                meta["chunk_index"] = i
                split_docs.append(Document(page_content=chunk, metadata=meta))
        return split_docs

    def split_text(self, text: str) -> List[str]:
                                                            
        separators = ["\n\n", "\n", " ", ""]
        return self._split(text, separators)

    def _split(self, text: str, separators: List[str]) -> List[str]:
        if len(text) <= self.chunk_size:
            return [text]
            
        if not separators:
                                                        
            return [text[i:i+self.chunk_size] for i in range(0, len(text), self.chunk_size - self.chunk_overlap)]
            
        separator = separators[0]
        splits = text.split(separator)
        
        chunks = []
        current_chunk = ""
        
        for part in splits:
                                                                                                
            if current_chunk and len(current_chunk) + len(separator) + len(part) > self.chunk_size:
                chunks.append(current_chunk)
                overlap_start = max(0, len(current_chunk) - self.chunk_overlap)
                current_chunk = current_chunk[overlap_start:] + separator + part
            else:
                if current_chunk:
                    current_chunk += separator + part
                else:
                    current_chunk = part
                    
        if current_chunk:
            chunks.append(current_chunk)
            
        final_chunks = []
        for chunk in chunks:
            if len(chunk) > self.chunk_size:
                final_chunks.extend(self._split(chunk, separators[1:]))
            else:
                final_chunks.append(chunk)
                
        return final_chunks

def extract_section_header(content: str) -> str:
                                                                              
    match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
    if match:
        return match.group(1).strip()
    return "General Support"

def load_markdown_file(filepath: str) -> List[Document]:
                                                                      
    filename = os.path.basename(filepath)
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        
        section = extract_section_header(content)
        doc = Document(
            page_content=content,
            metadata={
                "source": filename,
                "file_type": "markdown",
                "section": section
            }
        )
        return [doc]
    except Exception as e:
        logger.error(f"Error loading markdown file {filepath}: {e}")
        return []

def load_pdf_file(filepath: str) -> List[Document]:
                                                                              
    filename = os.path.basename(filepath)
    documents = []
    try:
        reader = PdfReader(filepath)
        for i, page in enumerate(reader.pages):
            text = page.extract_text()
            if text and text.strip():
                doc = Document(
                    page_content=text,
                    metadata={
                        "source": filename,
                        "file_type": "pdf",
                        "page_number": i + 1,
                        "section": f"Page {i + 1}"
                    }
                )
                documents.append(doc)
        logger.info(f"Loaded PDF {filename} with {len(documents)} pages.")
        return documents
    except Exception as e:
        logger.error(f"Error loading PDF file {filepath}: {e}")
        return []

def load_all_documents(data_dir: str) -> List[Document]:
                                                                      
    documents = []
    if not os.path.exists(data_dir):
        logger.warning(f"Data directory {data_dir} does not exist. Creating it.")
        os.makedirs(data_dir, exist_ok=True)
        return []

    for filename in os.listdir(data_dir):
        filepath = os.path.join(data_dir, filename)
        if filename.endswith(".md"):
            documents.extend(load_markdown_file(filepath))
        elif filename.endswith(".pdf"):
            documents.extend(load_pdf_file(filepath))
        else:
            logger.debug(f"Skipping unsupported file type: {filename}")

    logger.info(f"Total documents loaded: {len(documents)}")
    return documents

def build_vector_store():
                                                                                 
    logger.info(f"Starting ingestion from directory: {DATA_DIR}")
    
    raw_docs = load_all_documents(str(DATA_DIR))
    if not raw_docs:
        logger.error("No documents found to ingest. Please place articles in the data folder first.")
        return False
        
    text_splitter = CustomRecursiveSplitter(
        chunk_size=600,
        chunk_overlap=120
    )
    
    chunks = text_splitter.split_documents(raw_docs)
    logger.info(f"Created {len(chunks)} text chunks.")
    
    embedding_model = get_embedding_model()
    logger.info("Generating embeddings and building FAISS vector database...")
    
    vector_store = FAISS.from_documents(chunks, embedding_model)
    
    os.makedirs(os.path.dirname(FAISS_INDEX_PATH), exist_ok=True)
    vector_store.save_local(str(FAISS_INDEX_PATH))
    logger.info(f"FAISS index successfully saved locally to: {FAISS_INDEX_PATH}")
    return True

if __name__ == "__main__":
    build_vector_store()

import PyPDF2
import os
import hashlib
import uuid
import asyncio
from functools import partial
from pathlib import Path
from dataclasses import dataclass
from typing import List, Dict, Optional, Set, Any
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ---------- Config ----------
EMBED_MODEL = 'sentence-transformers/all-MiniLM-L6-v2'
MAX_CHARS_PER_CHUNK = 3500    # ~600–800 tokens (rough)
CHUNK_OVERLAP_CHARS = 500      # ~80–120 tokens overlap
BATCH_SIZE = 64               # embeddings batch
MAX_EMBEDDING_LENGTH = 8000    # Maximum length for embedding input

# Initialize embedding model
# local model (sentence-transformers) used by default; fallback to TF-IDF+SVD

@dataclass
class ChunkDoc:
    chunk_id: str
    doc_id: str
    doc_title: str
    text: str
    section_path: List[str]  # empty for .txt
    page_num: Optional[int] = None
    token_count: int = 0
    embed_model: str = EMBED_MODEL
    vector_dim: int = 0
    keywords: List[str] = None
    embedding: List[float] = None  # Firestore-only path
    source_url: Optional[str] = None
    version: Optional[str] = None
    ingested_at: datetime = None

    def __post_init__(self):
        if self.keywords is None:
            self.keywords = []
        if self.embedding is None:
            self.embedding = []
        if self.ingested_at is None:
            self.ingested_at = datetime.now()

stopwords: Set[str] = {
    'the', 'and', 'a', 'to', 'of', 'in', 'for', 'on', 'at', 'by', 'an', 'is', 'it',
    'be', 'as', 'or', 'are', 'was', 'were', 'with', 'that', 'this', 'from', 'but',
    'if', 'then', 'so', 'we', 'you', 'your', 'our', 'their', 'can', 'could', 'should',
    'would', 'may', 'might', 'not', 'no', 'yes'
}


def extract_pdf_text(pdf_path: str) -> Dict[int, str]:
    """Extract text from a PDF file with page numbers."""
    with open(pdf_path, 'rb') as pdf_file:
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        pages_text = {}
        
        for page_num in range(len(pdf_reader.pages)):
            page = pdf_reader.pages[page_num]
            pages_text[page_num] = page.extract_text()
        
        return pages_text

def _compute_tfidf_svd_embeddings(texts: List[str], n_components: int = 128) -> List[List[float]]:
    """Compute TF-IDF vectors and reduce dimensionality with TruncatedSVD.

    Returns a list of dense vectors (lists of floats) matching texts order.
    """
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.decomposition import TruncatedSVD
    except Exception as e:
        print(f"sklearn not available: {e}")
        return [[] for _ in texts]

    # TF-IDF (limit features for speed/memory)
    vectorizer = TfidfVectorizer(max_features=20000, stop_words='english')
    X = vectorizer.fit_transform(texts)

    # Adjust n_components if needed
    n_features = X.shape[1]
    if n_features <= 0:
        return [[] for _ in texts]

    n_comp = min(n_components, n_features)
    if n_comp <= 0:
        n_comp = 1

    svd = TruncatedSVD(n_components=n_comp, random_state=42)
    X_reduced = svd.fit_transform(X)
    # Ensure python floats
    return [[float(x) for x in row] for row in X_reduced]

async def embed_chunks(chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Generate embeddings for chunks using a local sentence-transformers model.

    Falls back to TF-IDF+SVD if sentence-transformers is not available or encoding fails.
    """
    print("Generating embeddings with local sentence-transformers (fallback TF-IDF+SVD)...")
    texts = [c['text'][:MAX_EMBEDDING_LENGTH] for c in chunks]

    # Lazy-load sentence-transformers model
    def _load_and_encode(texts_batch: List[str]) -> List[List[float]]:
        try:
            from sentence_transformers import SentenceTransformer
        except Exception as e:
            print(f"sentence-transformers not available: {e}")
            return _compute_tfidf_svd_embeddings(texts_batch, 128)

        try:
            model = SentenceTransformer(EMBED_MODEL)
            vecs = model.encode(texts_batch, show_progress_bar=False)
            # Convert to python floats
            return [[float(x) for x in row] for row in vecs]
        except Exception as e:
            print(f"Error during sentence-transformers embedding: {e}")
            print("Falling back to TF-IDF+SVD")
            return _compute_tfidf_svd_embeddings(texts_batch, 128)

    loop = asyncio.get_running_loop()
    embeddings = await loop.run_in_executor(None, _load_and_encode, texts)

    embedded_chunks = []
    for chunk, emb in zip(chunks, embeddings):
        chunk['embedding'] = emb or []
        chunk['vector_dim'] = len(chunk['embedding'])
        chunk['embed_model'] = EMBED_MODEL if emb else 'tfidf-svd'
        embedded_chunks.append(chunk)

    print(f"Embedded {len(embedded_chunks)} chunks (model={EMBED_MODEL})")
    return embedded_chunks

def save_chunks_to_files(chunks: List[Dict[str, Any]], output_dir: str, base_filename: str) -> None:
    """Save chunks with metadata to JSON files in the specified directory."""
    import json
    
    # Create the output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Save each chunk to a separate file
    for i, chunk in enumerate(chunks):
        chunk_filename = f"{base_filename}_chunk_{i+1:03d}.json"
        chunk_path = os.path.join(output_dir, chunk_filename)
        
        # Create a copy of the chunk for saving
        chunk_data = chunk.copy()
        
        # Convert numpy arrays to lists if present
        if isinstance(chunk_data.get('embedding'), (list, tuple)):
            chunk_data['embedding'] = [float(x) for x in chunk_data['embedding']]
        
        with open(chunk_path, 'w', encoding='utf-8') as f:
            json.dump(chunk_data, f, indent=2, ensure_ascii=False)
        print(f"Saved chunk {i+1} to {chunk_path}")

async def main(pdf_path: str, chunks_dir: str = None):
    """Process a PDF file, generate embeddings, and save chunks with metadata to JSON files."""
    import json
    
    # Validate PDF path
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    
    
    # Set up chunks directory
    if chunks_dir is None:
        chunks_dir = os.path.join(os.path.dirname(pdf_path), '..', 'chunks')
    
    # Get the base filename without extension and use it as document_id
    base_filename = os.path.splitext(os.path.basename(pdf_path))[0]
    document_id = stable_id('doc', base_filename)
    
    print(f"Processing PDF: {pdf_path}")
    
    # Extract text from PDF
    print("Extracting text from PDF...")
    pages_text = extract_pdf_text(pdf_path)
    
    # Split text into chunks with metadata
    print("Splitting text into chunks...")
    chunks = chunk_text(pages_text, document_id)
    
    if not chunks:
        print("No text chunks were generated.")
        return
    
    print(f"Generated {len(chunks)} chunks")
    
    # Generate embeddings for chunks
    chunks = await embed_chunks(chunks)
    
    # Save chunks with metadata to JSON files
    print(f"Saving chunks to {chunks_dir}...")
    save_chunks_to_files(chunks, chunks_dir, base_filename)
    
    # Save summary metadata
    summary = {
        'document_id': document_id,
        'original_file': pdf_path,
        'num_pages': len(pages_text),
        'num_chunks': len(chunks),
        'processing_date': datetime.now().isoformat(),
        'embedding_model': EMBED_MODEL,
        'vector_dim': chunks[0]['vector_dim'] if chunks else None,
        'chunk_files': [f"{base_filename}_chunk_{i+1:03d}.json" for i in range(len(chunks))]
    }
    
    summary_path = os.path.join(chunks_dir, f"{base_filename}_summary.json")
    with open(summary_path, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    print(f"Saved summary to {summary_path}")
    
    print("✅ Processing complete!")

def top_keywords(text: str, k: int = 12) -> List[str]:
    """Extract the top k keywords from text, excluding stopwords."""
    import re
    counts: Dict[str, int] = {}
    # Match words containing letters, numbers, hyphens, underscores
    for raw in re.findall(r'[a-z0-9][a-z0-9\-_/]+', text.lower()):
        # Remove leading/trailing special chars
        w = re.sub(r'^[_/-]+|[_/-]+$', '', raw)
        if not w or w in stopwords or len(w) < 3:
            continue
        counts[w] = counts.get(w, 0) + 1
    
    # Sort by count and take top k
    return [w for w, _ in sorted(counts.items(), key=lambda x: x[1], reverse=True)[:k]]


def approx_token_count(s: str) -> int:
    """Approximate token count based on character length."""
    # quick proxy: ~1 token ≈ 4 chars English (varies)
    import math
    return math.ceil(len(s) / 4)

def stable_id(*parts: str) -> str:
    """Generate a stable ID from parts using SHA1."""
    h = hashlib.sha1('::'.join(parts).encode()).hexdigest()[:12]
    return f"{'_'.join(parts)}#{h}"

def chunk_text(pages_text: Dict[int, str], doc_id: str) -> List[Dict[str, any]]:
    """Split text into chunks with overlap to preserve context and add metadata."""
    import re
    
    chunks: List[Dict[str, any]] = []
    current_page = 0
    
    for page_num, text in pages_text.items():
        # Clean up newlines and tabs
        clean = text.replace('\r\n', '\n').replace('\t', '  ')
        
        # Split into paragraphs
        paras = [p.strip() for p in re.split(r'\n{2,}', clean)]
        paras = [p for p in paras if p]  # Remove empty paragraphs
        
        if not paras:
            continue
        
        buf = ''
        for p in paras:
            # If paragraph itself is huge, split by sentences
            if len(p) > MAX_CHARS_PER_CHUNK:
                sens = re.split(r'(?<=[.!?])\s+', p)
                for s in sens:
                    if len((buf + ' ' + s).strip()) > MAX_CHARS_PER_CHUNK:
                        chunk_text = buf.strip()
                        chunk_id = stable_id(doc_id, str(len(chunks)))
                        chunks.append({
                            'chunk_id': chunk_id,
                            'document_id': doc_id,
                            'text': chunk_text,
                            'page_num': page_num + 1,
                            'length': len(chunk_text),
                            'token_count': approx_token_count(chunk_text),
                            'keywords': top_keywords(chunk_text),
                            'ingested_at': datetime.now().isoformat()
                        })
                        # Start next with overlap from end of buf
                        overlap = buf[-CHUNK_OVERLAP_CHARS:]
                        buf = (overlap + '\n' + s).strip()
                    else:
                        buf = (buf + ' ' + s).strip()
                continue
            
            if len((buf + '\n\n' + p).strip()) > MAX_CHARS_PER_CHUNK:
                chunk_text = buf.strip()
                chunk_id = stable_id(doc_id, str(len(chunks)))
                chunks.append({
                    'chunk_id': chunk_id,
                    'document_id': doc_id,
                    'text': chunk_text,
                    'page_num': page_num + 1,
                    'length': len(chunk_text),
                    'token_count': approx_token_count(chunk_text),
                    'keywords': top_keywords(chunk_text),
                    'ingested_at': datetime.now().isoformat()
                })
                overlap = buf[-CHUNK_OVERLAP_CHARS:]
                buf = (overlap + '\n' + p).strip()
            else:
                buf = (buf + '\n\n' + p).strip()
        
        if buf.strip():
            chunk_text = buf.strip()
            chunk_id = stable_id(doc_id, str(len(chunks)))
            chunks.append({
                'chunk_id': chunk_id,
                'document_id': doc_id,
                'text': chunk_text,
                'page_num': page_num + 1,
                'length': len(chunk_text),
                'token_count': approx_token_count(chunk_text),
                'keywords': top_keywords(chunk_text),
                'ingested_at': datetime.now().isoformat()
            })
    
    return chunks

if __name__ == '__main__':
    # Process all PDF files under pdfFiles/real
    root = Path(__file__).resolve().parents[2]
    pdfs_dir = os.path.join(root,'pdfFiles', 'real')
    chunks_root = os.path.join(root, 'pdfFiles', 'chunks')

    if not os.path.isdir(pdfs_dir):
        print(f"PDFs directory not found: {pdfs_dir}")
    else:
        pdf_files = [os.path.join(pdfs_dir, f) for f in os.listdir(pdfs_dir) if f.lower().endswith('.pdf')]
        if not pdf_files:
            print(f"No PDF files found in {pdfs_dir}")
        for pdf_path in pdf_files:
            base_filename = os.path.splitext(os.path.basename(pdf_path))[0]
            chunks_dir = os.path.join(chunks_root)
            print(f"\n--- Processing {base_filename} ---")
            try:
                asyncio.run(main(pdf_path, chunks_dir))
            except Exception as e:
                print(f"Error processing {pdf_path}: {e}")
                import traceback
                traceback.print_exc()
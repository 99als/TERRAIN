import logging
import asyncio
from typing import List, Dict, Any
from datetime import datetime
from firebase_admin import firestore

logger = logging.getLogger(__name__)

# Hybrid Chunking Configuration
# Small chunks: Better for retrieval (finding specific facts like WiFi passwords)
# Large chunks: Better for context (comprehensive answers)
SMALL_CHUNK_SIZE = 1800  # For precise fact retrieval
SMALL_CHUNK_OVERLAP = 300
LARGE_CHUNK_SIZE = 4500  # For contextual understanding
LARGE_CHUNK_OVERLAP = 600
EMBED_MODEL = 'sentence-transformers/all-MiniLM-L6-v2'

class DocumentProcessorService:
    """Service for processing documents and storing chunks in Firestore"""
    
    def __init__(self):
        self.db = firestore.client()
    
    def chunk_text(self, text: str, document_id: str, filename: str, chunk_size: int = None, overlap: int = None, chunk_type: str = 'small', images: List[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Split text into chunks with overlap (adapted from Sam's PDFprocessor_service)
        
        Args:
            text: Text to chunk
            document_id: Document identifier
            filename: Name of the file
            chunk_size: Override default chunk size
            overlap: Override default overlap
            chunk_type: 'small' or 'large' (for hybrid chunking)
            images: Optional list of image metadata to associate with chunks
        """
        import re
        import hashlib
        
        # Set chunk parameters based on type
        if chunk_size is None:
            chunk_size = SMALL_CHUNK_SIZE if chunk_type == 'small' else LARGE_CHUNK_SIZE
        if overlap is None:
            overlap = SMALL_CHUNK_OVERLAP if chunk_type == 'small' else LARGE_CHUNK_OVERLAP
        
        chunks = []
        
        # Clean up text
        clean_text = text.replace('\r\n', '\n').replace('\t', '  ')
        
        # Split into paragraphs
        paragraphs = [p.strip() for p in re.split(r'\n{2,}', clean_text)]
        paragraphs = [p for p in paragraphs if p]
        
        if not paragraphs:
            return chunks
        
        buffer = ''
        chunk_index = 0
        
        for paragraph in paragraphs:
            # If paragraph itself is huge, split by sentences
            if len(paragraph) > chunk_size:
                sentences = re.split(r'(?<=[.!?])\s+', paragraph)
                for sentence in sentences:
                    if len((buffer + ' ' + sentence).strip()) > chunk_size:
                        if buffer.strip():
                            chunk_text = buffer.strip()
                            chunk_id = self._generate_chunk_id(document_id, chunk_index, chunk_type)
                            chunks.append({
                                'chunk_id': chunk_id,
                                'document_id': document_id,
                                'filename': filename,
                                'text': chunk_text,
                                'chunk_index': chunk_index,
                                'chunk_type': chunk_type,
                                'length': len(chunk_text),
                                'token_count': self._approximate_token_count(chunk_text),
                                'keywords': self._extract_keywords(chunk_text),
                                'created_at': datetime.now()
                            })
                            chunk_index += 1
                            
                            # Start next chunk with overlap
                            overlap_text = buffer[-overlap:] if len(buffer) > overlap else buffer
                            buffer = (overlap_text + '\n' + sentence).strip()
                        else:
                            buffer = sentence.strip()
                    else:
                        buffer = (buffer + ' ' + sentence).strip()
                continue
            
            # Normal paragraph processing
            if len((buffer + '\n\n' + paragraph).strip()) > chunk_size:
                if buffer.strip():
                    chunk_text = buffer.strip()
                    chunk_id = self._generate_chunk_id(document_id, chunk_index, chunk_type)
                    chunks.append({
                        'chunk_id': chunk_id,
                        'document_id': document_id,
                        'filename': filename,
                        'text': chunk_text,
                        'chunk_index': chunk_index,
                        'chunk_type': chunk_type,
                        'length': len(chunk_text),
                        'token_count': self._approximate_token_count(chunk_text),
                        'keywords': self._extract_keywords(chunk_text),
                        'created_at': datetime.now()
                    })
                    chunk_index += 1
                    
                    # Start next chunk with overlap
                    overlap_text = buffer[-overlap:] if len(buffer) > overlap else buffer
                    buffer = (overlap_text + '\n' + paragraph).strip()
                else:
                    buffer = paragraph.strip()
            else:
                buffer = (buffer + '\n\n' + paragraph).strip() if buffer else paragraph.strip()
        
        # Don't forget the last chunk
        if buffer.strip():
            chunk_text = buffer.strip()
            chunk_id = self._generate_chunk_id(document_id, chunk_index, chunk_type)
            chunks.append({
                'chunk_id': chunk_id,
                'document_id': document_id,
                'filename': filename,
                'text': chunk_text,
                'chunk_index': chunk_index,
                'chunk_type': chunk_type,
                'length': len(chunk_text),
                'token_count': self._approximate_token_count(chunk_text),
                'keywords': self._extract_keywords(chunk_text),
                'created_at': datetime.now()
            })
        
        # Associate images with chunks if provided
        if images:
            chunks = self._associate_images_with_chunks(chunks, images, text)
        else:
            # No images, add empty fields
            for chunk in chunks:
                chunk['image_refs'] = []
                chunk['has_images'] = False
        
        return chunks
    
    def _associate_images_with_chunks(self, chunks: List[Dict[str, Any]], 
                                     images: List[Dict[str, Any]], 
                                     full_text: str) -> List[Dict[str, Any]]:
        """
        Associate images with text chunks based on proximity
        
        Args:
            chunks: List of text chunks
            images: List of image metadata with text_position
            full_text: The complete document text
        
        Returns:
            Chunks with image_refs field populated
        """
        # Calculate text positions for each chunk in the full document
        current_pos = 0
        for chunk in chunks:
            chunk_text = chunk['text']
            # Find this chunk's position in the full text (approximate)
            chunk_pos = full_text.find(chunk_text, current_pos)
            if chunk_pos == -1:
                chunk_pos = current_pos  # Fallback
            
            chunk['text_start'] = chunk_pos
            chunk['text_end'] = chunk_pos + len(chunk_text)
            current_pos = chunk_pos + len(chunk_text)
            
            # Initialize image refs
            chunk['image_refs'] = []
        
        # Now associate images with chunks based on proximity
        position_threshold = 2000  # Characters - images within 2000 chars are "nearby"
        
        for img in images:
            img_position = img.get('text_position', 0)
            page_number = img.get('page_number', 1)
            image_index = img.get('image_index', 0)
            image_id = f"page_{page_number}_img_{image_index}"
            storage_url = img.get('storage_url', '')
            
            # Find the closest chunk(s) to this image
            for chunk in chunks:
                chunk_start = chunk.get('text_start', 0)
                chunk_end = chunk.get('text_end', 0)
                
                # Check if image is within or near this chunk
                distance_from_start = abs(img_position - chunk_start)
                distance_from_end = abs(img_position - chunk_end)
                min_distance = min(distance_from_start, distance_from_end)
                
                if min_distance < position_threshold:
                    # Image is close to this chunk
                    position = 'inline' if chunk_start <= img_position <= chunk_end else 'nearby'
                    
                    chunk['image_refs'].append({
                        'image_id': image_id,
                        'storage_url': storage_url,
                        'page_number': page_number,
                        'position': position,
                        'distance': min_distance,  # For debugging/sorting
                        'description': img.get('description', 'No description available')  # Include AI-generated description
                    })
        
        # Set has_images flag and clean up temporary fields
        for chunk in chunks:
            chunk['has_images'] = len(chunk['image_refs']) > 0
            # Remove temporary position tracking
            chunk.pop('text_start', None)
            chunk.pop('text_end', None)
            
            # Sort images by distance (closest first)
            if chunk['image_refs']:
                chunk['image_refs'].sort(key=lambda x: x.get('distance', 999999))
                # Remove distance field after sorting
                for img_ref in chunk['image_refs']:
                    img_ref.pop('distance', None)
        
        logger.info(f"Associated {len(images)} images with {sum(1 for c in chunks if c['has_images'])} chunks")
        return chunks
    
    async def create_embeddings(self, chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Create embeddings for chunks using Gemini Embeddings API
        Includes image descriptions in the text for better retrieval
        """
        try:
            import google.generativeai as genai
            
            # Debug: Count chunks with images
            chunks_with_images = sum(1 for c in chunks if c.get('has_images'))
            logger.info(f"[EMBEDDING DEBUG] {chunks_with_images} of {len(chunks)} chunks have images")
            
            # Prepare texts with image descriptions appended
            texts = []
            chunks_with_descriptions_added = 0
            for i, chunk in enumerate(chunks):
                text = chunk['text']
                
                # Append image descriptions to the text for embedding
                if chunk.get('has_images') and chunk.get('image_refs'):
                    image_descriptions = [
                        f"[Image: {img_ref.get('description', '')}]"
                        for img_ref in chunk['image_refs']
                        if img_ref.get('description')
                    ]
                    if image_descriptions:
                        text += "\n" + " ".join(image_descriptions)
                        chunks_with_descriptions_added += 1
                        # Log first few for debugging
                        if i < 3:
                            logger.info(f"[EMBEDDING DEBUG] Chunk {i} text preview: {chunk['text'][:100]}...")
                            logger.info(f"[EMBEDDING DEBUG] Added descriptions: {image_descriptions}")
                
                texts.append(text)
            
            logger.info(f"[EMBEDDING DEBUG] Added descriptions to {chunks_with_descriptions_added} chunks")
            
            # Use Gemini Embeddings API (lightweight, no model download)
            # Batch process for efficiency (max 100 per request)
            batch_size = 100
            all_embeddings = []
            
            for i in range(0, len(texts), batch_size):
                batch = texts[i:i + batch_size]
                try:
                    result = genai.embed_content(
                        model="models/text-embedding-004",
                        content=batch,
                        task_type="retrieval_document"
                    )
                    all_embeddings.extend(result['embedding'])
                except Exception as batch_error:
                    logger.error(f"Batch embedding error: {batch_error}")
                    # Fallback: process one by one
                    for text in batch:
                        try:
                            result = genai.embed_content(
                                model="models/text-embedding-004",
                                content=text,
                                task_type="retrieval_document"
                            )
                            all_embeddings.append(result['embedding'])
                        except Exception as single_error:
                            logger.error(f"Single embedding error: {single_error}")
                            # Use zero vector as fallback
                            all_embeddings.append([0.0] * 768)
            
            # Add embeddings to chunks
            for chunk, embedding in zip(chunks, all_embeddings):
                chunk['embedding'] = [float(x) for x in embedding]
                chunk['embedding_model'] = 'text-embedding-004'
                chunk['vector_dim'] = len(embedding)
            
            logger.info(f"Created embeddings for {len(chunks)} chunks using Gemini API (with image descriptions)")
            return chunks
            
        except ImportError:
            logger.warning("sentence-transformers not available, using fallback")
            return self._create_fallback_embeddings(chunks)
        except Exception as e:
            logger.error(f"Error creating embeddings: {e}")
            return self._create_fallback_embeddings(chunks)
    
    def _create_fallback_embeddings(self, chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Fallback embedding method using simple text features (no heavy dependencies)
        """
        try:
            # Try scikit-learn if available
            from sklearn.feature_extraction.text import TfidfVectorizer
            from sklearn.decomposition import TruncatedSVD
            
            # Include image descriptions in the text for embeddings (same as main method)
            texts = []
            for chunk in chunks:
                text = chunk['text']
                # Append image descriptions if present
                if 'image_refs' in chunk and chunk['image_refs']:
                    image_descriptions = [img['description'] for img in chunk['image_refs'] if 'description' in img]
                    if image_descriptions:
                        text += "\n" + " ".join(image_descriptions)
                texts.append(text)
            
            # TF-IDF
            vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
            X = vectorizer.fit_transform(texts)
            
            # SVD for dimensionality reduction
            n_components = min(128, X.shape[1])
            if n_components > 0:
                svd = TruncatedSVD(n_components=n_components, random_state=42)
                X_reduced = svd.fit_transform(X)
                
                for chunk, embedding in zip(chunks, X_reduced):
                    chunk['embedding'] = [float(x) for x in embedding]
                    chunk['embedding_model'] = 'tfidf-svd'
                    chunk['vector_dim'] = len(embedding)
            else:
                # Fallback to empty embeddings
                for chunk in chunks:
                    chunk['embedding'] = []
                    chunk['embedding_model'] = 'none'
                    chunk['vector_dim'] = 0
            
            logger.info(f"Created fallback embeddings for {len(chunks)} chunks")
            return chunks
            
        except ImportError:
            logger.warning("scikit-learn not available, using simple text features")
            # Create simple keyword-based "embeddings"
            for chunk in chunks:
                text = chunk['text'].lower()
                # Simple keyword frequency as a basic "embedding"
                keywords = self._extract_keywords(text, max_keywords=50)
                # Create a simple feature vector based on keyword presence
                chunk['embedding'] = []  # No numerical embedding without ML libs
                chunk['embedding_model'] = 'keywords-only'
                chunk['vector_dim'] = 0
                chunk['keywords_enhanced'] = keywords
            
            logger.info(f"Created keyword-based features for {len(chunks)} chunks")
            return chunks
            
        except Exception as e:
            logger.error(f"Error creating fallback embeddings: {e}")
            # Return chunks without embeddings
            for chunk in chunks:
                chunk['embedding'] = []
                chunk['embedding_model'] = 'none'
                chunk['vector_dim'] = 0
            return chunks
    
    def save_chunks_to_firestore(self, chunks: List[Dict[str, Any]]) -> bool:
        """
        Save chunks to Firestore in a document_chunks collection
        Uses batched writes to avoid "Transaction too big" errors
        Firestore limits: 500 operations per batch, ~10MB per transaction
        """
        try:
            # Save in smaller batches to avoid transaction size limits
            # Use batches of 50 to be safe with large chunks (images, embeddings)
            batch_size = 50
            total_saved = 0
            
            for i in range(0, len(chunks), batch_size):
                batch_chunks = chunks[i:i + batch_size]
                batch = self.db.batch()
                
                for chunk in batch_chunks:
                    # Create document reference
                    doc_ref = self.db.collection('document_chunks').document(chunk['chunk_id'])
                    batch.set(doc_ref, chunk)
                
                # Commit this batch
                try:
                    batch.commit()
                    total_saved += len(batch_chunks)
                    logger.info(f"Saved batch {i // batch_size + 1}: {len(batch_chunks)} chunks (total: {total_saved}/{len(chunks)})")
                except Exception as batch_error:
                    logger.error(f"Error saving batch {i // batch_size + 1}: {batch_error}")
                    # Try to save individual chunks if batch fails
                    for chunk in batch_chunks:
                        try:
                            doc_ref = self.db.collection('document_chunks').document(chunk['chunk_id'])
                            doc_ref.set(chunk)
                            total_saved += 1
                        except Exception as single_error:
                            logger.error(f"Error saving single chunk {chunk['chunk_id']}: {single_error}")
            
            logger.info(f"Successfully saved {total_saved} of {len(chunks)} chunks to Firestore")
            return total_saved == len(chunks)
            
        except Exception as e:
            logger.error(f"Error saving chunks to Firestore: {e}")
            return False
    
    def delete_document_chunks(self, document_id: str) -> bool:
        """
        Delete all chunks for a document from Firestore
        """
        try:
            # Query chunks for this document
            chunks_ref = self.db.collection('document_chunks')
            query = chunks_ref.where('document_id', '==', document_id)
            
            # Delete in batches
            docs = query.stream()
            batch = self.db.batch()
            count = 0
            
            for doc in docs:
                batch.delete(doc.reference)
                count += 1
                
                # Firestore batch limit is 500
                if count >= 500:
                    batch.commit()
                    batch = self.db.batch()
                    count = 0
            
            if count > 0:
                batch.commit()
            
            logger.info(f"Deleted chunks for document {document_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting chunks for document {document_id}: {e}")
            return False
    
    async def process_document(self, document_id: str, filename: str, text_content: str, images: List[Dict[str, Any]] = None) -> bool:
        """
        Full document processing pipeline with hybrid chunking: chunk -> embed -> store
        Creates both small chunks (for retrieval) and large chunks (for context)
        
        Args:
            document_id: Unique document identifier
            filename: Name of the file
            text_content: Extracted text content
            images: Optional list of image metadata with storage URLs
        """
        try:
            logger.info(f"Processing document {document_id} ({filename}) with hybrid chunking")
            if images:
                logger.info(f"Document has {len(images)} images to associate with chunks")
            logger.info(f"Using document_id for chunks: {document_id}")
            
            # 1. Create SMALL chunks for precise retrieval
            small_chunks = self.chunk_text(text_content, document_id, filename, chunk_type='small', images=images)
            logger.info(f"Created {len(small_chunks)} small chunks for document {document_id}")
            
            # 2. Create LARGE chunks for context
            large_chunks = self.chunk_text(text_content, document_id, filename, chunk_type='large', images=images)
            logger.info(f"Created {len(large_chunks)} large chunks for document {document_id}")
            
            # 3. Combine all chunks
            all_chunks = small_chunks + large_chunks
            
            if not all_chunks:
                logger.warning(f"No chunks created for document {document_id}")
                return True  # Not an error, just empty document
            
            logger.info(f"Total chunks created: {len(all_chunks)} ({len(small_chunks)} small + {len(large_chunks)} large)")
            if all_chunks:
                logger.info(f"Sample chunk document_id: {all_chunks[0].get('document_id')}, filename: {all_chunks[0].get('filename')}")
                chunks_with_images = sum(1 for c in all_chunks if c.get('has_images'))
                if chunks_with_images > 0:
                    logger.info(f"{chunks_with_images} chunks have associated images")
            
            # 4. Create embeddings for all chunks
            chunks_with_embeddings = await self.create_embeddings(all_chunks)
            
            # 5. Save to Firestore
            success = self.save_chunks_to_firestore(chunks_with_embeddings)
            
            if success:
                logger.info(f"Successfully processed document {document_id} with hybrid chunking")
            
            return success
            
        except Exception as e:
            logger.error(f"Error processing document {document_id}: {e}")
            return False
    
    def _generate_chunk_id(self, document_id: str, chunk_index: int, chunk_type: str = 'small') -> str:
        """Generate a unique chunk ID"""
        import hashlib
        return f"{document_id}_{chunk_type}_chunk_{chunk_index:03d}"
    
    def _approximate_token_count(self, text: str) -> int:
        """Approximate token count (adapted from Sam's system)"""
        import math
        return math.ceil(len(text) / 4)
    
    def _extract_keywords(self, text: str, max_keywords: int = 10) -> List[str]:
        """Extract keywords from text (adapted from Sam's system)"""
        import re
        from collections import Counter
        
        # Simple keyword extraction
        words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
        
        # Filter out common stop words
        stop_words = {
            'the', 'and', 'a', 'to', 'of', 'in', 'for', 'on', 'at', 'by', 'an', 'is', 'it',
            'be', 'as', 'or', 'are', 'was', 'were', 'with', 'that', 'this', 'from', 'but',
            'if', 'then', 'so', 'we', 'you', 'your', 'our', 'their', 'can', 'could', 'should',
            'would', 'may', 'might', 'not', 'no', 'yes', 'will', 'have', 'has', 'had'
        }
        
        filtered_words = [word for word in words if word not in stop_words and len(word) > 3]
        
        # Get most common words
        word_counts = Counter(filtered_words)
        return [word for word, count in word_counts.most_common(max_keywords)]

import os
import json
import math
import logging
from typing import List, Dict, Any, Tuple
import asyncio
from firebase_admin import firestore

logger = logging.getLogger(__name__)
MODEL_NAME ='sentence-transformers/all-MiniLM-L6-v2'

# Configuration
# Lower threshold helps catch specific facts that might have lower semantic similarity
MIN_SIMILARITY_THRESHOLD = 0.15  # Reduced from 0.2 for better recall
MAX_RESULTS = 10



def _load_chunks_from_firestore() -> List[Dict[str, Any]]:
    """Load all document chunks from Firestore"""
    try:
        db = firestore.client()
        chunks_ref = db.collection('document_chunks')
        docs = chunks_ref.stream()
        
        chunks = []
        for doc in docs:
            chunk_data = doc.to_dict()
            if chunk_data:
                chunks.append(chunk_data)
        
        logger.info(f"Loaded {len(chunks)} chunks from Firestore")
        return chunks
        
    except Exception as e:
        logger.error(f"Error loading chunks from Firestore: {e}")
        return []


def _load_chunk_files(chunks_dir: str) -> List[Dict[str, Any]]:
    """Legacy function for loading chunks from local files (fallback)"""
    chunks = []
    if not os.path.isdir(chunks_dir):
        logger.warning(f"Chunks directory not found: {chunks_dir}, trying Firestore instead")
        return _load_chunks_from_firestore()

    for fname in sorted(os.listdir(chunks_dir)):
        if not fname.endswith('.json'):
            continue
        path = os.path.join(chunks_dir, fname)
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                data['_source_file'] = fname
                chunks.append(data)
        except Exception:
            # skip malformed files
            continue
    
    # If no local files found, try Firestore
    if not chunks:
        logger.info("No local chunks found, trying Firestore")
        return _load_chunks_from_firestore()
    
    return chunks


def _normalize(vec: List[float]) -> List[float]:
    norm = math.sqrt(sum((x * x) for x in vec))
    if norm == 0 or math.isclose(norm, 0.0):
        return vec
    return [x / norm for x in vec]


def _cosine_sim(a: List[float], b: List[float]) -> float:
    if not a or not b:
        return 0.0
    # assume both are same length
    return sum(x * y for x, y in zip(a, b))



def _keyword_search(question: str, chunks: List[Dict[str, Any]], top_k: int) -> List[Tuple[float, Dict[str, Any]]]:
    """
    Enhanced keyword-based search for finding ANY specific details.
    Works for: names, numbers, dates, technical terms, acronyms, etc.
    """
    import re
    from collections import defaultdict
    
    # Minimal stop words - keep more words to catch specific terms
    stop_words = {'what', 'is', 'the', 'a', 'an', 'where', 'when', 'who', 'how', 'why', 
                  'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had',
                  'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might',
                  'can', 'tell', 'me', 'about', 'give', 's', 'my', 'your', 'our', 'their'}
    
    # Extract all words (including numbers, acronyms, etc.)
    query_words = re.findall(r'\b[a-zA-Z0-9]+\b', question)
    
    # Keep original case for some words (names, acronyms)
    keywords_with_case = [w for w in query_words if w.lower() not in stop_words and len(w) > 1]
    keywords_lower = [w.lower() for w in keywords_with_case]
    
    # Identify important word types
    capitalized_words = [w for w in query_words if w[0].isupper() and w not in ['What', 'Where', 'When', 'Who', 'How', 'Why']]
    numbers = [w for w in query_words if w.isdigit()]
    
    # Detect entity query patterns (e.g., "Christina phone number", "John email")
    is_entity_query = any(entity in question.lower() for entity in ['phone', 'number', 'email', 'contact', 'address'])
    has_potential_name = len(capitalized_words) > 0
    
    logger.info(f"Keyword search - Keywords: {keywords_lower[:5]}..., Names: {capitalized_words}, Entity query: {is_entity_query}")
    
    scored_chunks = []
    for chunk in chunks:
        text = chunk.get('text', '')
        text_lower = text.lower()
        score = 0.0
        matches_found = []
        
        # 1. EXACT MATCH SCORING (case-sensitive for precision)
        name_found = False
        entity_found = False
        
        for original_word in keywords_with_case:
            word_lower = original_word.lower()
            
            # Check if this is a name from our detected list
            is_name = original_word in capitalized_words
            
            # Case-sensitive match (for names, acronyms, proper nouns)
            if original_word in text:
                count = text.count(original_word)
                weight = 5.0 if is_name else 3.0  # Extra weight for names
                score += count * weight
                if count > 0:
                    matches_found.append(f"{original_word}(exact:{count})")
                    if is_name:
                        name_found = True
            # Case-insensitive match (for regular words)
            elif word_lower in text_lower:
                count = text_lower.count(word_lower)
                weight = 4.0 if is_name else 2.0  # Extra weight for names even in fuzzy
                score += count * weight
                if count > 0:
                    matches_found.append(f"{word_lower}(fuzzy:{count})")
                    if is_name:
                        name_found = True
        
        # 2. MULTI-WORD PHRASE MATCHING (for queries like "project deadline" or "wifi password")
        # If query has 2-3 key words, check if they appear close together
        if len(keywords_lower) >= 2:
            # Create bigrams and trigrams from keywords
            for i in range(len(keywords_lower) - 1):
                phrase = ' '.join(keywords_lower[i:i+2])
                if phrase in text_lower:
                    score += 5.0  # Big bonus for phrase match
                    matches_found.append(f"phrase:'{phrase}'")
            
            if len(keywords_lower) >= 3:
                for i in range(len(keywords_lower) - 2):
                    phrase = ' '.join(keywords_lower[i:i+3])
                    if phrase in text_lower:
                        score += 8.0  # Even bigger bonus for 3-word phrase
                        matches_found.append(f"phrase:'{phrase}'")
        
        # 3. NUMBER/DATE PATTERN MATCHING
        if numbers:
            # Look for any numbers in the chunk
            chunk_numbers = re.findall(r'\b\d+\b', text)
            for query_num in numbers:
                if query_num in chunk_numbers:
                    score += 4.0  # High value for number matches
                    matches_found.append(f"number:{query_num}")
        
        # 4. SPECIAL ENTITY DETECTION (universal patterns)
        entity_bonus = 0.0
        
        # Phone numbers
        if re.search(r'\d{3}[-.\s]?\d{3}[-.\s]?\d{4}', text):
            entity_bonus += 2.0
            entity_found = True
            
        # Emails
        if re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text):
            entity_bonus += 2.0
            entity_found = True
            
        # Dates (various formats: 2024-01-15, 01/15/2024, Jan 15 2024, etc.)
        date_patterns = [
            r'\d{4}-\d{2}-\d{2}',  # 2024-01-15
            r'\d{1,2}/\d{1,2}/\d{2,4}',  # 01/15/2024
            r'\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2}[,\s]+\d{4}',  # Jan 15, 2024
        ]
        for pattern in date_patterns:
            if re.search(pattern, text):
                entity_bonus += 1.5
                break
        
        # URLs
        if re.search(r'https?://[^\s]+', text):
            entity_bonus += 1.0
        
        # Money amounts
        if re.search(r'\$[\d,]+\.?\d*', text):
            entity_bonus += 1.5
        
        # Percentages
        if re.search(r'\d+\.?\d*%', text):
            entity_bonus += 1.0
        
        # Times (HH:MM format)
        if re.search(r'\d{1,2}:\d{2}\s*(am|pm|AM|PM)?', text):
            entity_bonus += 1.0
        
        score += entity_bonus
        
        # 4.5. MASSIVE BOOST for entity queries with name matches
        # If query is "[Name] [entity]" pattern and chunk has BOTH
        if is_entity_query and has_potential_name and name_found and entity_found:
            score += 20.0  # HUGE boost for this specific pattern
            matches_found.append("NAME+ENTITY_COMBO!")
            logger.debug(f"⭐ Found name+entity combo in chunk {chunk.get('chunk_id')}")
        
        # 5. KEYWORD DENSITY BONUS
        # If chunk has high density of query keywords, boost it
        if keywords_lower:
            keyword_density = sum(1 for kw in keywords_lower if kw in text_lower) / len(keywords_lower)
            if keyword_density >= 0.5:  # 50%+ of keywords present
                score += keyword_density * 3.0
                matches_found.append(f"density:{keyword_density:.2f}")
        
        if score > 0:
            scored_chunks.append((score, chunk))
            if matches_found and score > 5:  # Log significant matches
                logger.debug(f"Chunk {chunk.get('chunk_id', '?')}: score={score:.1f}, matches={', '.join(matches_found[:3])}")
        
    # Sort by score and return top_k
    scored_chunks.sort(key=lambda x: x[0], reverse=True)
    if scored_chunks:
        logger.info(f"Keyword search: {len(scored_chunks)} chunks scored, top={scored_chunks[0][0]:.1f}")
    
    return scored_chunks[:top_k * 2]  # Return more candidates for fusion


def _combine_search_results(semantic_results: List[Tuple[float, Dict]], 
                            keyword_results: List[Tuple[float, Dict]], 
                            top_k: int) -> List[Tuple[float, Dict]]:
    """
    Intelligently combine semantic and keyword search using adaptive weighting.
    Automatically adjusts weights based on query characteristics.
    """
    from collections import defaultdict
    
    # Adaptive weighting based on result overlap
    # High overlap = semantic and keyword agree = trust both equally
    # Low overlap = they disagree = trust keyword more (likely specific fact query)
    
    semantic_chunks = {c.get('chunk_id') for _, c in semantic_results}
    keyword_chunks = {c.get('chunk_id') for _, c in keyword_results}
    
    # Check if keyword results have very high scores (indicating strong matches)
    has_strong_keyword_match = keyword_results and keyword_results[0][0] > 15.0
    
    if semantic_chunks and keyword_chunks:
        overlap = len(semantic_chunks & keyword_chunks) / max(len(semantic_chunks), len(keyword_chunks))
        
        # If keyword search found strong matches, trust it heavily
        if has_strong_keyword_match:
            semantic_weight, keyword_weight = 0.2, 0.8
            logger.info(f"Strong keyword match detected, using weights: semantic={semantic_weight:.1f}, keyword={keyword_weight:.1f}")
        # If overlap is high (>50%), trust both equally
        elif overlap > 0.5:
            semantic_weight, keyword_weight = 0.5, 0.5
        # If overlap is low (<30%), trust keyword more (specific fact query)
        elif overlap > 0.3:
            semantic_weight, keyword_weight = 0.4, 0.6
        else:
            semantic_weight, keyword_weight = 0.3, 0.7
        
        if not has_strong_keyword_match:
            logger.info(f"Result overlap: {overlap:.2f}, weights: semantic={semantic_weight:.1f}, keyword={keyword_weight:.1f}")
    else:
        semantic_weight, keyword_weight = 0.5, 0.5
    
    combined_scores = defaultdict(lambda: {'chunk': None, 'score': 0.0, 'sources': []})
    
    # Add semantic results
    for rank, (score, chunk) in enumerate(semantic_results, 1):
        chunk_id = chunk.get('chunk_id')
        combined_scores[chunk_id]['chunk'] = chunk
        combined_scores[chunk_id]['score'] += (1.0 / rank) * semantic_weight
        combined_scores[chunk_id]['sources'].append('semantic')
    
    # Add keyword results
    for rank, (score, chunk) in enumerate(keyword_results, 1):
        chunk_id = chunk.get('chunk_id')
        if combined_scores[chunk_id]['chunk'] is None:
            combined_scores[chunk_id]['chunk'] = chunk
        combined_scores[chunk_id]['score'] += (1.0 / rank) * keyword_weight
        combined_scores[chunk_id]['sources'].append('keyword')
    
    # Bonus for chunks found by BOTH methods (high confidence)
    for chunk_id, info in combined_scores.items():
        if len(info['sources']) == 2:
            info['score'] *= 1.2  # 20% bonus for agreement
    
    # Sort by combined score
    results = [(info['score'], info['chunk']) for info in combined_scores.values()]
    results.sort(key=lambda x: x[0], reverse=True)
    
    if results:
        logger.info(f"Combined: {len(results)} chunks, top_score={results[0][0]:.3f}")
    
    return results[:top_k]


def find_chunks(question: str, top_k: int = 10, chunks_dir: str = None, return_scores: bool = False, chunk_type: str = 'small') -> List[str]:
    """Return top_k chunks most relevant to the question.
    
    Uses HYBRID SEARCH combining:
    1. Semantic search (embeddings) for conceptual understanding
    2. Keyword search for specific entities (names, numbers, emails)
    
    This approach is much better at finding specific facts like phone numbers.

    If return_scores is False (default) return a list of chunk texts.
    If return_scores is True return a list of tuples (score, chunk_dict).
    """
        # Load chunks from Firestore by default, with fallback to local files
    if chunks_dir is None:
        chunks = _load_chunks_from_firestore()
    else:
        chunks = _load_chunk_files(chunks_dir)
    
    # Filter by chunk type
    chunks = [c for c in chunks if c.get('chunk_type') == chunk_type]
    
    if not chunks:
        logger.warning(f"No {chunk_type} chunks found for retrieval")
        return []

    # HYBRID SEARCH: Try both semantic and keyword approaches
    semantic_results = []
    keyword_results = []
    
    # 1. Semantic search with Gemini embeddings
    try:
        import google.generativeai as genai
        
        # Get query embedding using Gemini API
        result = genai.embed_content(
            model="models/text-embedding-004",
            content=question,
            task_type="retrieval_query"
        )
        q_vec = result['embedding']
        
        # helper to coerce various vector types to plain Python lists
        def _to_list_no_numpy(v):
            if v is None:
                return []
            if hasattr(v, 'tolist'):
                try:
                    v = v.tolist()
                except Exception:
                    pass
            if isinstance(v, list) and v and isinstance(v[0], (list, tuple)):
                return list(v[0])
            return list(v)

        q_vec = _to_list_no_numpy(q_vec)
        q_vec = _normalize(q_vec)

        # Get semantic matches
        import heapq
        heap: List[Tuple[float, Dict[str, Any]]] = []

        for chunk in chunks:
            vec = chunk.get('embedding')
            if vec is None:
                continue
            vec = _to_list_no_numpy(vec)
            if not vec or len(vec) != len(q_vec):
                continue
            score = _cosine_sim(q_vec, vec)
            
            if score < MIN_SIMILARITY_THRESHOLD:
                continue
                
            entry = (float(score), chunk)
            if len(heap) < top_k * 2:  # Get more candidates for combining
                heapq.heappush(heap, entry)
            else:
                if score > heap[0][0]:
                    heapq.heapreplace(heap, entry)

        semantic_results = sorted(heap, key=lambda x: x[0], reverse=True)
        logger.info(f"Semantic search found {len(semantic_results)} results")
        
    except ImportError:
        logger.warning("google-generativeai not available, using keyword-only search")
    except Exception as e:
        logger.error(f"Error in semantic search: {e}")
        logger.warning("Falling back to keyword-only search")
    
    # 2. Keyword search
    keyword_results = _keyword_search(question, chunks, top_k * 2)
    logger.info(f"Keyword search found {len(keyword_results)} results")
    
    # 3. Combine results
    if semantic_results and keyword_results:
        # Use both
        combined_results = _combine_search_results(semantic_results, keyword_results, top_k)
        logger.info(f"Hybrid search combined to {len(combined_results)} results")
        results = combined_results
    elif semantic_results:
        # Semantic only
        results = semantic_results[:top_k]
    elif keyword_results:
        # Keyword only
        results = keyword_results[:top_k]
    else:
        # Nothing found
        logger.warning("No results from either search method")
        return []
    
    if return_scores:
        return results[:top_k]
    return [c.get('text', '') for _, c in results[:top_k]]


def _fallback_text_search(question: str, chunks: List[Dict[str, Any]], top_k: int, return_scores: bool = False) -> List[str]:
    """Fallback text search using keyword matching when embeddings aren't available"""
    import re
    from collections import Counter
    
    question_words = set(re.findall(r'\b\w+\b', question.lower()))
    scored_chunks = []
    
    for chunk in chunks:
        text = chunk.get('text', '').lower()
        chunk_words = set(re.findall(r'\b\w+\b', text))
        
        # Simple overlap score
        overlap = len(question_words.intersection(chunk_words))
        if overlap > 0:
            score = overlap / len(question_words)
            scored_chunks.append((score, chunk))
    
    # Sort by score and return top_k
    scored_chunks.sort(key=lambda x: x[0], reverse=True)
    results = scored_chunks[:top_k]
    
    if return_scores:
        return results
    return [c.get('text', '') for _, c in results]



if __name__ == '__main__':
    # quick CLI for manual testing
    import sys

    q = ' '.join(sys.argv[1:]) if len(sys.argv) > 1 else 'What is CryptDB and how does it protect confidentiality?'

    results = find_chunks(q, top_k=5, return_scores=True)
    if not results:
        print("No matching chunks found.")
    else:
        print(f"Top {len(results)} chunks for query: {q}\n")
        for i, (score, chunk) in enumerate(results, start=1):
            text = chunk.get('text', '').replace(chr(10), ' ')
            src = chunk.get('_source_file', 'unknown')
            print(f"{i:2d}. score={score:.4f}  source={src}  excerpt={text}")

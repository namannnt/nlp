# Conservative Grammar Correction Module
# Fixes grammar without changing names, places, or meanings

import os
import re
from typing import Optional, List, Dict, Set
from functools import lru_cache
import nltk
from nltk import word_tokenize, pos_tag, ne_chunk

# Initialize TextBlob availability
try:
    from textblob import TextBlob
    _TEXTBLOB_AVAILABLE = True
except ImportError:
    _TEXTBLOB_AVAILABLE = False

# Download required NLTK data
nltk.download('punkt', quiet=True)
nltk.download('averaged_perceptron_tagger', quiet=True)
nltk.download('maxent_ne_chunker', quiet=True)
nltk.download('words', quiet=True)

class ConservativeGrammarCorrector:
    """
    Conservative grammar correction that preserves names, places, and meanings
    while fixing only clear grammatical errors.
    """
    
    def __init__(self):
        self.textblob_available = _TEXTBLOB_AVAILABLE
        
        # Very basic grammar patterns for safe corrections (minimal changes)
        self.safe_patterns = [
            # Only the most obvious typos
            (r'\bteh\b', 'the'),
            (r'\badn\b', 'and'),
            (r'\brecieve\b', 'receive'),
            (r'\bthier\b', 'their'),
            
            # Only clear article errors (very conservative)
            (r'\ba\s+(hour|honest|honor)', r'an \1'),
            (r'\ban\s+(university|user|unique)', r'a \1'),
        ]
        
        # Words that should NEVER be changed (names, places, technical terms)
        self.protected_words = {
            'eldershire', 'alaric', 'finch', 'lyric', 'stanford', 'johnson',
            'sarah', 'naman', 'mittal', 'symbiosis', 'pune', 'cefr',
            'algorithm', 'algorithms', 'data', 'system', 'systems',
            'artificial', 'intelligence', 'machine', 'learning',
            'computer', 'science', 'technology', 'research'
        }
    
    def _detect_named_entities(self, text: str) -> Set[str]:
        """Detect named entities to protect them from correction."""
        protected = set()
        
        try:
            tokens = word_tokenize(text)
            pos_tags = pos_tag(tokens)
            chunks = ne_chunk(pos_tags)
            
            for chunk in chunks:
                if hasattr(chunk, 'label'):
                    # This is a named entity
                    entity_words = [token for token, pos in chunk.leaves()]
                    for word in entity_words:
                        protected.add(word.lower())
                        
        except Exception:
            pass
        
        # Also protect capitalized words (likely proper nouns)
        words = word_tokenize(text)
        for word in words:
            if word[0].isupper() and len(word) > 1 and word.isalpha():
                protected.add(word.lower())
        
        return protected
    
    def _apply_safe_corrections(self, text: str, protected_entities: Set[str]) -> str:
        """Apply only safe grammar corrections that won't change meanings."""
        corrected = text
        
        # Apply basic pattern corrections
        for pattern, replacement in self.safe_patterns:
            # Check if the correction would affect protected entities
            matches = re.finditer(pattern, corrected, flags=re.IGNORECASE)
            for match in matches:
                matched_text = match.group().lower()
                # Only apply if it doesn't contain protected words
                if not any(protected in matched_text for protected in protected_entities):
                    corrected = re.sub(pattern, replacement, corrected, flags=re.IGNORECASE)
        
        return corrected
    
    def _textblob_conservative_correction(self, text: str, protected_entities: Set[str]) -> str:
        """Use TextBlob for conservative spelling correction only."""
        if not self.textblob_available:
            return text
        
        try:
            # Split into words to check each individually
            words = word_tokenize(text)
            corrected_words = []
            
            for word in words:
                if word.lower() in protected_entities or not word.isalpha():
                    # Don't correct protected words or non-alphabetic tokens
                    corrected_words.append(word)
                else:
                    # Only correct obvious spelling mistakes
                    try:
                        blob_word = TextBlob(word)
                        corrected_word = str(blob_word.correct())
                        
                        # Only accept correction if it's a minor spelling fix
                        # (similar length and not a completely different word)
                        if (abs(len(corrected_word) - len(word)) <= 2 and 
                            corrected_word.lower() not in protected_entities):
                            corrected_words.append(corrected_word)
                        else:
                            corrected_words.append(word)
                    except:
                        corrected_words.append(word)
            
            # Reconstruct text
            corrected_text = ' '.join(corrected_words)
            
            # Fix spacing around punctuation
            corrected_text = re.sub(r'\s+([.!?,:;])', r'\1', corrected_text)
            
            return corrected_text
            
        except Exception:
            return text
    
    def correct_grammar(self, text: str, conservative: bool = True) -> str:
        """
        Main conservative grammar correction function that preserves paragraph structure.
        
        Args:
            text: Input text to correct
            conservative: Always True for this corrector
        
        Returns:
            Corrected text with preserved names, meanings, and paragraph structure
        """
        if not text or not text.strip():
            return text
        
        # Preserve paragraph structure by processing each paragraph separately
        paragraphs = text.split('\n\n')
        corrected_paragraphs = []
        
        # Detect entities to protect
        protected_entities = self._detect_named_entities(text)
        protected_entities.update(self.protected_words)
        
        for paragraph in paragraphs:
            if not paragraph.strip():
                # Preserve empty paragraphs
                corrected_paragraphs.append(paragraph)
                continue
            
            # Apply safe pattern-based corrections to this paragraph
            corrected_paragraph = self._apply_safe_corrections(paragraph, protected_entities)
            
            # Apply conservative TextBlob corrections if available
            if self.textblob_available:
                corrected_paragraph = self._textblob_conservative_correction(corrected_paragraph, protected_entities)
            
            corrected_paragraphs.append(corrected_paragraph)
        
        # Reconstruct text with original paragraph structure
        return '\n\n'.join(corrected_paragraphs)
    
    def get_correction_details(self, text: str) -> Dict[str, any]:
        """
        Get detailed correction information.
        """
        if not text or not text.strip():
            return {
                'original_text': text,
                'corrected_text': text,
                'corrections': [],
                'method': 'none'
            }
        
        protected_entities = self._detect_named_entities(text)
        protected_entities.update(self.protected_words)
        
        corrected_text = self.correct_grammar(text)
        
        # Simple correction tracking
        corrections = []
        if corrected_text != text:
            corrections.append({
                'original': text,
                'suggestion': corrected_text,
                'rule': 'conservative_correction',
                'message': 'Conservative grammar and spelling correction'
            })
        
        return {
            'original_text': text,
            'corrected_text': corrected_text,
            'corrections': corrections,
            'method': 'conservative',
            'protected_entities': len(protected_entities)
        }

# Global instance
conservative_corrector = ConservativeGrammarCorrector()

def correct_grammar(text: str) -> str:
    """
    Simple API function for conservative grammar correction.
    """
    return conservative_corrector.correct_grammar(text)

def correct_grammar_detailed(text: str) -> Dict[str, any]:
    """
    API function that returns detailed correction information.
    """
    return conservative_corrector.get_correction_details(text)
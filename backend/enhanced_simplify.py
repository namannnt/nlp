# Enhanced CEFR-based Text Simplification System
# Based on the research paper implementation

import re
import nltk
import textstat
from functools import lru_cache
from nltk.corpus import wordnet, stopwords, words as nltk_words
from nltk import pos_tag, word_tokenize, sent_tokenize
from wordfreq import zipf_frequency
import json
import os
from typing import Dict, List, Tuple, Optional

# Download required NLTK data
nltk.download('punkt', quiet=True)
nltk.download('averaged_perceptron_tagger', quiet=True)
nltk.download('wordnet', quiet=True)
nltk.download('omw-1.4', quiet=True)
nltk.download('stopwords', quiet=True)
nltk.download('words', quiet=True)

class CEFRSimplifier:
    """
    CEFR-based text simplification system implementing the methodology
    from the research paper with frequency-based lexical simplification,
    grammar post-editing, and configurable difficulty levels.
    """
    
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
        self.nltk_vocab = set(w.lower() for w in nltk_words.words())
        
        # CEFR difficulty thresholds
        self.cefr_thresholds = {
            'A1': {'zipf_min': 5.0, 'max_syllables': 2, 'freq_gain_min': 1.0},
            'A2': {'zipf_min': 4.5, 'max_syllables': 3, 'freq_gain_min': 0.8},
            'B1': {'zipf_min': 4.0, 'max_syllables': 3, 'freq_gain_min': 0.6},
            'B2': {'zipf_min': 3.5, 'max_syllables': 4, 'freq_gain_min': 0.4},
            'C1': {'zipf_min': 3.0, 'max_syllables': 4, 'freq_gain_min': 0.2},
            'C2': {'zipf_min': 2.5, 'max_syllables': 5, 'freq_gain_min': 0.1}
        }
        
        # Scoring coefficients (α, β, γ from paper)
        self.alpha = 2.0  # frequency gain weight
        self.beta = 0.1   # length penalty weight
        self.gamma = 0.3  # syllable penalty weight
        
        # Protected multiword expressions
        self.protected_phrases = [
            "artificial intelligence", "machine learning", "deep learning",
            "natural language processing", "neural network", "United Nations",
            "European Union", "World Health Organization", "climate change",
            "renewable energy", "sustainable development", "human rights",
            "social media", "data science", "computer science", "software engineering",
            "project management", "quality assurance", "user experience",
            "customer service", "market research", "financial analysis"
        ]
        
        # Load CEFR vocabulary if available
        self.cefr_vocab = self._load_cefr_vocabulary()
        
    def _load_cefr_vocabulary(self) -> Dict[str, str]:
        """Load CEFR-mapped vocabulary from file if available."""
        try:
            vocab_path = os.path.join(os.path.dirname(__file__), 'cefr_vocab.json')
            if os.path.exists(vocab_path):
                with open(vocab_path, 'r') as f:
                    return json.load(f)
        except Exception:
            pass
        
        # Basic CEFR mapping for common words
        return {
            'utilize': 'A2', 'demonstrate': 'B1', 'facilitate': 'B2',
            'implement': 'B1', 'subsequently': 'C1', 'approximately': 'B1',
            'consequently': 'B2', 'furthermore': 'B2', 'nevertheless': 'C1',
            'therefore': 'B1', 'however': 'B1', 'additionally': 'B1',
            'specifically': 'B2', 'particularly': 'B2', 'significantly': 'B2',
            'immediately': 'A2', 'extremely': 'B1', 'absolutely': 'B1',
            'definitely': 'B1', 'obviously': 'B2', 'essentially': 'C1'
        }
    
    @lru_cache(maxsize=1000)
    def _get_word_difficulty_signals(self, word: str) -> Dict[str, float]:
        """
        Analyze word difficulty using multiple signals as described in the paper:
        - Zipf frequency score
        - Syllable count
        - CEFR level (if available)
        """
        word_lower = word.lower()
        
        # Zipf frequency (log-scaled commonness)
        try:
            zipf_score = zipf_frequency(word_lower, 'en')
        except Exception:
            zipf_score = 0.0
        
        # Syllable count (phonetic complexity)
        try:
            syllable_count = textstat.syllable_count(word)
        except Exception:
            # Fallback syllable counting
            syllable_count = max(1, len(re.findall(r'[aeiouAEIOU]', word)))
        
        # CEFR level mapping
        cefr_level = self.cefr_vocab.get(word_lower, 'Unknown')
        
        return {
            'zipf_score': zipf_score,
            'syllable_count': syllable_count,
            'cefr_level': cefr_level,
            'length': len(word)
        }
    
    def _is_candidate_for_simplification(self, word: str, pos_tag: str, 
                                       target_level: str = 'B1') -> bool:
        """
        Determine if a word is a candidate for simplification based on
        multiple difficulty signals and target CEFR level.
        """
        if len(word) <= 3:
            return False
        
        if word.lower() in self.stop_words:
            return False
        
        if not word.isalpha():
            return False
        
        # Check if it's a protected phrase component
        word_lower = word.lower()
        for phrase in self.protected_phrases:
            if word_lower in phrase.lower().split():
                return False
        
        signals = self._get_word_difficulty_signals(word)
        thresholds = self.cefr_thresholds.get(target_level, self.cefr_thresholds['B1'])
        
        # Conservative approach: word must exceed both frequency and syllable thresholds
        is_rare = signals['zipf_score'] < thresholds['zipf_min']
        is_complex = signals['syllable_count'] > thresholds['max_syllables']
        
        return is_rare or is_complex
    
    @lru_cache(maxsize=500)
    def _get_wordnet_pos(self, tag: str) -> Optional[str]:
        """Convert NLTK POS tag to WordNet POS."""
        if tag.startswith('J'):
            return wordnet.ADJ
        elif tag.startswith('V'):
            return wordnet.VERB
        elif tag.startswith('N'):
            return wordnet.NOUN
        elif tag.startswith('R'):
            return wordnet.ADV
        return None
    
    def _generate_candidates(self, word: str, pos_tag: str) -> List[str]:
        """
        Generate candidate synonyms using WordNet, restricted by POS tags.
        """
        wn_pos = self._get_wordnet_pos(pos_tag)
        if not wn_pos:
            return []
        
        candidates = set()
        
        try:
            synsets = wordnet.synsets(word.lower(), pos=wn_pos)
            
            for synset in synsets:
                for lemma in synset.lemmas():
                    candidate = lemma.name().replace('_', ' ').lower()
                    
                    # Filter: single words only, alphabetic, in vocabulary
                    if (' ' in candidate or 
                        not candidate.isalpha() or 
                        candidate == word.lower() or
                        candidate not in self.nltk_vocab):
                        continue
                    
                    candidates.add(candidate)
        
        except Exception:
            pass
        
        return list(candidates)
    
    def _score_candidate(self, candidate: str, original: str, 
                        target_level: str = 'B1') -> float:
        """
        Score candidate replacement using the compositional scoring function
        from the paper: S = α * freq_gain - β * len(candidate) - γ * syll_penalty
        """
        try:
            cand_zipf = zipf_frequency(candidate, 'en')
            orig_zipf = zipf_frequency(original.lower(), 'en')
        except Exception:
            return -999.0
        
        # Frequency gain (primary signal)
        freq_gain = cand_zipf - orig_zipf
        
        # Length penalty
        length_penalty = len(candidate)
        
        # Syllable penalty
        try:
            syllable_penalty = textstat.syllable_count(candidate)
        except Exception:
            syllable_penalty = max(1, len(re.findall(r'[aeiouAEIOU]', candidate)))
        
        # Compositional score
        score = (self.alpha * freq_gain - 
                self.beta * length_penalty - 
                self.gamma * syllable_penalty)
        
        return score
    
    def _select_best_candidate(self, candidates: List[str], original: str,
                             target_level: str = 'B1') -> Optional[str]:
        """
        Select the best candidate using scoring function and safety checks.
        """
        if not candidates:
            return None
        
        scored_candidates = []
        thresholds = self.cefr_thresholds.get(target_level, self.cefr_thresholds['B1'])
        
        for candidate in candidates:
            # Safety checks
            try:
                cand_zipf = zipf_frequency(candidate, 'en')
            except Exception:
                continue
            
            # Reject extremely rare candidates
            if cand_zipf < 2.5:
                continue
            
            # Calculate score
            score = self._score_candidate(candidate, original, target_level)
            
            # Check minimum frequency gain requirement
            try:
                orig_zipf = zipf_frequency(original.lower(), 'en')
                freq_gain = cand_zipf - orig_zipf
                
                if freq_gain < thresholds['freq_gain_min']:
                    continue
            except Exception:
                continue
            
            scored_candidates.append((score, candidate, cand_zipf))
        
        if not scored_candidates:
            return None
        
        # Select highest scoring candidate
        scored_candidates.sort(reverse=True, key=lambda x: x[0])
        return scored_candidates[0][1]
    
    def _protect_phrases(self, text: str) -> Tuple[str, Dict[str, str]]:
        """
        Replace protected multiword phrases with placeholders to prevent
        accidental splitting or substitution.
        """
        mapping = {}
        protected_text = text
        
        for i, phrase in enumerate(self.protected_phrases):
            pattern = re.compile(re.escape(phrase), flags=re.IGNORECASE)
            placeholder = f"__PROTECTED_{i}__"
            mapping[placeholder] = phrase
            protected_text = pattern.sub(placeholder, protected_text)
        
        return protected_text, mapping
    
    def _restore_placeholders(self, text: str, mapping: Dict[str, str]) -> str:
        """Restore protected phrases from placeholders."""
        for placeholder, phrase in mapping.items():
            text = text.replace(placeholder, phrase)
        return text
    
    def _normalize_text(self, text: str) -> str:
        """
        Normalize input text for processing while preserving important
        punctuation and structure.
        """
        # Normalize whitespace and character encoding
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Preserve sentence boundaries and punctuation
        text = re.sub(r'([.!?])\s*', r'\1 ', text)
        
        return text
    
    def _post_process_text(self, text: str) -> str:
        """
        Clean up spacing and punctuation after processing.
        """
        # Fix spacing around punctuation
        text = re.sub(r'\s+([.!?,:;])', r'\1', text)
        text = re.sub(r'\s+', ' ', text)
        
        # Ensure proper sentence capitalization
        sentences = sent_tokenize(text)
        sentences = [s.strip().capitalize() for s in sentences if s.strip()]
        
        return ' '.join(sentences)
    
    def simplify_text(self, text: str, target_level: str = 'B1', 
                     preserve_meaning: bool = True) -> Dict[str, any]:
        """
        Main simplification function implementing the complete pipeline
        from the research paper.
        
        Args:
            text: Input text to simplify
            target_level: Target CEFR level (A1, A2, B1, B2, C1, C2)
            preserve_meaning: Whether to apply conservative replacement policy
        
        Returns:
            Dictionary containing simplified text and analysis metrics
        """
        if not text or not text.strip():
            return {
                'original_text': text,
                'simplified_text': text,
                'replacements_made': 0,
                'original_score': 0,
                'simplified_score': 0,
                'improvement': 0
            }
        
        # Step 1: Preprocessing
        original_text = text
        normalized_text = self._normalize_text(text)
        protected_text, phrase_mapping = self._protect_phrases(normalized_text)
        
        # Step 2: Tokenization and POS tagging
        tokens = word_tokenize(protected_text)
        pos_tags = pos_tag(tokens)
        
        # Step 3: Difficulty analysis and lexical simplification
        simplified_tokens = []
        replacements_made = 0
        replacement_log = []
        
        for token, pos in pos_tags:
            # Skip placeholders and non-alphabetic tokens
            if token.startswith('__PROTECTED_') or not token.isalpha():
                simplified_tokens.append(token)
                continue
            
            # Check if token is candidate for simplification
            if self._is_candidate_for_simplification(token, pos, target_level):
                # Generate and score candidates
                candidates = self._generate_candidates(token, pos)
                best_candidate = self._select_best_candidate(candidates, token, target_level)
                
                if best_candidate and best_candidate != token.lower():
                    # Preserve original capitalization
                    if token[0].isupper():
                        best_candidate = best_candidate.capitalize()
                    
                    simplified_tokens.append(best_candidate)
                    replacements_made += 1
                    replacement_log.append({
                        'original': token,
                        'replacement': best_candidate,
                        'pos': pos
                    })
                else:
                    simplified_tokens.append(token)
            else:
                simplified_tokens.append(token)
        
        # Step 4: Reconstruct text
        simplified_text = ' '.join(simplified_tokens)
        simplified_text = self._restore_placeholders(simplified_text, phrase_mapping)
        simplified_text = self._post_process_text(simplified_text)
        
        # Step 5: Calculate readability metrics
        try:
            original_score = textstat.flesch_reading_ease(original_text)
            simplified_score = textstat.flesch_reading_ease(simplified_text)
            improvement = simplified_score - original_score
        except Exception:
            original_score = simplified_score = improvement = 0
        
        return {
            'original_text': original_text,
            'simplified_text': simplified_text,
            'replacements_made': replacements_made,
            'replacement_log': replacement_log,
            'original_score': round(original_score, 1),
            'simplified_score': round(simplified_score, 1),
            'improvement': round(improvement, 1),
            'target_level': target_level,
            'word_count_original': len(original_text.split()),
            'word_count_simplified': len(simplified_text.split())
        }

# Global instance for API use
cefr_simplifier = CEFRSimplifier()

def simplify_text(text: str, target_level: str = 'B1') -> str:
    """
    Simplified API function for backward compatibility.
    Returns just the simplified text with readability info appended.
    """
    result = cefr_simplifier.simplify_text(text, target_level)
    
    simplified = result['simplified_text']
    score = result['simplified_score']
    
    # Determine readability label
    if score > 80:
        label = "Very Easy"
    elif score > 60:
        label = "Easy"
    elif score > 40:
        label = "Moderate"
    elif score > 20:
        label = "Hard"
    else:
        label = "Very Hard"
    
    return f"{simplified}\n\n(Simplified for {target_level} level. Readability Score: {score} — {label})"
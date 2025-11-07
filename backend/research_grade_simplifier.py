# Research-Grade CEFR Text Simplification System
# Implementing the exact methodology from the research paper by Naman Mittal

import re
import nltk
import textstat
import functools
from functools import lru_cache
from nltk.corpus import wordnet, stopwords, words as nltk_words
from nltk import pos_tag, word_tokenize, sent_tokenize, ne_chunk
from wordfreq import zipf_frequency
import json
import os
from typing import Dict, List, Tuple, Optional, Set
import math

# Download required NLTK data
nltk.download('punkt', quiet=True)
nltk.download('averaged_perceptron_tagger', quiet=True)
nltk.download('wordnet', quiet=True)
nltk.download('omw-1.4', quiet=True)
nltk.download('stopwords', quiet=True)
nltk.download('words', quiet=True)
nltk.download('maxent_ne_chunker', quiet=True)

class ResearchGradeSimplifier:
    """
    Research-grade CEFR-based text simplification implementing the exact methodology
    from "CEFR-Based Text Simplification and Grammar Correction Web Application 
    with Integrated Text-to Speech for Adaptive Language Learning"
    """
    
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
        self.nltk_vocab = set(w.lower() for w in nltk_words.words())
        
        # Balanced CEFR thresholds - simplify difficult words effectively
        self.cefr_thresholds = {
            'A1': {'zipf_min': 5.5, 'max_syllables': 2, 'min_length': 4, 'freq_gain_min': 0.3},
            'A2': {'zipf_min': 5.0, 'max_syllables': 2, 'min_length': 4, 'freq_gain_min': 0.3},
            'B1': {'zipf_min': 4.5, 'max_syllables': 2, 'min_length': 4, 'freq_gain_min': 0.3},
            'B2': {'zipf_min': 4.2, 'max_syllables': 3, 'min_length': 5, 'freq_gain_min': 0.25},
            'C1': {'zipf_min': 3.8, 'max_syllables': 3, 'min_length': 5, 'freq_gain_min': 0.2},
            'C2': {'zipf_min': 3.5, 'max_syllables': 4, 'min_length': 6, 'freq_gain_min': 0.2}
        }
        
        # Compositional scoring coefficients (α, β, γ from paper)
        self.alpha = 3.0  # freq_gain weight (emphasized as per paper)
        self.beta = 0.1   # length penalty weight
        self.gamma = 0.5  # syllable penalty weight
        
        # Protected multiword expressions (as mentioned in paper)
        self.protected_phrases = [
            "United Nations", "artificial intelligence", "machine learning",
            "natural language processing", "European Union", "World Health Organization",
            "climate change", "renewable energy", "sustainable development",
            "human rights", "social media", "data science", "computer science",
            "software engineering", "project management", "quality assurance"
        ]
        
        # CEFR-mapped vocabulary (experimental as mentioned in paper)
        self.cefr_vocabulary = self._load_cefr_vocabulary()
        
        # Curated replacement dictionary for domain-specific terms
        self.domain_replacements = {
            # Academic terms
            'utilize': 'use', 'utilization': 'use', 'utilizes': 'uses',
            'demonstrate': 'show', 'demonstrates': 'shows', 'demonstrated': 'showed',
            'facilitate': 'help', 'facilitates': 'helps', 'facilitated': 'helped',
            'implement': 'do', 'implements': 'does', 'implemented': 'did',
            'methodology': 'method', 'methodologies': 'methods',
            'subsequently': 'then', 'consequently': 'so', 'therefore': 'so',
            'furthermore': 'also', 'moreover': 'also', 'additionally': 'also',
            'nevertheless': 'but', 'however': 'but', 'nonetheless': 'but',
            'approximately': 'about', 'essentially': 'basically',
            'specifically': 'exactly', 'particularly': 'especially',
            'significantly': 'much', 'considerably': 'much',
            'immediately': 'right away', 'instantly': 'right away',
            'comprehensive': 'complete', 'extensive': 'wide', 'substantial': 'large',
            'sophisticated': 'advanced', 'complex': 'complicated', 'intricate': 'detailed',
            'optimization': 'improvement', 'enhancement': 'improvement',
            'implementation': 'use', 'application': 'use', 'execution': 'doing',
            'establishment': 'setup', 'development': 'growth',
            'requirement': 'need', 'necessity': 'need', 'prerequisite': 'requirement',
            'characteristic': 'feature', 'attribute': 'quality', 'property': 'feature',
            'phenomenon': 'event', 'occurrence': 'event', 'manifestation': 'sign',
            'configuration': 'setup', 'arrangement': 'layout',
            'documentation': 'records', 'specification': 'details',
            'recommendation': 'advice', 'suggestion': 'idea',
            'consideration': 'thought', 'determination': 'decision',
            # Literary and descriptive words
            'magnificent': 'great', 'extraordinary': 'amazing', 'remarkable': 'notable',
            'gorgeous': 'beautiful', 'stunning': 'amazing',
            'delicate': 'fragile', 'tender': 'gentle',
            'illuminate': 'light', 'illuminates': 'lights', 'illuminated': 'lit',
            'shimmer': 'shine', 'glisten': 'shine', 'sparkle': 'shine',
            'tranquil': 'calm', 'serene': 'peaceful',
            'subtle': 'slight', 'faint': 'weak',
            'eternal': 'endless', 'infinite': 'endless', 'boundless': 'endless',
            'profound': 'deep', 'intense': 'strong', 'vivid': 'bright',
            'radiant': 'bright', 'luminous': 'bright', 'brilliant': 'bright',
            'graceful': 'elegant', 'exquisite': 'beautiful',
            'enchanting': 'charming', 'captivating': 'fascinating', 'mesmerizing': 'fascinating',
            'symphony': 'music', 'melody': 'tune',
            'masterpiece': 'great work',
            'essence': 'core', 'fundamental': 'basic',
            'journey': 'trip', 'voyage': 'trip',
            # Rare/uncommon words (ONLY safe, single-word replacements that preserve grammar)
            'horologist': 'watchmaker',
            'viscous': 'thick',
            'audacious': 'bold',
            'meticulous': 'careful', 'meticulously': 'carefully',
            'peculiar': 'strange', 'peculiarly': 'strangely',
            'labyrinth': 'maze',
            'ephemeral': 'brief', 'transient': 'brief', 'fleeting': 'brief',
            'ubiquitous': 'common', 'omnipresent': 'everywhere',
            'enigmatic': 'mysterious', 'cryptic': 'mysterious',
            'eloquent': 'articulate',
            'pristine': 'perfect', 'immaculate': 'perfect',
            'voracious': 'eager',
            'commence': 'start', 'commences': 'starts', 'commenced': 'started',
            'terminate': 'end', 'terminates': 'ends', 'terminated': 'ended',
            'acquire': 'get', 'acquires': 'gets', 'acquired': 'got',
            'possess': 'have', 'possesses': 'has', 'possessed': 'had',
            'comprehend': 'understand', 'comprehends': 'understands', 'comprehended': 'understood',
            'perceive': 'see', 'perceives': 'sees', 'perceived': 'saw',
            'ascertain': 'find out', 'ascertains': 'finds out', 'ascertained': 'found out'
        }
        
        # Stoplist for inappropriate replacements (names, proper nouns, etc.)
        self.replacement_stoplist = {
            'names', 'proper', 'nouns', 'entities', 'technical', 'terms',
            'abbreviations', 'acronyms', 'brands', 'locations', 'people'
        }
    
    def _load_cefr_vocabulary(self) -> Dict[str, str]:
        """Load CEFR-mapped lexicon for experimental CEFR mapping (as mentioned in paper)."""
        # Basic CEFR mapping - can be extended with external resources
        return {
            'the': 'A1', 'be': 'A1', 'have': 'A1', 'do': 'A1', 'say': 'A1', 'get': 'A1',
            'make': 'A1', 'go': 'A1', 'know': 'A1', 'take': 'A1', 'see': 'A1', 'come': 'A1',
            'think': 'A2', 'look': 'A2', 'want': 'A2', 'give': 'A2', 'use': 'A2', 'find': 'A2',
            'tell': 'A2', 'ask': 'A2', 'work': 'A2', 'seem': 'A2', 'feel': 'A2', 'try': 'A2',
            'leave': 'B1', 'call': 'B1', 'good': 'A1', 'new': 'A1', 'first': 'A1', 'last': 'A2',
            'long': 'A2', 'great': 'A2', 'little': 'A2', 'own': 'B1', 'other': 'A2', 'old': 'A1',
            'right': 'A2', 'big': 'A1', 'high': 'A2', 'different': 'B1', 'small': 'A1',
            'large': 'B1', 'next': 'A2', 'early': 'B1', 'young': 'A2', 'important': 'B1',
            'few': 'B1', 'public': 'B1', 'bad': 'A2', 'same': 'A2', 'able': 'B1'
        }
    
    @lru_cache(maxsize=1000)
    def _get_word_difficulty_signals(self, word: str) -> Dict[str, float]:
        """
        Analyze word difficulty using multiple complementary signals as described in paper:
        1. Zipf frequency measure (wordfreq)
        2. Syllable count (textstat) 
        3. CEFR level mapping
        """
        word_lower = word.lower()
        
        # Signal 1: Zipf frequency (log-scaled commonness measure)
        try:
            zipf_score = zipf_frequency(word_lower, 'en')
        except Exception:
            zipf_score = 0.0
        
        # Signal 2: Syllable count (phonetic complexity)
        try:
            syllable_count = textstat.syllable_count(word)
        except Exception:
            # Fallback syllable counting
            syllable_count = max(1, len(re.findall(r'[aeiouAEIOU]', word)))
        
        # Signal 3: CEFR level mapping
        cefr_level = self.cefr_vocabulary.get(word_lower, 'Unknown')
        
        return {
            'zipf_score': zipf_score,
            'syllable_count': syllable_count,
            'cefr_level': cefr_level,
            'length': len(word)
        }
    
    def _is_candidate_for_simplification(self, word: str, pos_tag: str, target_level: str) -> bool:
        """
        Determine if a token qualifies as candidate for simplification using multiple
        complementary signals (balanced settings for effective simplification).
        """
        if len(word) <= 3:  # Preserve sentence scaffolding
            return False
        
        if word.lower() in self.stop_words:
            return False
        
        if not word.isalpha():
            return False
        
        # Check against protected phrases and stoplist
        word_lower = word.lower()
        for phrase in self.protected_phrases:
            if word_lower in phrase.lower().split():
                return False
        
        if word_lower in self.replacement_stoplist:
            return False
        
        # Get difficulty signals
        signals = self._get_word_difficulty_signals(word)
        thresholds = self.cefr_thresholds.get(target_level, self.cefr_thresholds['B1'])
        
        # More aggressive approach: word should be rare OR complex (not both required)
        is_rare = signals['zipf_score'] < thresholds['zipf_min']
        is_long = signals['length'] >= thresholds['min_length']
        is_complex = signals['syllable_count'] >= thresholds['max_syllables']
        
        # Simplify if word is rare, OR if it's both long and complex
        return is_rare or (is_long and is_complex)
    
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
    
    def _generate_candidate_synonyms(self, word: str, pos_tag: str) -> List[str]:
        """
        Generate candidate synonyms using WordNet restricted by POS tags
        (as described in paper methodology).
        """
        wn_pos = self._get_wordnet_pos(pos_tag)
        if not wn_pos:
            return []
        
        candidates = set()
        
        try:
            # Get WordNet synsets for the word with POS restriction
            synsets = wordnet.synsets(word.lower(), pos=wn_pos)
            
            for synset in synsets:
                for lemma in synset.lemmas():
                    candidate = lemma.name().replace('_', ' ').lower()
                    
                    # Filter to single-word alphabetic tokens in NLTK vocabulary
                    if (' ' not in candidate and 
                        candidate.isalpha() and 
                        candidate != word.lower() and
                        candidate in self.nltk_vocab):
                        candidates.add(candidate)
        
        except Exception:
            pass
        
        return list(candidates)
    
    def _compute_candidate_score(self, candidate: str, original: str, target_level: str) -> float:
        """
        Compositional scoring function as described in paper:
        S = α * freq_gain - β * len(candidate) - γ * syll_penalty
        """
        try:
            # Get frequency scores
            cand_zipf = zipf_frequency(candidate, 'en')
            orig_zipf = zipf_frequency(original.lower(), 'en')
            
            # Frequency gain (primary signal)
            freq_gain = cand_zipf - orig_zipf
            
            # Length penalty (favors shorter words)
            length_penalty = len(candidate)
            
            # Syllable penalty (favors fewer syllables)
            try:
                syll_penalty = textstat.syllable_count(candidate)
            except Exception:
                syll_penalty = max(1, len(re.findall(r'[aeiouAEIOU]', candidate)))
            
            # Compositional score with tunable coefficients
            score = (self.alpha * freq_gain - 
                    self.beta * length_penalty - 
                    self.gamma * syll_penalty)
            
            return score
            
        except Exception:
            return -999.0
    
    def _is_valid_replacement(self, original: str, candidate: str) -> bool:
        """
        Validate that the replacement makes semantic and phonetic sense.
        Prevents incorrect substitutions like 'years' for 'gears' or 'paradol' for 'paradox'.
        """
        orig_lower = original.lower()
        cand_lower = candidate.lower()
        
        # Don't replace if words are too similar (likely phonetic errors)
        # Check edit distance
        def levenshtein_distance(s1: str, s2: str) -> int:
            if len(s1) < len(s2):
                return levenshtein_distance(s2, s1)
            if len(s2) == 0:
                return len(s1)
            previous_row = range(len(s2) + 1)
            for i, c1 in enumerate(s1):
                current_row = [i + 1]
                for j, c2 in enumerate(s2):
                    insertions = previous_row[j + 1] + 1
                    deletions = current_row[j] + 1
                    substitutions = previous_row[j] + (c1 != c2)
                    current_row.append(min(insertions, deletions, substitutions))
                previous_row = current_row
            return previous_row[-1]
        
        edit_dist = levenshtein_distance(orig_lower, cand_lower)
        
        # If words are very similar (1-2 char difference), they might be phonetic errors
        # Only allow if candidate is MUCH more common
        if edit_dist <= 2 and len(orig_lower) > 4:
            try:
                orig_zipf = zipf_frequency(orig_lower, 'en')
                cand_zipf = zipf_frequency(cand_lower, 'en')
                # Require 2.0+ zipf gain for similar words
                if cand_zipf - orig_zipf < 2.0:
                    return False
            except:
                return False
        
        # Check if candidate shares meaningful prefix/suffix with original
        # This helps preserve word families (e.g., don't replace 'gears' with 'years')
        if len(orig_lower) >= 4 and len(cand_lower) >= 4:
            # Check if they share first 3 chars but are different words
            if orig_lower[:3] == cand_lower[:3] and orig_lower != cand_lower:
                # Likely same word family, be very conservative
                try:
                    orig_zipf = zipf_frequency(orig_lower, 'en')
                    cand_zipf = zipf_frequency(cand_lower, 'en')
                    if cand_zipf - orig_zipf < 1.5:
                        return False
                except:
                    return False
        
        # Don't replace if candidate is actually less common
        try:
            orig_zipf = zipf_frequency(orig_lower, 'en')
            cand_zipf = zipf_frequency(cand_lower, 'en')
            if cand_zipf <= orig_zipf:
                return False
        except:
            return False
        
        # Check that candidate is a real, common English word
        if cand_lower not in self.nltk_vocab:
            return False
        
        return True
    
    def _select_best_candidate(self, candidates: List[str], original: str, 
                             target_level: str) -> Optional[str]:
        """
        Select highest-scoring candidate with safety checks and meaningful frequency gain.
        """
        if not candidates:
            return None
        
        scored_candidates = []
        thresholds = self.cefr_thresholds.get(target_level, self.cefr_thresholds['B1'])
        
        for candidate in candidates:
            # Validate replacement first
            if not self._is_valid_replacement(original, candidate):
                continue
            
            # Discard candidates with too-low absolute frequency
            try:
                cand_zipf = zipf_frequency(candidate, 'en')
                if cand_zipf < 3.0:  # Candidate must be reasonably common
                    continue
            except Exception:
                continue
            
            # Compute score
            score = self._compute_candidate_score(candidate, original, target_level)
            
            # Check for meaningful frequency gain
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
        
        # Select highest-scoring candidate
        scored_candidates.sort(reverse=True, key=lambda x: x[0])
        best_candidate = scored_candidates[0][1]
        
        # Final safety checks
        if len(best_candidate) <= 3:  # Avoid replacing function words
            return None
        
        return best_candidate
    
    def _protect_multiword_phrases(self, text: str) -> Tuple[str, Dict[str, str]]:
        """
        Replace protected multiword expressions with underscore placeholders
        to prevent accidental splitting or partial substitution.
        """
        mapping = {}
        protected_text = text
        
        for i, phrase in enumerate(self.protected_phrases):
            pattern = re.compile(re.escape(phrase), flags=re.IGNORECASE)
            placeholder = f"__PROTECTED_{i}__"
            mapping[placeholder] = phrase
            protected_text = pattern.sub(placeholder, protected_text)
        
        return protected_text, mapping
    
    def _restore_protected_phrases(self, text: str, mapping: Dict[str, str]) -> str:
        """Restore protected multiword expressions from placeholders."""
        for placeholder, phrase in mapping.items():
            text = text.replace(placeholder, phrase)
        return text
    
    def _normalize_text(self, text: str) -> str:
        """
        Preprocessing stage: normalize input text for whitespace, punctuation,
        and character encoding to reduce tokenization noise while preserving paragraph structure.
        """
        # Split into paragraphs first to preserve structure
        paragraphs = text.split('\n\n')
        
        normalized_paragraphs = []
        for paragraph in paragraphs:
            if not paragraph.strip():
                continue
            
            # Normalize whitespace within each paragraph
            # Replace multiple spaces, tabs with single space
            para = re.sub(r'[ \t]+', ' ', paragraph)
            # Replace single newlines with spaces within paragraph
            para = re.sub(r'\n', ' ', para)
            # Clean up extra spaces
            para = re.sub(r'\s+', ' ', para)
            # Normalize punctuation spacing
            para = re.sub(r'\s*([.!?,:;])\s*', r'\1 ', para)
            
            normalized_paragraphs.append(para.strip())
        
        # Rejoin paragraphs with double newlines
        text = '\n\n'.join(normalized_paragraphs)
        
        # Character encoding normalization (basic)
        text = text.encode('utf-8', errors='ignore').decode('utf-8')
        
        return text.strip()
    
    def _preserve_capitalization_and_spacing(self, text: str) -> str:
        """
        Preserve original casing and normalize punctuation spacing to maintain fluency.
        """
        # Fix spacing around punctuation
        text = re.sub(r'\s+([.!?,:;])', r'\1', text)
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()
    
    def _detect_named_entities(self, text: str) -> Set[str]:
        """Detect named entities to add to protected words."""
        protected = set()
        
        try:
            tokens = word_tokenize(text)
            pos_tags = pos_tag(tokens)
            chunks = ne_chunk(pos_tags)
            
            for chunk in chunks:
                if hasattr(chunk, 'label'):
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
    
    def simplify_text(self, text: str, target_level: str = 'B1') -> Dict[str, any]:
        """
        Main simplification pipeline implementing the 5-stage process:
        1. Preprocessing
        2. Difficulty Analysis  
        3. Lexical Simplification
        4. Grammar Post-editing (handled separately)
        5. Text-to-Speech (handled separately)
        """
        if not text or not text.strip():
            return {
                'original_text': text,
                'simplified_text': text,
                'replacements_made': 0,
                'original_score': 0,
                'simplified_score': 0,
                'improvement': 0,
                'zipf_improvement': 0,
                'processing_time': 0
            }
        
        import time
        start_time = time.time()
        
        original_text = text
        
        # Stage 1: Preprocessing
        normalized_text = self._normalize_text(text)
        protected_text, phrase_mapping = self._protect_multiword_phrases(normalized_text)
        
        # Detect named entities for protection
        named_entities = self._detect_named_entities(text)
        
        # Preserve paragraph structure
        paragraphs = protected_text.split('\n\n')
        simplified_paragraphs = []
        
        total_replacements = 0
        all_replacements = []
        original_zipf_scores = []
        replacement_zipf_scores = []
        
        for paragraph in paragraphs:
            if not paragraph.strip():
                simplified_paragraphs.append('')  # Preserve empty paragraphs
                continue
            
            # Stage 2: Tokenization and POS tagging
            sentences = sent_tokenize(paragraph.strip())
            simplified_sentences = []
            
            for sentence in sentences:
                tokens = word_tokenize(sentence)
                pos_tags = pos_tag(tokens)
                
                simplified_tokens = []
                
                for token, pos in pos_tags:
                    # Skip placeholders and non-alphabetic tokens
                    if token.startswith('__PROTECTED_') or not token.isalpha():
                        simplified_tokens.append(token)
                        continue
                    
                    # Skip named entities
                    if token.lower() in named_entities:
                        simplified_tokens.append(token)
                        continue
                    
                    # Stage 3: Difficulty Analysis and Lexical Simplification
                    if self._is_candidate_for_simplification(token, pos, target_level):
                        # Check domain replacements first
                        if token.lower() in self.domain_replacements:
                            replacement = self.domain_replacements[token.lower()]
                            # Preserve capitalization
                            if token[0].isupper():
                                replacement = replacement.capitalize()
                            
                            simplified_tokens.append(replacement)
                            total_replacements += 1
                            
                            # Track zipf scores for analysis
                            try:
                                orig_zipf = zipf_frequency(token.lower(), 'en')
                                repl_zipf = zipf_frequency(replacement.lower(), 'en')
                                original_zipf_scores.append(orig_zipf)
                                replacement_zipf_scores.append(repl_zipf)
                            except:
                                pass
                            
                            all_replacements.append({
                                'original': token,
                                'replacement': replacement,
                                'pos': pos,
                                'method': 'domain_dictionary',
                                'zipf_gain': repl_zipf - orig_zipf if 'orig_zipf' in locals() and 'repl_zipf' in locals() else 0
                            })
                        else:
                            # Generate candidates using WordNet
                            candidates = self._generate_candidate_synonyms(token, pos)
                            best_candidate = self._select_best_candidate(candidates, token, target_level)
                            
                            if best_candidate and best_candidate != token.lower():
                                # Preserve capitalization
                                if token[0].isupper():
                                    best_candidate = best_candidate.capitalize()
                                
                                simplified_tokens.append(best_candidate)
                                total_replacements += 1
                                
                                # Track zipf scores
                                try:
                                    orig_zipf = zipf_frequency(token.lower(), 'en')
                                    repl_zipf = zipf_frequency(best_candidate.lower(), 'en')
                                    original_zipf_scores.append(orig_zipf)
                                    replacement_zipf_scores.append(repl_zipf)
                                except:
                                    pass
                                
                                all_replacements.append({
                                    'original': token,
                                    'replacement': best_candidate,
                                    'pos': pos,
                                    'method': 'wordnet_scoring',
                                    'zipf_gain': repl_zipf - orig_zipf if 'orig_zipf' in locals() and 'repl_zipf' in locals() else 0
                                })
                            else:
                                simplified_tokens.append(token)
                    else:
                        simplified_tokens.append(token)
                
                # Reconstruct sentence
                simplified_sentence = ' '.join(simplified_tokens)
                simplified_sentence = self._preserve_capitalization_and_spacing(simplified_sentence)
                simplified_sentences.append(simplified_sentence)
            
            # Join sentences in paragraph
            simplified_paragraph = ' '.join(simplified_sentences).strip()
            simplified_paragraphs.append(simplified_paragraph)
        
        # Reconstruct full text with original paragraph structure
        # Filter out empty paragraphs and clean up spacing
        clean_paragraphs = [p.strip() for p in simplified_paragraphs if p.strip()]
        simplified_text = '\n\n'.join(clean_paragraphs)
        simplified_text = self._restore_protected_phrases(simplified_text, phrase_mapping)
        
        # Final cleanup: ensure no trailing spaces and clean paragraph formatting
        # Split by paragraphs, clean each one, and rejoin
        final_paragraphs = simplified_text.split('\n\n')
        clean_final_paragraphs = [p.strip() for p in final_paragraphs if p.strip()]
        simplified_text = '\n\n'.join(clean_final_paragraphs)
        
        # Ultimate cleanup: remove any trailing spaces from each line
        lines = simplified_text.split('\n')
        clean_lines = [line.rstrip() for line in lines]
        simplified_text = '\n'.join(clean_lines)
        
        # Calculate metrics
        processing_time = time.time() - start_time
        
        try:
            original_score = textstat.flesch_reading_ease(original_text)
            simplified_score = textstat.flesch_reading_ease(simplified_text)
            improvement = simplified_score - original_score
        except Exception:
            original_score = simplified_score = improvement = 0
        
        # Calculate mean zipf frequency improvement
        zipf_improvement = 0
        if original_zipf_scores and replacement_zipf_scores:
            mean_original_zipf = sum(original_zipf_scores) / len(original_zipf_scores)
            mean_replacement_zipf = sum(replacement_zipf_scores) / len(replacement_zipf_scores)
            zipf_improvement = mean_replacement_zipf - mean_original_zipf
        
        return {
            'original_text': original_text,
            'simplified_text': simplified_text,
            'replacements_made': total_replacements,
            'replacement_log': all_replacements,
            'original_score': round(original_score, 1),
            'simplified_score': round(simplified_score, 1),
            'improvement': round(improvement, 1),
            'zipf_improvement': round(zipf_improvement, 2),
            'target_level': target_level,
            'word_count_original': len(original_text.split()),
            'word_count_simplified': len(simplified_text.split()),
            'named_entities_protected': len(named_entities),
            'processing_time': round(processing_time, 3),
            'methodology': 'research_grade_cefr_pipeline'
        }

# Global instance
research_simplifier = ResearchGradeSimplifier()

def simplify_text(text: str, target_level: str = 'B1') -> str:
    """Research-grade simplification API function."""
    result = research_simplifier.simplify_text(text, target_level)
    
    simplified = result['simplified_text']
    score = result['simplified_score']
    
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
    
    return f"{simplified}\n\n(Research-grade CEFR simplification for {target_level} level. Readability Score: {score} — {label})"
# Context-Aware CEFR Text Simplification with Semantic Validation
# Fixes: incorrect word substitutions, grammar preservation, meaning/style preservation

import re
import nltk
import textstat
from functools import lru_cache
from nltk.corpus import wordnet, stopwords, words as nltk_words
from nltk import pos_tag, word_tokenize, sent_tokenize
from wordfreq import zipf_frequency
from typing import Dict, List, Tuple, Optional, Set
import time

# Download required NLTK data
nltk.download('punkt', quiet=True)
nltk.download('averaged_perceptron_tagger', quiet=True)
nltk.download('wordnet', quiet=True)
nltk.download('omw-1.4', quiet=True)
nltk.download('stopwords', quiet=True)
nltk.download('words', quiet=True)

class ContextAwareSimplifier:
    """
    Context-aware text simplification that:
    1. Validates semantic correctness before replacement
    2. Preserves meaning and poetic/literary style
    3. Checks grammar compatibility
    4. Only replaces when truly beneficial
    """
    
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
        self.nltk_vocab = set(w.lower() for w in nltk_words.words())
        
        # More conservative thresholds - only replace truly difficult words
        self.cefr_thresholds = {
            'A1': {'zipf_min': 5.5, 'max_syllables': 2, 'freq_gain_min': 1.0},
            'A2': {'zipf_min': 5.0, 'max_syllables': 2, 'freq_gain_min': 0.8},
            'B1': {'zipf_min': 4.5, 'max_syllables': 3, 'freq_gain_min': 0.7},
            'B2': {'zipf_min': 4.0, 'max_syllables': 3, 'freq_gain_min': 0.6},
            'C1': {'zipf_min': 3.5, 'max_syllables': 4, 'freq_gain_min': 0.5},
            'C2': {'zipf_min': 3.0, 'max_syllables': 4, 'freq_gain_min': 0.4}
        }
        
        # Scoring weights
        self.alpha = 3.0  # freq_gain weight
        self.beta = 0.1   # length penalty
        self.gamma = 0.5  # syllable penalty
        
        # Protected phrases
        self.protected_phrases = [
            "United Nations", "artificial intelligence", "machine learning",
            "natural language processing", "European Union", "World Health Organization",
            "climate change", "renewable energy", "sustainable development"
        ]
        
        # SAFE, VERIFIED replacements only - no ambiguous words
        self.safe_replacements = {
            # Academic/formal terms
            'utilize': 'use', 'utilization': 'use', 'utilizes': 'uses',
            'demonstrate': 'show', 'demonstrates': 'shows',
            'facilitate': 'help', 'facilitates': 'helps',
            'implement': 'do', 'implements': 'does',
            'methodology': 'method', 'methodologies': 'methods',
            'subsequently': 'then', 'consequently': 'so', 'therefore': 'so',
            'furthermore': 'also', 'moreover': 'also',
            'nevertheless': 'but', 'however': 'but',
            'approximately': 'about', 'essentially': 'basically',
            'specifically': 'exactly', 'particularly': 'especially',
            'immediately': 'right away', 'instantly': 'right away',
            'comprehensive': 'complete', 'extensive': 'wide',
            'sophisticated': 'advanced', 'intricate': 'detailed',
            'optimization': 'improvement', 'enhancement': 'improvement',
            'requirement': 'need', 'necessity': 'need',
            'characteristic': 'feature', 'attribute': 'quality',
            'phenomenon': 'event', 'occurrence': 'event',
            'configuration': 'setup', 'arrangement': 'layout',
            'recommendation': 'advice', 'suggestion': 'idea',
            'consideration': 'thought', 'determination': 'decision',
            # Only replace literary words if they're truly obscure
            'illuminate': 'light', 'illuminates': 'lights',
            'commence': 'start', 'commences': 'starts',
            'terminate': 'end', 'terminates': 'ends',
            'acquire': 'get', 'acquires': 'gets',
            'possess': 'have', 'possesses': 'has',
            'comprehend': 'understand', 'comprehends': 'understands',
            'perceive': 'see', 'perceives': 'sees',
            'ascertain': 'find out', 'ascertains': 'finds out'
        }
        
        # Words that should NEVER be replaced (preserve poetic/literary style)
        self.never_replace = {
            'gears', 'years', 'tears', 'fears', 'dreams', 'whispers',
            'shadows', 'light', 'dark', 'soul', 'heart', 'mind',
            'paradox', 'mystery', 'wonder', 'beauty', 'grace',
            'rhythm', 'melody', 'harmony', 'symphony',
            'journey', 'path', 'way', 'road',
            'time', 'space', 'world', 'life', 'death',
            'love', 'hope', 'faith', 'truth', 'peace'
        }
        
        # POS tags that indicate poetic/literary usage
        self.poetic_pos_tags = {'NN', 'NNS', 'VB', 'VBG', 'VBN', 'JJ', 'RB'}
    
    @lru_cache(maxsize=1000)
    def _get_word_difficulty(self, word: str) -> Dict[str, float]:
        """Analyze word difficulty using Zipf frequency and syllable count."""
        word_lower = word.lower()
        
        try:
            zipf_score = zipf_frequency(word_lower, 'en')
        except Exception:
            zipf_score = 0.0
        
        try:
            syllable_count = textstat.syllable_count(word)
        except Exception:
            syllable_count = max(1, len(re.findall(r'[aeiouAEIOU]', word)))
        
        return {
            'zipf_score': zipf_score,
            'syllable_count': syllable_count,
            'length': len(word)
        }
    
    def _is_poetic_context(self, sentence: str, word: str) -> bool:
        """
        Detect if text has poetic/literary style that should be preserved.
        """
        # Check for poetic indicators
        poetic_indicators = [
            r'\b(whisper|shadow|dream|soul|heart|grace|beauty)\w*\b',
            r'\b(eternal|infinite|endless|profound|radiant)\w*\b',
            r'\b(symphony|melody|rhythm|harmony)\w*\b',
            r'\b(journey|path|voyage)\w*\b'
        ]
        
        for pattern in poetic_indicators:
            if re.search(pattern, sentence, re.IGNORECASE):
                return True
        
        # Check if word itself is in never_replace list
        if word.lower() in self.never_replace:
            return True
        
        return False
    
    def _validate_semantic_correctness(self, original: str, candidate: str, 
                                      sentence: str, pos: str) -> bool:
        """
        Validate that replacement makes semantic sense in context.
        This prevents nonsense replacements like "years" for "gears".
        """
        # 1. Check if candidate is a real English word
        if candidate.lower() not in self.nltk_vocab:
            return False
        
        # 2. Check if words share the same synset (true synonyms)
        try:
            orig_synsets = set(wordnet.synsets(original.lower()))
            cand_synsets = set(wordnet.synsets(candidate.lower()))
            
            # Must share at least one synset to be true synonyms
            if not orig_synsets.intersection(cand_synsets):
                # Check if they're in related synsets
                shared_lemmas = False
                for orig_syn in orig_synsets:
                    for cand_syn in cand_synsets:
                        # Check if they share lemmas (indicating semantic relation)
                        orig_lemmas = set(l.name() for l in orig_syn.lemmas())
                        cand_lemmas = set(l.name() for l in cand_syn.lemmas())
                        if orig_lemmas.intersection(cand_lemmas):
                            shared_lemmas = True
                            break
                    if shared_lemmas:
                        break
                
                if not shared_lemmas:
                    return False
        except Exception:
            return False
        
        # 3. Check POS compatibility
        try:
            orig_pos = self._get_wordnet_pos(pos)
            cand_synsets_filtered = wordnet.synsets(candidate.lower(), pos=orig_pos)
            if not cand_synsets_filtered:
                return False
        except Exception:
            return False
        
        # 4. Check that replacement doesn't create obvious grammar errors
        # Test by replacing in sentence and checking basic patterns
        test_sentence = sentence.replace(original, candidate)
        
        # Check for obvious errors
        error_patterns = [
            r'\ba\s+[aeiou]',  # "a apple" (should be "an")
            r'\ban\s+[bcdfghjklmnpqrstvwxyz]',  # "an car" (should be "a")
            r'\b(is|was)\s+(are|were)\b',  # verb agreement errors
            r'\b(are|were)\s+(is|was)\b'
        ]
        
        for pattern in error_patterns:
            if re.search(pattern, test_sentence, re.IGNORECASE):
                return False
        
        return True
    
    def _is_candidate_for_simplification(self, word: str, pos_tag: str, 
                                        target_level: str, sentence: str) -> bool:
        """
        Determine if word should be simplified with strict criteria.
        """
        # Basic filters
        if len(word) <= 3:
            return False
        
        if word.lower() in self.stop_words:
            return False
        
        if not word.isalpha():
            return False
        
        # Never replace poetic/literary words
        if word.lower() in self.never_replace:
            return False
        
        # Check for poetic context
        if self._is_poetic_context(sentence, word):
            return False
        
        # Check difficulty
        signals = self._get_word_difficulty(word)
        thresholds = self.cefr_thresholds.get(target_level, self.cefr_thresholds['B1'])
        
        # Word must be both rare AND complex
        is_rare = signals['zipf_score'] < thresholds['zipf_min']
        is_complex = signals['syllable_count'] >= thresholds['max_syllables']
        
        return is_rare and is_complex
    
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
    
    def _generate_validated_candidates(self, word: str, pos_tag: str, 
                                       sentence: str) -> List[str]:
        """
        Generate candidate synonyms with semantic validation.
        """
        wn_pos = self._get_wordnet_pos(pos_tag)
        if not wn_pos:
            return []
        
        candidates = []
        
        try:
            synsets = wordnet.synsets(word.lower(), pos=wn_pos)
            
            for synset in synsets:
                for lemma in synset.lemmas():
                    candidate = lemma.name().replace('_', ' ').lower()
                    
                    # Must be single word, alphabetic, different from original
                    if (' ' in candidate or 
                        not candidate.isalpha() or 
                        candidate == word.lower()):
                        continue
                    
                    # Validate semantic correctness
                    if self._validate_semantic_correctness(word, candidate, sentence, pos_tag):
                        candidates.append(candidate)
        
        except Exception:
            pass
        
        return candidates
    
    def _compute_candidate_score(self, candidate: str, original: str, 
                                target_level: str) -> float:
        """Compositional scoring with emphasis on frequency gain."""
        try:
            cand_zipf = zipf_frequency(candidate, 'en')
            orig_zipf = zipf_frequency(original.lower(), 'en')
            
            freq_gain = cand_zipf - orig_zipf
            length_penalty = len(candidate)
            
            try:
                syll_penalty = textstat.syllable_count(candidate)
            except Exception:
                syll_penalty = max(1, len(re.findall(r'[aeiouAEIOU]', candidate)))
            
            score = (self.alpha * freq_gain - 
                    self.beta * length_penalty - 
                    self.gamma * syll_penalty)
            
            return score
            
        except Exception:
            return -999.0
    
    def _select_best_candidate(self, candidates: List[str], original: str, 
                             target_level: str) -> Optional[str]:
        """Select best candidate with strict quality checks."""
        if not candidates:
            return None
        
        scored_candidates = []
        thresholds = self.cefr_thresholds.get(target_level, self.cefr_thresholds['B1'])
        
        for candidate in candidates:
            # Candidate must be reasonably common
            try:
                cand_zipf = zipf_frequency(candidate, 'en')
                if cand_zipf < 3.5:  # Stricter threshold
                    continue
            except Exception:
                continue
            
            # Must have meaningful frequency gain
            try:
                orig_zipf = zipf_frequency(original.lower(), 'en')
                freq_gain = cand_zipf - orig_zipf
                
                if freq_gain < thresholds['freq_gain_min']:
                    continue
            except Exception:
                continue
            
            score = self._compute_candidate_score(candidate, original, target_level)
            scored_candidates.append((score, candidate, cand_zipf))
        
        if not scored_candidates:
            return None
        
        scored_candidates.sort(reverse=True, key=lambda x: x[0])
        return scored_candidates[0][1]
    
    def _normalize_text(self, text: str) -> str:
        """Normalize text while preserving paragraph structure."""
        paragraphs = text.split('\n\n')
        normalized_paragraphs = []
        
        for paragraph in paragraphs:
            if not paragraph.strip():
                continue
            
            para = re.sub(r'[ \t]+', ' ', paragraph)
            para = re.sub(r'\n', ' ', para)
            para = re.sub(r'\s+', ' ', para)
            para = re.sub(r'\s*([.!?,:;])\s*', r'\1 ', para)
            
            normalized_paragraphs.append(para.strip())
        
        return '\n\n'.join(normalized_paragraphs).strip()
    
    def simplify_text(self, text: str, target_level: str = 'B1') -> Dict[str, any]:
        """
        Context-aware simplification with semantic validation.
        """
        if not text or not text.strip():
            return {
                'original_text': text,
                'simplified_text': text,
                'replacements_made': 0,
                'original_score': 0,
                'simplified_score': 0,
                'improvement': 0,
                'processing_time': 0
            }
        
        start_time = time.time()
        original_text = text
        
        # Normalize
        normalized_text = self._normalize_text(text)
        
        # Process paragraphs
        paragraphs = normalized_text.split('\n\n')
        simplified_paragraphs = []
        
        total_replacements = 0
        all_replacements = []
        
        for paragraph in paragraphs:
            if not paragraph.strip():
                simplified_paragraphs.append('')
                continue
            
            sentences = sent_tokenize(paragraph.strip())
            simplified_sentences = []
            
            for sentence in sentences:
                tokens = word_tokenize(sentence)
                pos_tags = pos_tag(tokens)
                
                simplified_tokens = []
                
                for token, pos in pos_tags:
                    if not token.isalpha():
                        simplified_tokens.append(token)
                        continue
                    
                    # Check safe replacements first
                    if token.lower() in self.safe_replacements:
                        replacement = self.safe_replacements[token.lower()]
                        if token[0].isupper():
                            replacement = replacement.capitalize()
                        
                        simplified_tokens.append(replacement)
                        total_replacements += 1
                        all_replacements.append({
                            'original': token,
                            'replacement': replacement,
                            'method': 'safe_dictionary'
                        })
                    elif self._is_candidate_for_simplification(token, pos, target_level, sentence):
                        # Generate validated candidates
                        candidates = self._generate_validated_candidates(token, pos, sentence)
                        best_candidate = self._select_best_candidate(candidates, token, target_level)
                        
                        if best_candidate and best_candidate != token.lower():
                            if token[0].isupper():
                                best_candidate = best_candidate.capitalize()
                            
                            simplified_tokens.append(best_candidate)
                            total_replacements += 1
                            all_replacements.append({
                                'original': token,
                                'replacement': best_candidate,
                                'method': 'validated_wordnet'
                            })
                        else:
                            simplified_tokens.append(token)
                    else:
                        simplified_tokens.append(token)
                
                simplified_sentence = ' '.join(simplified_tokens)
                simplified_sentence = re.sub(r'\s+([.!?,:;])', r'\1', simplified_sentence)
                simplified_sentences.append(simplified_sentence)
            
            simplified_paragraph = ' '.join(simplified_sentences).strip()
            simplified_paragraphs.append(simplified_paragraph)
        
        # Reconstruct text
        clean_paragraphs = [p.strip() for p in simplified_paragraphs if p.strip()]
        simplified_text = '\n\n'.join(clean_paragraphs)
        
        # Calculate metrics
        processing_time = time.time() - start_time
        
        try:
            original_score = textstat.flesch_reading_ease(original_text)
            simplified_score = textstat.flesch_reading_ease(simplified_text)
            improvement = simplified_score - original_score
        except Exception:
            original_score = simplified_score = improvement = 0
        
        return {
            'original_text': original_text,
            'simplified_text': simplified_text,
            'replacements_made': total_replacements,
            'replacement_log': all_replacements,
            'original_score': round(original_score, 1),
            'simplified_score': round(simplified_score, 1),
            'improvement': round(improvement, 1),
            'target_level': target_level,
            'processing_time': round(processing_time, 3),
            'methodology': 'context_aware_semantic_validation'
        }

# Global instance
context_aware_simplifier = ContextAwareSimplifier()

def simplify_text(text: str, target_level: str = 'B1') -> str:
    """Context-aware simplification API."""
    result = context_aware_simplifier.simplify_text(text, target_level)
    return result['simplified_text']

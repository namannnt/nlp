# Aggressive CEFR-based Text Simplification System
# Implementing the research paper methodology with more effective simplification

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

class AggressiveSimplifier:
    """
    Aggressive CEFR-based text simplification implementing the research paper
    with much more effective word replacement strategies.
    """
    
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
        self.nltk_vocab = set(w.lower() for w in nltk_words.words())
        
        # More aggressive CEFR thresholds for better results
        self.cefr_thresholds = {
            'A1': {'zipf_min': 6.0, 'max_syllables': 2, 'min_length': 4},
            'A2': {'zipf_min': 5.5, 'max_syllables': 2, 'min_length': 4},
            'B1': {'zipf_min': 5.0, 'max_syllables': 3, 'min_length': 5},
            'B2': {'zipf_min': 4.5, 'max_syllables': 3, 'min_length': 6},
            'C1': {'zipf_min': 4.0, 'max_syllables': 4, 'min_length': 7},
            'C2': {'zipf_min': 3.5, 'max_syllables': 5, 'min_length': 8}
        }
        
        # Comprehensive replacement dictionary based on research
        self.replacement_dict = {
            # Academic/Complex words → Simple alternatives
            'utilize': 'use', 'utilization': 'use', 'utilizes': 'uses',
            'demonstrate': 'show', 'demonstrates': 'shows', 'demonstrated': 'showed',
            'facilitate': 'help', 'facilitates': 'helps', 'facilitated': 'helped',
            'implement': 'do', 'implements': 'does', 'implemented': 'did',
            'subsequently': 'then', 'consequently': 'so', 'therefore': 'so',
            'furthermore': 'also', 'moreover': 'also', 'additionally': 'also',
            'nevertheless': 'but', 'however': 'but', 'nonetheless': 'but',
            'approximately': 'about', 'essentially': 'basically',
            'specifically': 'exactly', 'particularly': 'especially',
            'significantly': 'much', 'considerably': 'much',
            'immediately': 'right away', 'instantly': 'right away',
            'extremely': 'very', 'tremendously': 'very', 'enormously': 'very',
            'absolutely': 'completely', 'definitely': 'surely',
            'obviously': 'clearly', 'evidently': 'clearly',
            'sophisticated': 'advanced', 'complex': 'hard', 'intricate': 'detailed',
            'comprehensive': 'complete', 'extensive': 'large', 'substantial': 'big',
            'methodology': 'method', 'technique': 'way', 'procedure': 'steps',
            'analysis': 'study', 'evaluation': 'review', 'assessment': 'test',
            'investigation': 'study', 'examination': 'check', 'observation': 'look',
            'implementation': 'use', 'application': 'use', 'execution': 'doing',
            'optimization': 'improvement', 'enhancement': 'improvement',
            'modification': 'change', 'transformation': 'change',
            'establishment': 'setup', 'development': 'growth', 'advancement': 'progress',
            'requirement': 'need', 'necessity': 'need', 'prerequisite': 'need',
            'characteristic': 'feature', 'attribute': 'quality', 'property': 'quality',
            'phenomenon': 'event', 'occurrence': 'event', 'manifestation': 'sign',
            'indication': 'sign', 'representation': 'picture', 'illustration': 'example',
            'configuration': 'setup', 'arrangement': 'order', 'organization': 'order',
            'accumulation': 'buildup', 'aggregation': 'collection', 'compilation': 'collection',
            'documentation': 'records', 'specification': 'details', 'description': 'details',
            'interpretation': 'meaning', 'explanation': 'reason', 'clarification': 'explanation',
            'recommendation': 'advice', 'suggestion': 'idea', 'proposition': 'offer',
            'consideration': 'thought', 'deliberation': 'thinking', 'contemplation': 'thinking',
            'determination': 'decision', 'resolution': 'answer', 'conclusion': 'end',
            'participation': 'taking part', 'involvement': 'taking part', 'engagement': 'joining',
            'collaboration': 'working together', 'cooperation': 'working together',
            'communication': 'talking', 'interaction': 'contact', 'correspondence': 'letters',
            'transportation': 'transport', 'accommodation': 'housing', 'destination': 'place',
            'information': 'facts', 'knowledge': 'facts', 'intelligence': 'facts',
            'understanding': 'knowing', 'comprehension': 'understanding', 'awareness': 'knowing',
            'recognition': 'knowing', 'identification': 'finding', 'discovery': 'finding',
            'achievement': 'success', 'accomplishment': 'success', 'attainment': 'reaching',
            'performance': 'doing', 'execution': 'doing', 'operation': 'working',
            'functionality': 'working', 'capability': 'ability', 'capacity': 'ability',
            'efficiency': 'speed', 'effectiveness': 'success', 'productivity': 'output',
            'reliability': 'trust', 'stability': 'steadiness', 'consistency': 'sameness',
            'flexibility': 'bendability', 'adaptability': 'changing', 'versatility': 'usefulness',
            'sustainability': 'lasting', 'durability': 'lasting', 'longevity': 'long life',
            'availability': 'being there', 'accessibility': 'easy to reach', 'convenience': 'ease',
            'compatibility': 'working together', 'integration': 'joining', 'synchronization': 'timing',
            'optimization': 'making better', 'maximization': 'making biggest', 'minimization': 'making smallest'
        }
        
        # Protected phrases (technical terms that shouldn't be changed)
        self.protected_phrases = [
            "artificial intelligence", "machine learning", "deep learning",
            "natural language processing", "neural network", "United Nations",
            "European Union", "World Health Organization", "climate change"
        ]
        
        # Common simple words that should be preferred
        self.simple_words = {
            'use', 'make', 'do', 'go', 'get', 'see', 'know', 'think', 'say', 'tell',
            'give', 'take', 'come', 'want', 'look', 'work', 'try', 'ask', 'need',
            'feel', 'become', 'leave', 'put', 'mean', 'keep', 'let', 'begin',
            'seem', 'help', 'talk', 'turn', 'start', 'show', 'hear', 'play',
            'run', 'move', 'live', 'believe', 'bring', 'happen', 'write',
            'sit', 'stand', 'lose', 'pay', 'meet', 'include', 'continue',
            'set', 'learn', 'change', 'lead', 'understand', 'watch', 'follow',
            'stop', 'create', 'speak', 'read', 'spend', 'grow', 'open', 'walk',
            'win', 'teach', 'offer', 'remember', 'love', 'consider', 'appear',
            'buy', 'serve', 'die', 'send', 'build', 'stay', 'fall', 'cut', 'reach'
        }
    
    def _get_simple_replacement(self, word: str, pos_tag: str, target_level: str) -> Optional[str]:
        """
        Get a simple replacement for a complex word using multiple strategies.
        """
        word_lower = word.lower()
        
        # Strategy 1: Direct dictionary lookup
        if word_lower in self.replacement_dict:
            return self.replacement_dict[word_lower]
        
        # Strategy 2: WordNet synonyms with aggressive filtering
        return self._get_wordnet_simple_synonym(word, pos_tag, target_level)
    
    def _get_wordnet_simple_synonym(self, word: str, pos_tag: str, target_level: str) -> Optional[str]:
        """
        Get simple synonyms from WordNet with aggressive filtering for simplicity.
        """
        wn_pos = self._get_wordnet_pos(pos_tag)
        if not wn_pos:
            return None
        
        try:
            synsets = wordnet.synsets(word.lower(), pos=wn_pos)
            candidates = []
            
            for synset in synsets:
                for lemma in synset.lemmas():
                    candidate = lemma.name().replace('_', ' ').lower()
                    
                    # Filter criteria
                    if (candidate != word.lower() and 
                        candidate.isalpha() and 
                        ' ' not in candidate and
                        len(candidate) >= 2 and
                        candidate in self.nltk_vocab):
                        
                        # Prefer words in our simple words list
                        if candidate in self.simple_words:
                            candidates.insert(0, candidate)  # Priority
                        else:
                            candidates.append(candidate)
            
            # Score and select best candidate
            if candidates:
                best_candidate = None
                best_score = -999
                
                for candidate in candidates[:10]:  # Limit to top 10
                    score = self._score_simplicity(candidate, word, target_level)
                    if score > best_score:
                        best_score = score
                        best_candidate = candidate
                
                return best_candidate
                
        except Exception:
            pass
        
        return None
    
    def _score_simplicity(self, candidate: str, original: str, target_level: str) -> float:
        """
        Score how simple a candidate word is compared to the original.
        Higher score = simpler word.
        """
        try:
            # Get frequency scores
            cand_zipf = zipf_frequency(candidate, 'en')
            orig_zipf = zipf_frequency(original.lower(), 'en')
            
            # Frequency gain (higher = better)
            freq_gain = cand_zipf - orig_zipf
            
            # Length preference (shorter = better)
            length_gain = len(original) - len(candidate)
            
            # Syllable preference (fewer = better)
            try:
                orig_syllables = textstat.syllable_count(original)
                cand_syllables = textstat.syllable_count(candidate)
                syllable_gain = orig_syllables - cand_syllables
            except:
                syllable_gain = 0
            
            # Simple word bonus
            simple_bonus = 2.0 if candidate in self.simple_words else 0.0
            
            # Composite score
            score = (freq_gain * 3.0 +      # Frequency is most important
                    length_gain * 0.5 +     # Length matters less
                    syllable_gain * 1.0 +   # Syllables matter
                    simple_bonus)           # Bonus for known simple words
            
            return score
            
        except Exception:
            return -999.0
    
    def _is_complex_word(self, word: str, pos_tag: str, target_level: str) -> bool:
        """
        Determine if a word is complex and should be simplified.
        Much more aggressive than the original implementation.
        """
        if len(word) <= 3:
            return False
        
        if word.lower() in self.stop_words:
            return False
        
        if not word.isalpha():
            return False
        
        # Check protected phrases
        word_lower = word.lower()
        for phrase in self.protected_phrases:
            if word_lower in phrase.lower().split():
                return False
        
        # Get thresholds for target level
        thresholds = self.cefr_thresholds.get(target_level, self.cefr_thresholds['B1'])
        
        # Check if word is in our simple words list
        if word_lower in self.simple_words:
            return False
        
        # Check frequency (lower zipf = rarer = more complex)
        try:
            zipf_score = zipf_frequency(word_lower, 'en')
            if zipf_score < thresholds['zipf_min']:
                return True
        except:
            return True  # If we can't get frequency, assume it's complex
        
        # Check syllables
        try:
            syllables = textstat.syllable_count(word)
            if syllables > thresholds['max_syllables']:
                return True
        except:
            pass
        
        # Check length
        if len(word) >= thresholds['min_length']:
            return True
        
        # Check if it's in our replacement dictionary
        if word_lower in self.replacement_dict:
            return True
        
        return False
    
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
    
    def _protect_phrases(self, text: str) -> Tuple[str, Dict[str, str]]:
        """Replace protected phrases with placeholders."""
        mapping = {}
        protected_text = text
        
        for i, phrase in enumerate(self.protected_phrases):
            pattern = re.compile(re.escape(phrase), flags=re.IGNORECASE)
            placeholder = f"__PROTECTED_{i}__"
            mapping[placeholder] = phrase
            protected_text = pattern.sub(placeholder, protected_text)
        
        return protected_text, mapping
    
    def _restore_placeholders(self, text: str, mapping: Dict[str, str]) -> str:
        """Restore protected phrases."""
        for placeholder, phrase in mapping.items():
            text = text.replace(placeholder, phrase)
        return text
    
    def _post_process_text(self, text: str, original_text: str) -> str:
        """Clean up text after processing while preserving original formatting."""
        # Fix basic spacing issues
        text = re.sub(r'\s+([.!?,:;])', r'\1', text)
        
        # Preserve original paragraph structure
        original_paragraphs = original_text.split('\n\n')
        if len(original_paragraphs) > 1:
            # Try to maintain paragraph breaks
            # This is a simple approach - split simplified text proportionally
            words_per_paragraph = [len(p.split()) for p in original_paragraphs]
            total_words = sum(words_per_paragraph)
            
            if total_words > 0:
                simplified_words = text.split()
                paragraphs = []
                word_index = 0
                
                for word_count in words_per_paragraph:
                    if word_count == 0:
                        paragraphs.append('')
                        continue
                    
                    # Calculate proportional word count for this paragraph
                    proportion = word_count / total_words
                    target_words = max(1, int(len(simplified_words) * proportion))
                    
                    # Extract words for this paragraph
                    paragraph_words = simplified_words[word_index:word_index + target_words]
                    word_index += target_words
                    
                    if paragraph_words:
                        paragraph_text = ' '.join(paragraph_words)
                        # Ensure proper sentence capitalization within paragraph
                        sentences = sent_tokenize(paragraph_text)
                        sentences = [s.strip().capitalize() for s in sentences if s.strip()]
                        paragraphs.append(' '.join(sentences))
                    else:
                        paragraphs.append('')
                
                # Add any remaining words to the last paragraph
                if word_index < len(simplified_words):
                    remaining_words = simplified_words[word_index:]
                    if paragraphs and remaining_words:
                        paragraphs[-1] += ' ' + ' '.join(remaining_words)
                
                return '\n\n'.join(paragraphs)
        
        # Single paragraph - just fix capitalization
        sentences = sent_tokenize(text)
        sentences = [s.strip().capitalize() for s in sentences if s.strip()]
        
        return ' '.join(sentences)
    
    def simplify_text(self, text: str, target_level: str = 'B1') -> Dict[str, any]:
        """
        Main aggressive simplification function.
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
        
        original_text = text
        
        # Protect phrases
        protected_text, phrase_mapping = self._protect_phrases(text)
        
        # Preserve original spacing and formatting
        # Split into sentences first to maintain structure
        sentences = sent_tokenize(protected_text)
        all_tokens = []
        all_pos_tags = []
        sentence_boundaries = []
        
        for sentence in sentences:
            tokens = word_tokenize(sentence)
            pos_tags = pos_tag(tokens)
            
            all_tokens.extend(tokens)
            all_pos_tags.extend(pos_tags)
            sentence_boundaries.append(len(all_tokens))  # Mark sentence end
        
        # Process each token
        simplified_tokens = []
        replacements_made = 0
        replacement_log = []
        
        for i, (token, pos) in enumerate(all_pos_tags):
            # Skip placeholders and non-alphabetic
            if token.startswith('__PROTECTED_') or not token.isalpha():
                simplified_tokens.append(token)
                continue
            
            # Check if word should be simplified
            if self._is_complex_word(token, pos, target_level):
                replacement = self._get_simple_replacement(token, pos, target_level)
                
                if replacement and replacement != token.lower():
                    # Preserve capitalization
                    if token[0].isupper():
                        replacement = replacement.capitalize()
                    
                    simplified_tokens.append(replacement)
                    replacements_made += 1
                    replacement_log.append({
                        'original': token,
                        'replacement': replacement,
                        'pos': pos,
                        'reason': 'complexity'
                    })
                else:
                    simplified_tokens.append(token)
            else:
                simplified_tokens.append(token)
        
        # Reconstruct text with sentence boundaries
        reconstructed_sentences = []
        current_sentence = []
        sentence_idx = 0
        
        for i, token in enumerate(simplified_tokens):
            current_sentence.append(token)
            
            # Check if we've reached a sentence boundary
            if sentence_idx < len(sentence_boundaries) and i + 1 == sentence_boundaries[sentence_idx]:
                sentence_text = ' '.join(current_sentence)
                # Fix spacing around punctuation
                sentence_text = re.sub(r'\s+([.!?,:;])', r'\1', sentence_text)
                reconstructed_sentences.append(sentence_text)
                current_sentence = []
                sentence_idx += 1
        
        # Add any remaining tokens
        if current_sentence:
            sentence_text = ' '.join(current_sentence)
            sentence_text = re.sub(r'\s+([.!?,:;])', r'\1', sentence_text)
            reconstructed_sentences.append(sentence_text)
        
        # Join sentences and restore placeholders
        simplified_text = ' '.join(reconstructed_sentences)
        simplified_text = self._restore_placeholders(simplified_text, phrase_mapping)
        simplified_text = self._post_process_text(simplified_text, original_text)
        
        # Calculate scores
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

# Global instance
aggressive_simplifier = AggressiveSimplifier()

def simplify_text(text: str, target_level: str = 'B1') -> str:
    """
    Simple API function for aggressive simplification.
    """
    result = aggressive_simplifier.simplify_text(text, target_level)
    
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
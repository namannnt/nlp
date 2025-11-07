# Balanced Intelligent Text Simplification System
# Provides meaningful improvements while preserving natural flow and meaning

import re
import nltk
import textstat
from functools import lru_cache
from nltk.corpus import wordnet, stopwords, words as nltk_words
from nltk import pos_tag, word_tokenize, sent_tokenize, ne_chunk
from wordfreq import zipf_frequency
from typing import Dict, List, Tuple, Optional, Set

# Download required NLTK data
nltk.download('punkt', quiet=True)
nltk.download('averaged_perceptron_tagger', quiet=True)
nltk.download('wordnet', quiet=True)
nltk.download('omw-1.4', quiet=True)
nltk.download('stopwords', quiet=True)
nltk.download('words', quiet=True)
nltk.download('maxent_ne_chunker', quiet=True)

class BalancedSimplifier:
    """
    Balanced text simplification that provides meaningful improvements
    while preserving names, places, natural flow, and meaning.
    """
    
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
        self.nltk_vocab = set(w.lower() for w in nltk_words.words())
        
        # Balanced CEFR thresholds for meaningful but safe simplification
        self.cefr_thresholds = {
            'A1': {'zipf_min': 5.0, 'max_syllables': 2, 'min_length': 5},
            'A2': {'zipf_min': 4.5, 'max_syllables': 3, 'min_length': 5},
            'B1': {'zipf_min': 4.0, 'max_syllables': 3, 'min_length': 6},
            'B2': {'zipf_min': 3.5, 'max_syllables': 4, 'min_length': 7},
            'C1': {'zipf_min': 3.0, 'max_syllables': 4, 'min_length': 8},
            'C2': {'zipf_min': 2.5, 'max_syllables': 5, 'min_length': 9}
        }
        
        # High-quality, natural replacements that provide clear improvements
        self.safe_replacements = {
            # Academic and formal words - clear improvements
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
            
            # Complex descriptive words - safe improvements
            'sophisticated': 'advanced', 'complex': 'complicated', 'intricate': 'detailed',
            'comprehensive': 'complete', 'extensive': 'wide', 'substantial': 'large',
            'magnificent': 'great', 'extraordinary': 'amazing', 'remarkable': 'notable',
            'tremendous': 'huge', 'enormous': 'very large', 'immense': 'huge',
            
            # Academic and technical terms
            'methodology': 'method', 'technique': 'way', 'procedure': 'process',
            'analysis': 'study', 'evaluation': 'review', 'assessment': 'test',
            'investigation': 'study', 'examination': 'check', 'observation': 'watching',
            'implementation': 'use', 'application': 'use', 'execution': 'carrying out',
            'optimization': 'improvement', 'enhancement': 'improvement',
            'modification': 'change', 'transformation': 'change',
            'establishment': 'setting up', 'development': 'growth',
            
            # Abstract concepts - natural replacements
            'requirement': 'need', 'necessity': 'need', 'prerequisite': 'requirement',
            'characteristic': 'feature', 'attribute': 'quality', 'property': 'feature',
            'phenomenon': 'event', 'occurrence': 'event', 'manifestation': 'sign',
            'indication': 'sign', 'representation': 'picture', 'illustration': 'example',
            'configuration': 'setup', 'arrangement': 'layout', 'organization': 'setup',
            'documentation': 'records', 'specification': 'details',
            'interpretation': 'meaning', 'explanation': 'reason',
            'recommendation': 'advice', 'suggestion': 'idea',
            'consideration': 'thought', 'determination': 'decision',
            
            # Social and interaction terms
            'collaboration': 'working together', 'cooperation': 'working together',
            'communication': 'talking', 'interaction': 'contact',
            'transportation': 'transport', 'accommodation': 'housing',
            'information': 'facts', 'knowledge': 'facts',
            'understanding': 'knowing', 'comprehension': 'understanding',
            'recognition': 'knowing', 'identification': 'finding',
            
            # Performance and achievement
            'achievement': 'success', 'accomplishment': 'success',
            'performance': 'doing', 'execution': 'carrying out',
            'capability': 'ability', 'capacity': 'ability',
            'efficiency': 'speed', 'effectiveness': 'success',
            'reliability': 'dependability', 'availability': 'being available',
            'accessibility': 'easy access', 'compatibility': 'working together',
            
            # Story and narrative words - careful improvements
            'renowned': 'famous', 'celebrated': 'famous', 'distinguished': 'notable',
            'eccentric': 'unusual', 'peculiar': 'strange', 'bizarre': 'strange',
            'intricate': 'detailed', 'elaborate': 'detailed',
            'reluctant': 'unwilling', 'hesitant': 'unsure', 'cautious': 'careful',
            'sanctuary': 'safe place', 'refuge': 'shelter', 'haven': 'safe place',
            'symphony': 'harmony', 'melody': 'tune', 'rhythm': 'beat',
            'mechanical': 'machine-like', 'automated': 'automatic',
            'precision': 'exactness', 'accuracy': 'correctness',
            'contemplation': 'thinking', 'reflection': 'thinking',
            'manifestation': 'sign', 'revelation': 'discovery',
            'paradox': 'puzzle', 'mystery': 'puzzle', 'enigma': 'puzzle'
        }
        
        # Words that should NEVER be replaced
        self.protected_words = {
            'algorithm', 'algorithms', 'data', 'system', 'systems', 'model', 'models',
            'network', 'networks', 'database', 'software', 'hardware', 'computer',
            'technology', 'internet', 'website', 'application', 'program', 'code',
            'research', 'study', 'analysis', 'theory', 'science', 'scientific',
            'academic', 'university', 'institute', 'college', 'school',
            'government', 'organization', 'company', 'business', 'industry'
        }
        
        # Common simple words that are always good
        self.simple_words = {
            'use', 'make', 'do', 'go', 'get', 'see', 'know', 'think', 'say', 'tell',
            'give', 'take', 'come', 'want', 'look', 'work', 'try', 'ask', 'need',
            'feel', 'become', 'leave', 'put', 'mean', 'keep', 'let', 'begin',
            'seem', 'help', 'talk', 'turn', 'start', 'show', 'hear', 'play',
            'run', 'move', 'live', 'believe', 'bring', 'happen', 'write'
        }
    
    def _detect_named_entities(self, text: str) -> Set[str]:
        """Detect named entities (people, places, organizations) to protect them."""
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
    
    def _preserve_text_structure(self, text: str) -> Dict[str, any]:
        """Analyze and preserve the original text structure with exact paragraph alignment."""
        paragraphs = text.split('\n\n')
        
        structure = {
            'paragraphs': [],
            'named_entities': self._detect_named_entities(text),
            'original_text': text,
            'paragraph_count': len(paragraphs)
        }
        
        for i, paragraph in enumerate(paragraphs):
            if not paragraph.strip():
                structure['paragraphs'].append({
                    'text': '',
                    'sentences': [],
                    'is_empty': True,
                    'original_text': paragraph
                })
                continue
            
            original_para_text = paragraph
            sentences = sent_tokenize(paragraph.strip())
            
            para_info = {
                'text': paragraph.strip(),
                'original_text': original_para_text,
                'sentences': [],
                'is_empty': False,
                'paragraph_index': i
            }
            
            for sentence in sentences:
                tokens = word_tokenize(sentence)
                pos_tags = pos_tag(tokens)
                
                sent_info = {
                    'text': sentence,
                    'tokens': tokens,
                    'pos_tags': pos_tags
                }
                
                para_info['sentences'].append(sent_info)
            
            structure['paragraphs'].append(para_info)
        
        return structure
    
    def _is_safe_to_simplify(self, word: str, pos_tag: str, target_level: str, 
                           named_entities: Set[str]) -> bool:
        """
        Balanced check: simplify if it provides meaningful improvement while staying safe.
        """
        word_lower = word.lower()
        
        # Never simplify short words
        if len(word) <= 4:
            return False
        
        # Never simplify stop words
        if word_lower in self.stop_words:
            return False
        
        # Never simplify non-alphabetic
        if not word.isalpha():
            return False
        
        # Never simplify named entities
        if word_lower in named_entities:
            return False
        
        # Never simplify protected words
        if word_lower in self.protected_words:
            return False
        
        # Never simplify already simple words
        if word_lower in self.simple_words:
            return False
        
        # Simplify if we have a safe replacement
        if word_lower in self.safe_replacements:
            return True
            
        # For other words, check complexity criteria
        thresholds = self.cefr_thresholds.get(target_level, self.cefr_thresholds['B1'])
        
        try:
            zipf_score = zipf_frequency(word_lower, 'en')
            syllables = textstat.syllable_count(word)
            
            # Check multiple complexity signals
            is_rare = zipf_score < thresholds['zipf_min']
            is_long = len(word) >= thresholds['min_length']
            is_multisyllabic = syllables > thresholds['max_syllables']
            
            # Simplify if it meets at least two complexity criteria
            complexity_count = sum([is_rare, is_long, is_multisyllabic])
            return complexity_count >= 2
            
        except:
            # If we can't get frequency data, check length and syllables
            try:
                syllables = textstat.syllable_count(word)
                return len(word) >= thresholds['min_length'] and syllables > thresholds['max_syllables']
            except:
                return len(word) >= thresholds['min_length']
    
    def _get_safe_replacement(self, word: str, pos_tag: str, target_level: str) -> Optional[str]:
        """Get a safe replacement that preserves meaning and sounds natural."""
        word_lower = word.lower()
        
        # First check our safe replacements dictionary
        if word_lower in self.safe_replacements:
            return self.safe_replacements[word_lower]
        
        # For other words, be conservative with WordNet
        return self._get_conservative_synonym(word, pos_tag, target_level)
    
    def _get_conservative_synonym(self, word: str, pos_tag: str, target_level: str) -> Optional[str]:
        """Get a conservative synonym that's clearly simpler and preserves meaning."""
        wn_pos = self._get_wordnet_pos(pos_tag)
        if not wn_pos:
            return None
        
        try:
            synsets = wordnet.synsets(word.lower(), pos=wn_pos)
            
            if not synsets:
                return None
            
            main_synset = synsets[0]
            candidates = []
            
            for lemma in main_synset.lemmas():
                candidate = lemma.name().replace('_', ' ').lower()
                
                if (candidate != word.lower() and 
                    candidate.isalpha() and 
                    ' ' not in candidate and
                    len(candidate) >= 3 and
                    candidate in self.nltk_vocab):
                    
                    if candidate in self.simple_words:
                        candidates.insert(0, candidate)
                    else:
                        candidates.append(candidate)
            
            if candidates:
                best_candidate = candidates[0]
                
                # Verify it's actually simpler
                try:
                    orig_zipf = zipf_frequency(word.lower(), 'en')
                    cand_zipf = zipf_frequency(best_candidate, 'en')
                    
                    # Must be more common
                    if cand_zipf > orig_zipf + 0.3:
                        return best_candidate
                except:
                    if best_candidate in self.simple_words:
                        return best_candidate
                
        except Exception:
            pass
        
        return None
    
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
    
    def _simplify_sentence(self, sentence_info: Dict, target_level: str, 
                         named_entities: Set[str]) -> Dict[str, any]:
        """Simplify a sentence while preserving meaning and flow."""
        tokens = sentence_info['tokens']
        pos_tags = sentence_info['pos_tags']
        
        simplified_tokens = []
        replacements = []
        
        for token, pos in pos_tags:
            if not token.isalpha():
                simplified_tokens.append(token)
                continue
            
            if self._is_safe_to_simplify(token, pos, target_level, named_entities):
                replacement = self._get_safe_replacement(token, pos, target_level)
                
                if replacement and replacement != token.lower():
                    # Preserve original capitalization
                    if token[0].isupper():
                        replacement = replacement.capitalize()
                    
                    simplified_tokens.append(replacement)
                    replacements.append({
                        'original': token,
                        'replacement': replacement,
                        'pos': pos,
                        'reason': 'vocabulary_simplification'
                    })
                else:
                    simplified_tokens.append(token)
            else:
                simplified_tokens.append(token)
        
        # Reconstruct sentence with proper spacing
        simplified_text = ' '.join(simplified_tokens)
        simplified_text = re.sub(r'\s+([.!?,:;])', r'\1', simplified_text)
        
        return {
            'original': sentence_info['text'],
            'simplified': simplified_text,
            'replacements': replacements
        }
    
    def simplify_text(self, text: str, target_level: str = 'B1') -> Dict[str, any]:
        """Main balanced simplification function."""
        if not text or not text.strip():
            return {
                'original_text': text,
                'simplified_text': text,
                'replacements_made': 0,
                'original_score': 0,
                'simplified_score': 0,
                'improvement': 0
            }
        
        # Preserve structure and detect entities
        structure = self._preserve_text_structure(text)
        named_entities = structure['named_entities']
        
        # Simplify each paragraph while preserving exact structure
        simplified_paragraphs = []
        total_replacements = 0
        all_replacements = []
        
        for para_info in structure['paragraphs']:
            if para_info['is_empty']:
                simplified_paragraphs.append(para_info['original_text'])
                continue
            
            simplified_sentences = []
            
            for sentence_info in para_info['sentences']:
                result = self._simplify_sentence(sentence_info, target_level, named_entities)
                simplified_sentences.append(result['simplified'])
                all_replacements.extend(result['replacements'])
                total_replacements += len(result['replacements'])
            
            simplified_paragraph = ' '.join(simplified_sentences)
            
            # Preserve any internal paragraph structure
            original_para = para_info['original_text']
            if '\n' in original_para and '\n\n' not in original_para:
                original_lines = original_para.split('\n')
                if len(original_lines) > 1:
                    words = simplified_paragraph.split()
                    words_per_line = len(words) // len(original_lines)
                    
                    if words_per_line > 0:
                        simplified_lines = []
                        word_index = 0
                        
                        for line_idx, original_line in enumerate(original_lines):
                            if line_idx == len(original_lines) - 1:
                                line_words = words[word_index:]
                            else:
                                original_word_count = len(original_line.split())
                                total_original_words = sum(len(line.split()) for line in original_lines)
                                if total_original_words > 0:
                                    proportion = original_word_count / total_original_words
                                    line_word_count = max(1, int(len(words) * proportion))
                                else:
                                    line_word_count = words_per_line
                                
                                line_words = words[word_index:word_index + line_word_count]
                                word_index += line_word_count
                            
                            if line_words:
                                simplified_lines.append(' '.join(line_words))
                            else:
                                simplified_lines.append('')
                        
                        simplified_paragraph = '\n'.join(simplified_lines)
            
            simplified_paragraphs.append(simplified_paragraph)
        
        # Reconstruct full text with exact original paragraph structure
        simplified_text = '\n\n'.join(simplified_paragraphs)
        
        # Calculate readability scores
        try:
            original_score = textstat.flesch_reading_ease(text)
            simplified_score = textstat.flesch_reading_ease(simplified_text)
            improvement = simplified_score - original_score
        except Exception:
            original_score = simplified_score = improvement = 0
        
        return {
            'original_text': text,
            'simplified_text': simplified_text,
            'replacements_made': total_replacements,
            'replacement_log': all_replacements,
            'original_score': round(original_score, 1),
            'simplified_score': round(simplified_score, 1),
            'improvement': round(improvement, 1),
            'target_level': target_level,
            'word_count_original': len(text.split()),
            'word_count_simplified': len(simplified_text.split()),
            'named_entities_protected': len(named_entities)
        }

# Global instance
balanced_simplifier = BalancedSimplifier()

def simplify_text(text: str, target_level: str = 'B1') -> str:
    """Simple API function for balanced simplification."""
    result = balanced_simplifier.simplify_text(text, target_level)
    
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
    
    return f"{simplified}\n\n(Simplified for {target_level} level. Readability Score: {score} — {label})"
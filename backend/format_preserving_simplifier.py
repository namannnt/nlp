# Format-Preserving Aggressive Text Simplification System
# Maintains original formatting, paragraphs, and structure

import re
import nltk
import textstat
from functools import lru_cache
from nltk.corpus import wordnet, stopwords, words as nltk_words
from nltk import pos_tag, word_tokenize, sent_tokenize
from wordfreq import zipf_frequency
from typing import Dict, List, Tuple, Optional

# Download required NLTK data
nltk.download('punkt', quiet=True)
nltk.download('averaged_perceptron_tagger', quiet=True)
nltk.download('wordnet', quiet=True)
nltk.download('omw-1.4', quiet=True)
nltk.download('stopwords', quiet=True)
nltk.download('words', quiet=True)

class FormatPreservingSimplifier:
    """
    Aggressive text simplification that preserves original formatting,
    paragraph structure, and text layout.
    """
    
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
        self.nltk_vocab = set(w.lower() for w in nltk_words.words())
        
        # Aggressive CEFR thresholds
        self.cefr_thresholds = {
            'A1': {'zipf_min': 6.0, 'max_syllables': 2, 'min_length': 4},
            'A2': {'zipf_min': 5.5, 'max_syllables': 2, 'min_length': 4},
            'B1': {'zipf_min': 5.0, 'max_syllables': 3, 'min_length': 5},
            'B2': {'zipf_min': 4.5, 'max_syllables': 3, 'min_length': 6},
            'C1': {'zipf_min': 4.0, 'max_syllables': 4, 'min_length': 7},
            'C2': {'zipf_min': 3.5, 'max_syllables': 5, 'min_length': 8}
        }
        
        # Comprehensive replacement dictionary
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
            'optimization': 'making better', 'maximization': 'making biggest', 'minimization': 'making smallest',
            
            # Story/narrative words
            'nestled': 'placed', 'renowned': 'famous', 'eccentric': 'strange', 
            'intricate': 'detailed', 'reluctant': 'unwilling', 'quaint': 'charming',
            'crafting': 'making', 'masterpiece': 'great work', 'artisan': 'craftsman',
            'meticulous': 'careful', 'precision': 'exactness', 'fragment': 'piece',
            'eternity': 'forever', 'sanctuary': 'safe place', 'symphony': 'music',
            'philosophical': 'thoughtful', 'reflection': 'thinking', 'mortality': 'death',
            'existence': 'being', 'ventured': 'went', 'columns': 'pillars',
            'paradox': 'puzzle', 'timepiece': 'clock', 'mechanical': 'machine-like'
        }
        
        # Simple words that should be preferred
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
    
    def _preserve_text_structure(self, text: str) -> Dict[str, any]:
        """
        Analyze and preserve the original text structure including
        paragraphs, sentences, and formatting.
        """
        # Split into paragraphs
        paragraphs = text.split('\n\n')
        
        structure = {
            'paragraphs': [],
            'total_sentences': 0,
            'original_text': text
        }
        
        for para_idx, paragraph in enumerate(paragraphs):
            if not paragraph.strip():
                structure['paragraphs'].append({
                    'text': '',
                    'sentences': [],
                    'is_empty': True
                })
                continue
            
            # Split paragraph into sentences
            sentences = sent_tokenize(paragraph.strip())
            
            para_info = {
                'text': paragraph.strip(),
                'sentences': [],
                'is_empty': False,
                'sentence_count': len(sentences)
            }
            
            for sent_idx, sentence in enumerate(sentences):
                # Tokenize sentence
                tokens = word_tokenize(sentence)
                pos_tags = pos_tag(tokens)
                
                sent_info = {
                    'text': sentence,
                    'tokens': tokens,
                    'pos_tags': pos_tags,
                    'word_count': len([t for t in tokens if t.isalpha()])
                }
                
                para_info['sentences'].append(sent_info)
                structure['total_sentences'] += 1
            
            structure['paragraphs'].append(para_info)
        
        return structure
    
    def _get_simple_replacement(self, word: str, pos_tag: str, target_level: str) -> Optional[str]:
        """Get a simple replacement for a complex word."""
        word_lower = word.lower()
        
        # Direct dictionary lookup first
        if word_lower in self.replacement_dict:
            return self.replacement_dict[word_lower]
        
        # WordNet synonyms with aggressive filtering
        return self._get_wordnet_simple_synonym(word, pos_tag, target_level)
    
    def _get_wordnet_simple_synonym(self, word: str, pos_tag: str, target_level: str) -> Optional[str]:
        """Get simple synonyms from WordNet."""
        wn_pos = self._get_wordnet_pos(pos_tag)
        if not wn_pos:
            return None
        
        try:
            synsets = wordnet.synsets(word.lower(), pos=wn_pos)
            candidates = []
            
            for synset in synsets:
                for lemma in synset.lemmas():
                    candidate = lemma.name().replace('_', ' ').lower()
                    
                    if (candidate != word.lower() and 
                        candidate.isalpha() and 
                        ' ' not in candidate and
                        len(candidate) >= 2 and
                        candidate in self.nltk_vocab):
                        
                        if candidate in self.simple_words:
                            candidates.insert(0, candidate)
                        else:
                            candidates.append(candidate)
            
            if candidates:
                best_candidate = None
                best_score = -999
                
                for candidate in candidates[:10]:
                    score = self._score_simplicity(candidate, word, target_level)
                    if score > best_score:
                        best_score = score
                        best_candidate = candidate
                
                return best_candidate
                
        except Exception:
            pass
        
        return None
    
    def _score_simplicity(self, candidate: str, original: str, target_level: str) -> float:
        """Score how simple a candidate word is."""
        try:
            cand_zipf = zipf_frequency(candidate, 'en')
            orig_zipf = zipf_frequency(original.lower(), 'en')
            
            freq_gain = cand_zipf - orig_zipf
            length_gain = len(original) - len(candidate)
            
            try:
                orig_syllables = textstat.syllable_count(original)
                cand_syllables = textstat.syllable_count(candidate)
                syllable_gain = orig_syllables - cand_syllables
            except:
                syllable_gain = 0
            
            simple_bonus = 2.0 if candidate in self.simple_words else 0.0
            
            score = (freq_gain * 3.0 + length_gain * 0.5 + 
                    syllable_gain * 1.0 + simple_bonus)
            
            return score
            
        except Exception:
            return -999.0
    
    def _is_complex_word(self, word: str, pos_tag: str, target_level: str) -> bool:
        """Determine if a word should be simplified."""
        if len(word) <= 3:
            return False
        
        if word.lower() in self.stop_words:
            return False
        
        if not word.isalpha():
            return False
        
        word_lower = word.lower()
        
        if word_lower in self.simple_words:
            return False
        
        thresholds = self.cefr_thresholds.get(target_level, self.cefr_thresholds['B1'])
        
        # Check frequency
        try:
            zipf_score = zipf_frequency(word_lower, 'en')
            if zipf_score < thresholds['zipf_min']:
                return True
        except:
            return True
        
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
        
        # Check replacement dictionary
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
    
    def _simplify_sentence(self, sentence_info: Dict, target_level: str) -> Dict[str, any]:
        """Simplify a single sentence while preserving its structure."""
        tokens = sentence_info['tokens']
        pos_tags = sentence_info['pos_tags']
        
        simplified_tokens = []
        replacements = []
        
        for token, pos in pos_tags:
            if not token.isalpha():
                simplified_tokens.append(token)
                continue
            
            if self._is_complex_word(token, pos, target_level):
                replacement = self._get_simple_replacement(token, pos, target_level)
                
                if replacement and replacement != token.lower():
                    # Preserve capitalization
                    if token[0].isupper():
                        replacement = replacement.capitalize()
                    
                    simplified_tokens.append(replacement)
                    replacements.append({
                        'original': token,
                        'replacement': replacement,
                        'pos': pos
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
        """
        Main simplification function that preserves original formatting.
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
        
        # Preserve structure
        structure = self._preserve_text_structure(text)
        
        # Simplify each paragraph
        simplified_paragraphs = []
        total_replacements = 0
        all_replacements = []
        
        for para_info in structure['paragraphs']:
            if para_info['is_empty']:
                simplified_paragraphs.append('')
                continue
            
            simplified_sentences = []
            
            for sentence_info in para_info['sentences']:
                result = self._simplify_sentence(sentence_info, target_level)
                simplified_sentences.append(result['simplified'])
                all_replacements.extend(result['replacements'])
                total_replacements += len(result['replacements'])
            
            # Join sentences in paragraph
            simplified_paragraph = ' '.join(simplified_sentences)
            simplified_paragraphs.append(simplified_paragraph)
        
        # Reconstruct full text with original paragraph structure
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
            'word_count_simplified': len(simplified_text.split())
        }

# Global instance
format_preserving_simplifier = FormatPreservingSimplifier()

def simplify_text(text: str, target_level: str = 'B1') -> str:
    """Simple API function for format-preserving simplification."""
    result = format_preserving_simplifier.simplify_text(text, target_level)
    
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
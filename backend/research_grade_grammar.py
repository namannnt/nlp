# Research-Grade Grammar Post-Editing Module
# Implementing LanguageTool/TextBlob fallback as described in the research paper

import os
import re
from typing import Optional, List, Dict, Tuple
from functools import lru_cache
import nltk
from nltk import word_tokenize, pos_tag

# Global tool instances
_LANGUAGE_TOOL = None
_TEXTBLOB_AVAILABLE = False

# Initialize LanguageTool
try:
    import language_tool_python
    _LANGUAGE_TOOL_AVAILABLE = True
except ImportError:
    _LANGUAGE_TOOL_AVAILABLE = False

# Initialize TextBlob availability
try:
    from textblob import TextBlob
    _TEXTBLOB_AVAILABLE = True
except ImportError:
    _TEXTBLOB_AVAILABLE = False

# Download required NLTK data
nltk.download('punkt', quiet=True)
nltk.download('averaged_perceptron_tagger', quiet=True)

class ResearchGradeGrammarCorrector:
    """
    Research-grade grammar post-editing implementing the methodology from the paper:
    - LanguageTool (local jar when available) as main component
    - TextBlob fallback for lightweight configurations
    - Conservative approach focused on surface-level corrections
    - High-confidence matches only to preserve original meaning
    """
    
    def __init__(self):
        self.language_tool = self._initialize_language_tool()
        self.textblob_available = _TEXTBLOB_AVAILABLE
        
        # High-confidence grammar patterns for conservative correction
        self.high_confidence_patterns = [
            # Article corrections (a/an)
            (r'\ban\s+([bcdfghjklmnpqrstvwxyz])', r'a \1'),  # an + consonant → a
            (r'\ba\s+([aeiou])', r'an \1'),  # a + vowel → an
            
            # Subject-verb agreement (high confidence)
            (r'\b(I|you|we|they)\s+is\b', r'\1 are'),
            (r'\b(he|she|it)\s+are\b', r'\1 is'),
            (r'\b(he|she|it)\s+think\b', r'\1 thinks'),
            (r'\b(he|she|it)\s+have\b', r'\1 has'),
            
            # Article corrections (high confidence)
            (r'\ba\s+([aeiouAEIOU])', r'an \1'),
            (r'\ban\s+([bcdfghjklmnpqrstvwxyzBCDFGHJKLMNPQRSTVWXYZ])', r'a \1'),
            
            # Common spelling errors (high confidence)
            (r'\bteh\b', 'the'),
            (r'\badn\b', 'and'),
            (r'\brecieve\b', 'receive'),
            (r'\boccur\b', 'occur'),
            (r'\bthier\b', 'their'),
            (r'\byour\s+welcome\b', 'you\'re welcome'),
            (r'\bits\s+own\b', 'its own'),
            
            # Punctuation corrections (conservative)
            (r'\s+,', ','),
            (r'\s+\.', '.'),
            (r'\s+!', '!'),
            (r'\s+\?', '?'),
        ]
        
        # Protected elements that should not be corrected
        self.protected_elements = {
            'proper_nouns', 'technical_terms', 'domain_vocabulary',
            'names', 'places', 'organizations', 'brands'
        }
    
    def _initialize_language_tool(self) -> Optional[object]:
        """
        Initialize LanguageTool with local jar preference as described in paper.
        """
        if not _LANGUAGE_TOOL_AVAILABLE:
            return None
        
        try:
            import language_tool_python
            
            # Try local jar first (as mentioned in paper)
            local_paths = [
                r"C:/LanguageTool",
                r"./LanguageTool",
                os.path.expanduser("~/.cache/language_tool_python"),
                r"C:/Users/CL508_28/Downloads/LanguageTool-stable"
            ]
            
            for path in local_paths:
                if os.path.exists(path):
                    try:
                        tool = language_tool_python.LanguageTool('en-US', path=path)
                        print(f"✅ Using local LanguageTool from: {path}")
                        return tool
                    except Exception as e:
                        print(f"⚠️ Failed to load local LanguageTool from {path}: {e}")
                        continue
            
            # Fallback to online mode
            print("📡 Using LanguageTool online mode...")
            tool = language_tool_python.LanguageTool('en-US')
            return tool
            
        except Exception as e:
            print(f"❌ Failed to initialize LanguageTool: {e}")
            return None
    
    def _apply_high_confidence_patterns(self, text: str) -> Tuple[str, List[Dict]]:
        """
        Apply high-confidence grammar patterns for surface-level corrections.
        """
        corrected_text = text
        corrections = []
        
        for pattern, replacement in self.high_confidence_patterns:
            matches = list(re.finditer(pattern, corrected_text, flags=re.IGNORECASE))
            for match in matches:
                original = match.group()
                if isinstance(replacement, str):
                    new_text = replacement
                else:
                    new_text = re.sub(pattern, replacement, original, flags=re.IGNORECASE)
                
                corrected_text = corrected_text.replace(original, new_text, 1)
                corrections.append({
                    'original': original,
                    'correction': new_text,
                    'rule': 'high_confidence_pattern',
                    'position': match.start()
                })
        
        return corrected_text, corrections
    
    def _correct_with_languagetool(self, text: str, conservative: bool = True) -> Dict[str, any]:
        """
        Grammar correction using LanguageTool with conservative approach.
        """
        if not self.language_tool:
            return {'corrected_text': text, 'corrections': [], 'method': 'unavailable'}
        
        try:
            matches = self.language_tool.check(text)
            
            if conservative:
                # Filter to high-confidence corrections only
                filtered_matches = []
                for match in matches:
                    # Apply only surface-level corrections
                    if any(category in match.category.lower() for category in 
                          ['grammar', 'agreement', 'spelling', 'punctuation']):
                        # Avoid significant rewording
                        if (len(match.replacements) > 0 and 
                            len(match.replacements[0]) <= len(match.context) * 1.5):
                            filtered_matches.append(match)
                
                matches = filtered_matches
            
            # Apply corrections iteratively
            import language_tool_python.utils
            corrected_text = language_tool_python.utils.correct(text, matches)
            
            corrections = [
                {
                    'original': match.context[match.offset:match.offset + match.errorLength],
                    'correction': match.replacements[0] if match.replacements else '',
                    'rule': match.ruleId,
                    'message': match.message,
                    'category': match.category
                }
                for match in matches if match.replacements
            ]
            
            return {
                'corrected_text': corrected_text,
                'corrections': corrections,
                'method': 'languagetool',
                'matches_found': len(matches)
            }
            
        except Exception as e:
            print(f"⚠️ LanguageTool correction failed: {e}")
            return {'corrected_text': text, 'corrections': [], 'method': 'failed'}
    
    def _correct_with_textblob(self, text: str) -> Dict[str, any]:
        """
        TextBlob fallback for basic spelling and grammar correction.
        """
        if not self.textblob_available:
            return {'corrected_text': text, 'corrections': [], 'method': 'unavailable'}
        
        try:
            from textblob import TextBlob
            
            blob = TextBlob(text)
            corrected_text = str(blob.correct())
            
            corrections = []
            if corrected_text != text:
                corrections.append({
                    'original': text,
                    'correction': corrected_text,
                    'rule': 'textblob_correction',
                    'message': 'TextBlob spelling and basic grammar correction'
                })
            
            return {
                'corrected_text': corrected_text,
                'corrections': corrections,
                'method': 'textblob'
            }
            
        except Exception as e:
            print(f"⚠️ TextBlob correction failed: {e}")
            return {'corrected_text': text, 'corrections': [], 'method': 'failed'}
    
    def correct_grammar(self, text: str, conservative: bool = True) -> str:
        """
        Main grammar post-editing function implementing the research methodology:
        1. LanguageTool (local jar when available) - main component
        2. TextBlob fallback for lightweight configurations
        3. Conservative approach with high-confidence matches only
        """
        if not text or not text.strip():
            return text
        
        original_text = text
        
        # Preserve paragraph structure
        paragraphs = text.split('\n\n')
        corrected_paragraphs = []
        
        for paragraph in paragraphs:
            if not paragraph.strip():
                corrected_paragraphs.append(paragraph)
                continue
            
            # Step 1: Apply high-confidence patterns first
            corrected_para, pattern_corrections = self._apply_high_confidence_patterns(paragraph)
            
            # Step 2: Try LanguageTool (main component)
            lt_result = self._correct_with_languagetool(corrected_para, conservative)
            
            if lt_result['method'] == 'languagetool':
                corrected_para = lt_result['corrected_text']
            elif lt_result['method'] in ['failed', 'unavailable']:
                # Step 3: TextBlob fallback
                tb_result = self._correct_with_textblob(corrected_para)
                if tb_result['method'] == 'textblob':
                    corrected_para = tb_result['corrected_text']
            
            corrected_paragraphs.append(corrected_para)
        
        # Reconstruct with original paragraph structure
        final_text = '\n\n'.join(corrected_paragraphs)
        
        return final_text
    
    def get_correction_details(self, text: str, conservative: bool = True) -> Dict[str, any]:
        """
        Get detailed correction information for analysis and transparency.
        """
        if not text or not text.strip():
            return {
                'original_text': text,
                'corrected_text': text,
                'corrections': [],
                'method': 'none',
                'grammar_errors_found': 0,
                'grammar_errors_fixed': 0
            }
        
        # Apply corrections and track details
        pattern_corrections = []
        corrected_text = text
        
        # High-confidence patterns
        corrected_text, pattern_corrections = self._apply_high_confidence_patterns(corrected_text)
        
        # LanguageTool analysis
        lt_result = self._correct_with_languagetool(corrected_text, conservative)
        
        if lt_result['method'] == 'languagetool':
            corrected_text = lt_result['corrected_text']
            all_corrections = pattern_corrections + lt_result['corrections']
            method = 'languagetool'
        elif lt_result['method'] in ['failed', 'unavailable']:
            # TextBlob fallback
            tb_result = self._correct_with_textblob(corrected_text)
            if tb_result['method'] == 'textblob':
                corrected_text = tb_result['corrected_text']
                all_corrections = pattern_corrections + tb_result['corrections']
                method = 'textblob_fallback'
            else:
                all_corrections = pattern_corrections
                method = 'patterns_only'
        else:
            all_corrections = pattern_corrections
            method = 'patterns_only'
        
        return {
            'original_text': text,
            'corrected_text': corrected_text,
            'corrections': all_corrections,
            'method': method,
            'grammar_errors_found': len(all_corrections),
            'grammar_errors_fixed': len([c for c in all_corrections if c.get('correction')]),
            'conservative_mode': conservative
        }

# Global instance
research_grammar_corrector = ResearchGradeGrammarCorrector()

def correct_grammar(text: str) -> str:
    """Research-grade grammar correction API function."""
    return research_grammar_corrector.correct_grammar(text, conservative=True)

def correct_grammar_detailed(text: str) -> Dict[str, any]:
    """Detailed grammar correction with analysis."""
    return research_grammar_corrector.get_correction_details(text, conservative=True)
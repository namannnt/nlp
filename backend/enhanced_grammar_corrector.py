# Enhanced Grammar Correction Module
# Implements robust grammar correction with LanguageTool and TextBlob fallback

import os
import re
from typing import Optional, List, Dict
from functools import lru_cache

# Global tool instances
_LANGUAGE_TOOL = None
_TEXTBLOB_AVAILABLE = False

# Initialize TextBlob availability
try:
    from textblob import TextBlob
    _TEXTBLOB_AVAILABLE = True
except ImportError:
    _TEXTBLOB_AVAILABLE = False

def _initialize_language_tool() -> Optional[object]:
    """
    Initialize LanguageTool with proper error handling and fallback logic.
    Tries local installation first, then online mode.
    """
    global _LANGUAGE_TOOL
    
    if _LANGUAGE_TOOL is not None:
        return _LANGUAGE_TOOL
    
    try:
        import language_tool_python
        
        # Try local installation paths
        local_paths = [
            r"C:/Users/CL508_28/Downloads/LanguageTool-stable",
            r"C:/LanguageTool",
            r"./LanguageTool",
            os.path.expanduser("~/.cache/language_tool_python")
        ]
        
        # Try local installations first
        for path in local_paths:
            if os.path.exists(path):
                try:
                    _LANGUAGE_TOOL = language_tool_python.LanguageTool('en-US', path=path)
                    print(f"✅ Using local LanguageTool from: {path}")
                    return _LANGUAGE_TOOL
                except Exception as e:
                    print(f"⚠️ Failed to load LanguageTool from {path}: {e}")
                    continue
        
        # Fallback to online mode with timeout
        print("📡 Attempting to use LanguageTool online mode...")
        _LANGUAGE_TOOL = language_tool_python.LanguageTool('en-US')
        print("✅ Using LanguageTool online mode")
        return _LANGUAGE_TOOL
        
    except Exception as e:
        print(f"❌ Failed to initialize LanguageTool: {e}")
        _LANGUAGE_TOOL = None
        return None

class EnhancedGrammarCorrector:
    """
    Enhanced grammar correction system with multiple fallback strategies
    and configurable correction levels.
    """
    
    def __init__(self):
        self.language_tool = _initialize_language_tool()
        self.textblob_available = _TEXTBLOB_AVAILABLE
        
        # Common grammar patterns for rule-based fallback
        self.basic_patterns = [
            # Subject-verb agreement patterns
            (r'\b(I|you|we|they)\s+is\b', r'\1 are'),
            (r'\b(he|she|it)\s+are\b', r'\1 is'),
            
            # Article corrections
            (r'\ba\s+([aeiouAEIOU])', r'an \1'),
            (r'\ban\s+([bcdfghjklmnpqrstvwxyzBCDFGHJKLMNPQRSTVWXYZ])', r'a \1'),
            
            # Common spelling corrections
            (r'\bteh\b', 'the'),
            (r'\badn\b', 'and'),
            (r'\brecieve\b', 'receive'),
            (r'\boccur\b', 'occur'),
        ]
    
    def _apply_basic_corrections(self, text: str) -> str:
        """Apply basic rule-based corrections as fallback."""
        corrected = text
        
        for pattern, replacement in self.basic_patterns:
            corrected = re.sub(pattern, replacement, corrected, flags=re.IGNORECASE)
        
        return corrected
    
    def _correct_with_languagetool(self, text: str, 
                                 conservative: bool = True) -> Dict[str, any]:
        """
        Correct text using LanguageTool with configurable conservativeness.
        
        Args:
            text: Input text to correct
            conservative: If True, only apply high-confidence corrections
        
        Returns:
            Dictionary with corrected text and correction details
        """
        if not self.language_tool:
            return {'corrected_text': text, 'corrections': [], 'method': 'none'}
        
        try:
            matches = self.language_tool.check(text)
            
            if conservative:
                # Filter to high-confidence corrections only
                filtered_matches = []
                for match in matches:
                    # Apply only specific types of corrections
                    if any(category in match.category.lower() for category in 
                          ['grammar', 'agreement', 'spelling', 'article']):
                        # Skip suggestions that significantly change meaning
                        if (len(match.replacements) > 0 and 
                            len(match.replacements[0]) < len(match.context) * 2):
                            filtered_matches.append(match)
                
                matches = filtered_matches
            
            # Apply corrections
            import language_tool_python.utils
            corrected_text = language_tool_python.utils.correct(text, matches)
            
            corrections = [
                {
                    'original': match.context[match.offset:match.offset + match.errorLength],
                    'suggestion': match.replacements[0] if match.replacements else '',
                    'rule': match.ruleId,
                    'message': match.message
                }
                for match in matches if match.replacements
            ]
            
            return {
                'corrected_text': corrected_text,
                'corrections': corrections,
                'method': 'languagetool'
            }
            
        except Exception as e:
            print(f"⚠️ LanguageTool correction failed: {e}")
            return {'corrected_text': text, 'corrections': [], 'method': 'failed'}
    
    def _correct_with_textblob(self, text: str) -> Dict[str, any]:
        """Correct text using TextBlob as fallback."""
        if not self.textblob_available:
            return {'corrected_text': text, 'corrections': [], 'method': 'none'}
        
        try:
            blob = TextBlob(text)
            corrected_text = str(blob.correct())
            
            # Simple correction tracking
            corrections = []
            if corrected_text != text:
                corrections.append({
                    'original': text,
                    'suggestion': corrected_text,
                    'rule': 'textblob_correction',
                    'message': 'TextBlob spelling/grammar correction'
                })
            
            return {
                'corrected_text': corrected_text,
                'corrections': corrections,
                'method': 'textblob'
            }
            
        except Exception as e:
            print(f"⚠️ TextBlob correction failed: {e}")
            return {'corrected_text': text, 'corrections': [], 'method': 'failed'}
    
    def correct_grammar(self, text: str, conservative: bool = True, 
                       method: str = 'auto') -> str:
        """
        Main grammar correction function with multiple fallback strategies.
        
        Args:
            text: Input text to correct
            conservative: Whether to apply only high-confidence corrections
            method: 'auto', 'languagetool', 'textblob', or 'basic'
        
        Returns:
            Corrected text
        """
        if not text or not text.strip():
            return text
        
        original_text = text
        
        # Choose correction method
        if method == 'auto':
            # Try LanguageTool first, then fallbacks
            result = self._correct_with_languagetool(text, conservative)
            
            if result['method'] == 'failed' or result['method'] == 'none':
                result = self._correct_with_textblob(text)
                
                if result['method'] == 'failed' or result['method'] == 'none':
                    # Final fallback to basic rule-based corrections
                    corrected_text = self._apply_basic_corrections(text)
                    result = {
                        'corrected_text': corrected_text,
                        'corrections': [],
                        'method': 'basic'
                    }
        
        elif method == 'languagetool':
            result = self._correct_with_languagetool(text, conservative)
        
        elif method == 'textblob':
            result = self._correct_with_textblob(text)
        
        elif method == 'basic':
            corrected_text = self._apply_basic_corrections(text)
            result = {'corrected_text': corrected_text, 'method': 'basic'}
        
        else:
            return text
        
        return result.get('corrected_text', original_text)
    
    def get_correction_details(self, text: str, conservative: bool = True) -> Dict[str, any]:
        """
        Get detailed correction information including what was changed and why.
        """
        if not text or not text.strip():
            return {
                'original_text': text,
                'corrected_text': text,
                'corrections': [],
                'method': 'none'
            }
        
        # Try LanguageTool for detailed analysis
        result = self._correct_with_languagetool(text, conservative)
        
        if result['method'] == 'failed' or result['method'] == 'none':
            result = self._correct_with_textblob(text)
        
        result['original_text'] = text
        return result

# Global instance for API use
enhanced_corrector = EnhancedGrammarCorrector()

def correct_grammar(text: str) -> str:
    """
    Simple API function for backward compatibility.
    Uses conservative correction settings by default.
    """
    return enhanced_corrector.correct_grammar(text, conservative=True)

def correct_grammar_detailed(text: str) -> Dict[str, any]:
    """
    API function that returns detailed correction information.
    """
    return enhanced_corrector.get_correction_details(text)
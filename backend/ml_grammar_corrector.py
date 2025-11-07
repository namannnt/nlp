# ML-Based Grammar Correction using Transformers
# High-quality grammar correction to fix articles, plurals, verb tenses, etc.

import re
from typing import Dict, List, Tuple
import nltk
from nltk import word_tokenize, pos_tag, sent_tokenize

# Download required NLTK data
nltk.download('punkt', quiet=True)
nltk.download('averaged_perceptron_tagger', quiet=True)

class MLGrammarCorrector:
    """
    ML-based grammar correction using transformer models.
    Fixes articles (a/an/the), plurals, verb tenses, and other grammatical errors.
    """
    
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.model_loaded = False
        self._initialize_model()
        
        # Fallback rule-based patterns for critical fixes
        self.critical_patterns = [
            # Article corrections (a/an)
            (r'\ba\s+([aeiouAEIOU])', r'an \1'),
            (r'\ban\s+([bcdfghjklmnpqrstvwxyzBCDFGHJKLMNPQRSTVWXYZ])', r'a \1'),
            
            # Common subject-verb agreement
            (r'\b(I|you|we|they)\s+is\b', r'\1 are'),
            (r'\b(he|she|it)\s+are\b', r'\1 is'),
            
            # Double spaces
            (r'\s{2,}', ' '),
            
            # Punctuation spacing
            (r'\s+([.,!?;:])', r'\1'),
            (r'([.,!?;:])\s*([a-zA-Z])', r'\1 \2'),
        ]
    
    def _initialize_model(self):
        """Initialize the grammar correction model."""
        try:
            from transformers import pipeline
            
            print("🔄 Loading grammar correction model...")
            
            # Try to load a grammar correction model
            # Using T5 fine-tuned for grammar correction
            try:
                self.corrector = pipeline(
                    "text2text-generation",
                    model="pszemraj/flan-t5-large-grammar-synthesis",
                    device=-1  # CPU
                )
                self.model_loaded = True
                print("✅ Grammar correction model loaded successfully!")
            except Exception as e:
                print(f"⚠️ Failed to load flan-t5 model: {e}")
                # Fallback to smaller model
                try:
                    self.corrector = pipeline(
                        "text2text-generation",
                        model="vennify/t5-base-grammar-correction",
                        device=-1
                    )
                    self.model_loaded = True
                    print("✅ Fallback grammar model loaded!")
                except Exception as e2:
                    print(f"⚠️ Failed to load fallback model: {e2}")
                    self.model_loaded = False
                    
        except ImportError:
            print("⚠️ transformers library not available. Install with: pip install transformers torch")
            self.model_loaded = False
        except Exception as e:
            print(f"❌ Failed to initialize grammar model: {e}")
            self.model_loaded = False
    
    def _apply_critical_patterns(self, text: str) -> str:
        """Apply critical rule-based fixes."""
        corrected = text
        for pattern, replacement in self.critical_patterns:
            corrected = re.sub(pattern, replacement, corrected)
        return corrected
    
    def _correct_with_model(self, text: str) -> str:
        """Correct grammar using the ML model."""
        if not self.model_loaded:
            return text
        
        try:
            # Process in sentences to maintain context
            sentences = sent_tokenize(text)
            corrected_sentences = []
            
            for sentence in sentences:
                if len(sentence.strip()) < 3:
                    corrected_sentences.append(sentence)
                    continue
                
                # Generate correction
                result = self.corrector(
                    sentence,
                    max_length=len(sentence.split()) + 20,
                    num_return_sequences=1,
                    temperature=0.3  # Low temperature for conservative corrections
                )
                
                corrected = result[0]['generated_text'].strip()
                corrected_sentences.append(corrected)
            
            return ' '.join(corrected_sentences)
            
        except Exception as e:
            print(f"⚠️ Model correction failed: {e}")
            return text
    
    def correct_grammar(self, text: str, use_model: bool = True) -> str:
        """
        Main grammar correction function.
        
        Args:
            text: Input text to correct
            use_model: Whether to use ML model (True) or just rule-based (False)
        
        Returns:
            Grammar-corrected text
        """
        if not text or not text.strip():
            return text
        
        # Preserve paragraph structure
        paragraphs = text.split('\n\n')
        corrected_paragraphs = []
        
        for paragraph in paragraphs:
            if not paragraph.strip():
                corrected_paragraphs.append(paragraph)
                continue
            
            corrected_para = paragraph
            
            # Step 1: Apply critical rule-based fixes first
            corrected_para = self._apply_critical_patterns(corrected_para)
            
            # Step 2: Apply ML model if available and requested
            if use_model and self.model_loaded:
                corrected_para = self._correct_with_model(corrected_para)
            
            # Step 3: Final cleanup
            corrected_para = self._apply_critical_patterns(corrected_para)
            
            corrected_paragraphs.append(corrected_para)
        
        # Reconstruct with paragraph structure
        final_text = '\n\n'.join(corrected_paragraphs)
        
        return final_text
    
    def get_correction_details(self, text: str) -> Dict[str, any]:
        """Get detailed correction information."""
        original = text
        corrected = self.correct_grammar(text)
        
        # Count differences
        orig_words = original.split()
        corr_words = corrected.split()
        
        changes = 0
        if len(orig_words) == len(corr_words):
            changes = sum(1 for o, c in zip(orig_words, corr_words) if o != c)
        else:
            changes = abs(len(orig_words) - len(corr_words))
        
        return {
            'original_text': original,
            'corrected_text': corrected,
            'changes_made': changes,
            'model_used': 'ml_transformer' if self.model_loaded else 'rule_based',
            'model_available': self.model_loaded
        }

# Global instance
ml_grammar_corrector = MLGrammarCorrector()

def correct_grammar(text: str) -> str:
    """Grammar correction API function."""
    return ml_grammar_corrector.correct_grammar(text, use_model=True)

def correct_grammar_detailed(text: str) -> Dict[str, any]:
    """Detailed grammar correction with analysis."""
    return ml_grammar_corrector.get_correction_details(text)

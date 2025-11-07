#!/usr/bin/env python3
"""
Debug sentence joining issues
"""

import importlib
import research_grade_simplifier
importlib.reload(research_grade_simplifier)

# Monkey patch to add debug output
original_simplify = research_grade_simplifier.research_simplifier.simplify_text

def debug_simplify_text(self, text, target_level='B1'):
    """Debug version with detailed logging."""
    
    print(f"=== DEBUGGING SIMPLIFY_TEXT ===")
    print(f"Input: {repr(text)}")
    
    # Call original normalization
    normalized_text = self._normalize_text(text)
    print(f"Normalized: {repr(normalized_text)}")
    
    # Split into paragraphs
    paragraphs = normalized_text.split('\n\n')
    print(f"Paragraphs: {len(paragraphs)}")
    
    for i, paragraph in enumerate(paragraphs):
        print(f"  Paragraph {i+1}: {repr(paragraph)}")
        
        # Tokenize sentences
        from nltk import sent_tokenize
        sentences = sent_tokenize(paragraph.strip())
        print(f"    Sentences: {len(sentences)}")
        
        for j, sentence in enumerate(sentences):
            print(f"      Sentence {j+1}: {repr(sentence)}")
        
        # Join sentences back
        joined = ' '.join(sentences)
        print(f"    Joined: {repr(joined)}")
        
        stripped = joined.strip()
        print(f"    Stripped: {repr(stripped)}")
    
    # Call original method for full result
    return original_simplify(text, target_level)

# Monkey patch the method
research_grade_simplifier.research_simplifier.simplify_text = debug_simplify_text.__get__(research_grade_simplifier.research_simplifier, research_grade_simplifier.ResearchGradeSimplifier)

# Test
test_text = "First paragraph.\n\nSecond paragraph."
result = research_grade_simplifier.research_simplifier.simplify_text(test_text, 'B1')
print(f"\nFinal result: {repr(result['simplified_text'])}")
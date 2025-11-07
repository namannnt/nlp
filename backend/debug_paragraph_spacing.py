#!/usr/bin/env python3
"""
Debug paragraph spacing issues
"""

import importlib
import research_grade_simplifier
importlib.reload(research_grade_simplifier)

def debug_paragraph_processing():
    """Debug each step of paragraph processing."""
    
    test_text = "First paragraph with utilization.\n\nSecond paragraph with methodology."
    
    print("=== DEBUGGING PARAGRAPH PROCESSING ===")
    print(f"Original text: {repr(test_text)}")
    print(f"Original paragraphs: {len(test_text.split(chr(10)+chr(10)))}")
    
    # Step 1: Normalization
    normalized = research_grade_simplifier.research_simplifier._normalize_text(test_text)
    print(f"\nAfter normalization: {repr(normalized)}")
    print(f"Normalized paragraphs: {len(normalized.split(chr(10)+chr(10)))}")
    
    # Step 2: Full simplification
    result = research_grade_simplifier.research_simplifier.simplify_text(test_text, 'B1')
    print(f"\nFinal result: {repr(result['simplified_text'])}")
    print(f"Final paragraphs: {len(result['simplified_text'].split(chr(10)+chr(10)))}")
    
    # Check for trailing spaces
    lines = result['simplified_text'].split('\n')
    for i, line in enumerate(lines):
        if line.endswith(' '):
            print(f"WARNING: Line {i+1} has trailing space: {repr(line)}")
    
    # Test manual cleanup
    cleaned = result['simplified_text']
    cleaned = cleaned.replace(' \n\n', '\n\n')
    cleaned = cleaned.replace('\n\n ', '\n\n')
    print(f"\nAfter manual cleanup: {repr(cleaned)}")
    
    print(f"\nFormatted output:")
    print(result['simplified_text'])
    print(f"\nFormatted cleaned:")
    print(cleaned)

if __name__ == "__main__":
    debug_paragraph_processing()
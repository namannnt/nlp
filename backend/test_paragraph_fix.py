#!/usr/bin/env python3
"""
Test paragraph preservation fix
"""

from research_grade_simplifier import research_simplifier

def test_paragraph_preservation():
    """Test that paragraph structure is preserved during simplification."""
    
    # Test 1: Simple multi-paragraph text
    test_text_1 = "First paragraph with utilization and methodology.\n\nSecond paragraph with sophisticated terminology.\n\nThird paragraph with implementation details."
    
    print("TEST 1: Simple multi-paragraph text")
    print("=" * 50)
    print(f"Input paragraphs: {len(test_text_1.split(chr(10) + chr(10)))}")
    print(f"Input text: {repr(test_text_1)}")
    
    result_1 = research_simplifier.simplify_text(test_text_1, 'B1')
    
    print(f"Output paragraphs: {len(result_1['simplified_text'].split(chr(10) + chr(10)))}")
    print(f"Output text: {repr(result_1['simplified_text'])}")
    print(f"Formatted output:\n{result_1['simplified_text']}")
    print(f"Replacements: {result_1['replacements_made']}")
    
    # Test 2: Research paper text (manually constructed)
    test_text_2 = ("CEFR-Based Text Simplification and Grammar Correction Web Application with Integrated Text-to Speech for Adaptive Language Learning Author: Naman Mittal (Symbiosis Institute of Technology, Pune) Abstract Simplification reduces linguistic complexity without changing the meaning. Therefore, it is a crucial tool for learners, low literacy readers, and accessibility contexts."
                   + "\n\n" + 
                   "This work proposes a reproducible and practical pipeline for frequency based lexical simplification, enhanced with grammar post editing and integrated text-to-speech. The system identifies candidate complex tokens by the combined use of frequency statistics, Wordfreq, syllable counts, textstat, and curated vocabulary lists instead of using either transformer models or expensive cloud APIs.")
    
    print("\n\nTEST 2: Research paper text")
    print("=" * 50)
    print(f"Input paragraphs: {len(test_text_2.split(chr(10) + chr(10)))}")
    
    result_2 = research_simplifier.simplify_text(test_text_2, 'B1')
    
    print(f"Output paragraphs: {len(result_2['simplified_text'].split(chr(10) + chr(10)))}")
    print(f"Formatted output:\n{result_2['simplified_text']}")
    print(f"Replacements: {result_2['replacements_made']}")
    
    # Test 3: Test the normalization function directly
    print("\n\nTEST 3: Normalization function")
    print("=" * 50)
    
    test_input = "Para 1 with   extra   spaces.\n\nPara 2 with\ttabs and\nnewlines."
    print(f"Before normalization: {repr(test_input)}")
    
    normalized = research_simplifier._normalize_text(test_input)
    print(f"After normalization: {repr(normalized)}")
    print(f"Paragraphs after normalization: {len(normalized.split(chr(10) + chr(10)))}")

if __name__ == "__main__":
    test_paragraph_preservation()
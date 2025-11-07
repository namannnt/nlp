#!/usr/bin/env python3
"""
Test the format-preserving simplification system
"""

from format_preserving_simplifier import format_preserving_simplifier

def test_format_preservation():
    """Test that formatting is preserved while simplifying."""
    
    # Test with multi-paragraph text (like your research paper)
    test_text = """CEFR-Based Text Simplification and Grammar Correction Web Application with Integrated Text-to Speech for Adaptive Language Learning Author: Naman Mittal (Symbiosis Institute of Technology, Pune) Abstract Simplification reduces linguistic complexity without changing the meaning. Therefore, it is a crucial tool for learners, low literacy readers, and accessibility contexts.

This work proposes a reproducible and practical pipeline for frequency based lexical simplification, enhanced with grammar post editing and integrated text-to-speech. The system identifies candidate complex tokens by the combined use of frequency statistics, Wordfreq, syllable counts, textstat, and curated vocabulary lists instead of using either transformer models or expensive cloud APIs.

The results of a test on news and academic tests show improvements in readability based on Flesch Reading Ease and other measures and the edited text also remains grammatically correct."""
    
    levels = ['A1', 'A2', 'B1']
    
    for level in levels:
        print(f"\n{'='*100}")
        print(f"TESTING CEFR LEVEL: {level}")
        print(f"{'='*100}")
        
        try:
            result = format_preserving_simplifier.simplify_text(test_text, level)
            
            print(f"Original Score: {result['original_score']}")
            print(f"Simplified Score: {result['simplified_score']}")
            print(f"Improvement: +{result['improvement']} points")
            print(f"Replacements Made: {result['replacements_made']}")
            
            print(f"\n--- ORIGINAL TEXT ---")
            print(result['original_text'])
            
            print(f"\n--- SIMPLIFIED TEXT ---")
            print(result['simplified_text'])
            
            print(f"\n--- WORD REPLACEMENTS ---")
            for i, replacement in enumerate(result['replacement_log'][:10], 1):
                print(f"{i:2d}. {replacement['original']} → {replacement['replacement']}")
            
            if len(result['replacement_log']) > 10:
                print(f"    ... and {len(result['replacement_log']) - 10} more replacements")
            
            # Check if paragraph structure is preserved
            orig_paragraphs = result['original_text'].split('\n\n')
            simp_paragraphs = result['simplified_text'].split('\n\n')
            
            print(f"\n--- STRUCTURE ANALYSIS ---")
            print(f"Original paragraphs: {len(orig_paragraphs)}")
            print(f"Simplified paragraphs: {len(simp_paragraphs)}")
            print(f"Structure preserved: {'✅' if len(orig_paragraphs) == len(simp_paragraphs) else '❌'}")
            
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    print("🎯 Testing Format-Preserving SimplifyRead System")
    print("=" * 60)
    
    test_format_preservation()
    
    print(f"\n{'='*100}")
    print("✅ Format-preserving testing completed!")
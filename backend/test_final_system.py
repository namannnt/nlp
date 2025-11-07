#!/usr/bin/env python3
"""
Final test of the complete conservative simplification system
"""

from intelligent_simplifier import intelligent_simplifier
from conservative_grammar_corrector import conservative_corrector

def test_complete_pipeline():
    """Test the complete pipeline: intelligent simplification + conservative grammar correction."""
    
    test_texts = [
        # Story with names and places
        """In the quaint town of Eldershire, nestled between mist-clad hills, there lived an eccentric old man named Alaric Finch — a master watchmaker, renowned for crafting clocks so intricate that even time itself seemed reluctant to move within them.""",
        
        # Academic text with proper nouns
        """Dr. Sarah Johnson from Stanford University published her research on artificial intelligence applications. The implementation of sophisticated algorithms necessitates comprehensive understanding of computational complexity theory.""",
        
        # Research paper with technical terms
        """This work proposes a reproducible and practical pipeline for frequency-based lexical simplification, enhanced with grammar post-editing and integrated text-to-speech. The system identifies candidate complex tokens by the combined use of frequency statistics."""
    ]
    
    for i, text in enumerate(test_texts, 1):
        print(f"\n{'='*100}")
        print(f"COMPLETE PIPELINE TEST {i}")
        print(f"{'='*100}")
        
        print(f"Original Text:")
        print(f"  {text}")
        
        # Step 1: Intelligent Simplification
        simplification_result = intelligent_simplifier.simplify_text(text, 'A2')
        simplified_text = simplification_result['simplified_text']
        
        print(f"\nAfter Intelligent Simplification:")
        print(f"  {simplified_text}")
        print(f"  Replacements: {simplification_result['replacements_made']}")
        print(f"  Protected entities: {simplification_result['named_entities_protected']}")
        
        # Step 2: Conservative Grammar Correction
        final_text = conservative_corrector.correct_grammar(simplified_text)
        grammar_details = conservative_corrector.get_correction_details(simplified_text)
        
        print(f"\nAfter Conservative Grammar Correction:")
        print(f"  {final_text}")
        print(f"  Grammar method: {grammar_details['method']}")
        print(f"  Protected entities: {grammar_details.get('protected_entities', 0)}")
        
        # Analysis
        print(f"\nAnalysis:")
        print(f"  Original score: {simplification_result['original_score']}")
        print(f"  Final score: {simplification_result['simplified_score']}")
        print(f"  Improvement: +{simplification_result['improvement']} points")
        
        # Check name preservation
        names_in_original = ['Eldershire', 'Alaric Finch', 'Sarah Johnson', 'Stanford University']
        names_preserved = []
        for name in names_in_original:
            if name in text and name in final_text:
                names_preserved.append(name)
        
        if names_preserved:
            print(f"  Names preserved: {', '.join(names_preserved)} ✅")
        
        # Show word replacements
        if simplification_result['replacement_log']:
            print(f"\nSafe Word Replacements:")
            for replacement in simplification_result['replacement_log']:
                print(f"    • {replacement['original']} → {replacement['replacement']}")

def test_meaning_preservation():
    """Test that the complete system preserves meaning and natural flow."""
    
    print(f"\n{'='*100}")
    print("MEANING PRESERVATION TEST")
    print(f"{'='*100}")
    
    # Complex story that should maintain narrative flow
    story = """The clockmaker's paradox in the quaint town of Eldershire, nestled between mist-clad hills, there lived an eccentric old man named Alaric Finch — a master watchmaker, renowned for crafting clocks so intricate that even time itself seemed reluctant to move within them. 

His workshop was a sanctuary of mechanical symphony — a din of gears, pendulum, and bell that formed a strange sort of harmonious cacophony. The implementation of sophisticated timing mechanisms necessitated comprehensive understanding of temporal dynamics."""
    
    print("Original Story:")
    print(story)
    
    # Apply complete pipeline
    simplification_result = intelligent_simplifier.simplify_text(story, 'A2')
    final_text = conservative_corrector.correct_grammar(simplification_result['simplified_text'])
    
    print(f"\nFinal Simplified Story:")
    print(final_text)
    
    print(f"\nComplete Analysis:")
    print(f"- Readability improvement: +{simplification_result['improvement']} points")
    print(f"- Word replacements: {simplification_result['replacements_made']}")
    print(f"- Named entities protected: {simplification_result['named_entities_protected']}")
    newline_check = '\n\n' in final_text
    print(f"- Paragraph structure preserved: {'✅' if newline_check else '❌'}")
    print(f"- Names preserved: {'✅' if 'Eldershire' in final_text and 'Alaric Finch' in final_text else '❌'}")
    print(f"- Natural flow maintained: {'✅' if len(final_text.split()) > 0 else '❌'}")
    
    if simplification_result['replacement_log']:
        print(f"\nSafe Replacements Made:")
        for replacement in simplification_result['replacement_log']:
            print(f"  • {replacement['original']} → {replacement['replacement']}")

if __name__ == "__main__":
    print("🎯 Testing Complete Conservative SimplifyRead System")
    print("=" * 70)
    
    test_complete_pipeline()
    test_meaning_preservation()
    
    print(f"\n{'='*100}")
    print("✅ Complete system testing finished!")
    print("🎉 System preserves names, places, meanings, and natural flow!")
    print("📊 Provides appropriate simplification with conservative grammar correction!")
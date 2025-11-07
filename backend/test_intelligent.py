#!/usr/bin/env python3
"""
Test the intelligent simplification system that preserves meaning and natural flow
"""

from intelligent_simplifier import intelligent_simplifier

def test_intelligent_simplification():
    """Test intelligent simplification with various text types."""
    
    test_texts = [
        # Academic text
        """The implementation of sophisticated algorithms necessitates comprehensive understanding of computational complexity theory. Subsequently, researchers demonstrated that the methodology facilitates significant improvements in performance metrics.""",
        
        # Story with names and places
        """In the quaint town of Eldershire, nestled between mist-clad hills, there lived an eccentric old man named Alaric Finch — a master watchmaker, renowned for crafting clocks so intricate that even time itself seemed reluctant to move within them. His workshop was a sanctuary of mechanical symphony.""",
        
        # Technical text with proper nouns
        """Dr. Sarah Johnson from Stanford University published her research on artificial intelligence applications in the Journal of Computer Science. The study demonstrates how machine learning algorithms can optimize database performance in enterprise systems.""",
        
        # Research paper excerpt
        """This work proposes a reproducible and practical pipeline for frequency-based lexical simplification, enhanced with grammar post-editing and integrated text-to-speech. The system identifies candidate complex tokens by the combined use of frequency statistics and curated vocabulary lists."""
    ]
    
    levels = ['A2', 'B1', 'B2']
    
    for i, text in enumerate(test_texts, 1):
        print(f"\n{'='*100}")
        print(f"TEST {i}: {text[:80]}...")
        print(f"{'='*100}")
        
        for level in levels:
            print(f"\n--- CEFR Level: {level} ---")
            
            try:
                result = intelligent_simplifier.simplify_text(text, level)
                
                print(f"Original Score: {result['original_score']}")
                print(f"Simplified Score: {result['simplified_score']}")
                print(f"Improvement: +{result['improvement']} points")
                print(f"Replacements Made: {result['replacements_made']}")
                print(f"Named Entities Protected: {result['named_entities_protected']}")
                
                print(f"\nOriginal:")
                print(f"  {result['original_text']}")
                print(f"\nSimplified:")
                print(f"  {result['simplified_text']}")
                
                if result['replacement_log']:
                    print(f"\nWord Replacements:")
                    for replacement in result['replacement_log']:
                        print(f"  • {replacement['original']} → {replacement['replacement']}")
                else:
                    print(f"\nNo replacements made - text already appropriate for {level} level")
                
            except Exception as e:
                print(f"Error: {e}")
                import traceback
                traceback.print_exc()

def test_meaning_preservation():
    """Test that meaning and natural flow are preserved."""
    
    print(f"\n{'='*100}")
    print("MEANING PRESERVATION TEST")
    print(f"{'='*100}")
    
    # Test with a story that should maintain its narrative flow
    story = """The clockmaker's paradox in the quaint town of Eldershire, nestled between mist-clad hills, there lived an eccentric old man named Alaric Finch — a master watchmaker, renowned for crafting clocks so intricate that even time itself seemed reluctant to move within them. Lyric's workshop was a sanctuary of cheek sounds — a din of train, pendulum, and bell that formed a strange sort of mechanical symphony."""
    
    result = intelligent_simplifier.simplify_text(story, 'A2')
    
    print("Original Story:")
    print(result['original_text'])
    print("\nSimplified Story:")
    print(result['simplified_text'])
    print(f"\nAnalysis:")
    print(f"- Readability improvement: +{result['improvement']} points")
    print(f"- Replacements made: {result['replacements_made']}")
    print(f"- Named entities protected: {result['named_entities_protected']}")
    print(f"- Names preserved: {'Eldershire' in result['simplified_text'] and 'Alaric Finch' in result['simplified_text']}")
    
    if result['replacement_log']:
        print(f"\nSafe replacements made:")
        for replacement in result['replacement_log']:
            print(f"  • {replacement['original']} → {replacement['replacement']}")

if __name__ == "__main__":
    print("🧠 Testing Intelligent SimplifyRead System")
    print("=" * 60)
    
    test_intelligent_simplification()
    test_meaning_preservation()
    
    print(f"\n{'='*100}")
    print("✅ Intelligent testing completed!")
#!/usr/bin/env python3
"""
Test the aggressive simplification system
"""

from aggressive_simplify import aggressive_simplifier

def test_aggressive_simplification():
    """Test aggressive simplification with complex academic text."""
    
    test_texts = [
        "The implementation of sophisticated algorithms necessitates comprehensive understanding of computational complexity theory.",
        "Subsequently, the researchers demonstrated that the methodology facilitates significant improvements in performance metrics.",
        "The utilization of advanced techniques enables practitioners to achieve optimal results in complex scenarios.",
        "The clockmaker's paradox in the quaint town of Eldershire, nestled between mist-clad hills, there lived an eccentric old man named Alaric Finch — a master watchmaker, renowned for crafting clocks so intricate that even time itself seemed reluctant to move within them."
    ]
    
    levels = ['A1', 'A2', 'B1']
    
    for i, text in enumerate(test_texts, 1):
        print(f"\n{'='*100}")
        print(f"TEST {i}: {text[:80]}...")
        print(f"{'='*100}")
        
        for level in levels:
            print(f"\n--- CEFR Level: {level} ---")
            
            try:
                result = aggressive_simplifier.simplify_text(text, level)
                
                print(f"Original Score: {result['original_score']}")
                print(f"Simplified Score: {result['simplified_score']}")
                print(f"Improvement: +{result['improvement']} points")
                print(f"Replacements Made: {result['replacements_made']}")
                print(f"\nOriginal: {result['original_text']}")
                print(f"Simplified: {result['simplified_text']}")
                
                if result['replacement_log']:
                    print(f"\nWord Replacements:")
                    for replacement in result['replacement_log']:
                        print(f"  • {replacement['original']} → {replacement['replacement']}")
                
            except Exception as e:
                print(f"Error: {e}")
                import traceback
                traceback.print_exc()

if __name__ == "__main__":
    print("🚀 Testing Aggressive SimplifyRead System")
    print("=" * 60)
    
    test_aggressive_simplification()
    
    print(f"\n{'='*100}")
    print("✅ Aggressive testing completed!")
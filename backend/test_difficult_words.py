#!/usr/bin/env python3
"""Test that difficult words are being simplified."""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from research_grade_simplifier import research_simplifier

def test_difficult_words():
    """Test simplification of difficult words."""
    
    test_cases = [
        {
            'text': "The magnificent building demonstrated extraordinary architecture.",
            'difficult_words': ['magnificent', 'demonstrated', 'extraordinary'],
            'level': 'B1'
        },
        {
            'text': "We must utilize comprehensive strategies to facilitate progress.",
            'difficult_words': ['utilize', 'comprehensive', 'facilitate'],
            'level': 'B1'
        },
        {
            'text': "The ephemeral beauty was exquisite and mesmerizing.",
            'difficult_words': ['ephemeral', 'exquisite', 'mesmerizing'],
            'level': 'B1'
        },
        {
            'text': "Subsequently, the sophisticated mechanism demonstrated meticulous precision.",
            'difficult_words': ['subsequently', 'sophisticated', 'demonstrated', 'meticulous'],
            'level': 'B1'
        }
    ]
    
    print("\n" + "="*80)
    print("DIFFICULT WORD SIMPLIFICATION TEST")
    print("="*80)
    
    total_difficult = 0
    total_simplified = 0
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n{i}. Test Case:")
        print(f"   Original: {test['text']}")
        print(f"   Difficult words: {', '.join(test['difficult_words'])}")
        
        result = research_simplifier.simplify_text(test['text'], test['level'])
        simplified = result['simplified_text']
        
        print(f"   Simplified: {simplified}")
        print(f"   Replacements made: {result['replacements_made']}")
        
        # Check which difficult words were simplified
        simplified_lower = simplified.lower()
        simplified_count = 0
        
        for word in test['difficult_words']:
            total_difficult += 1
            if word.lower() not in simplified_lower:
                simplified_count += 1
                total_simplified += 1
                print(f"   ✅ '{word}' was simplified")
            else:
                print(f"   ⚠️ '{word}' was NOT simplified")
        
        # Show replacement log
        if result['replacement_log']:
            print(f"   Replacements:")
            for rep in result['replacement_log']:
                print(f"     - {rep['original']} → {rep['replacement']}")
        
        print(f"   Score: {simplified_count}/{len(test['difficult_words'])} difficult words simplified")
    
    print("\n" + "="*80)
    print(f"OVERALL: {total_simplified}/{total_difficult} difficult words simplified")
    print(f"Success Rate: {(total_simplified/total_difficult*100):.1f}%")
    
    if total_simplified / total_difficult >= 0.6:
        print("✅ PASSED: Good simplification rate (≥60%)")
    else:
        print("⚠️ WARNING: Low simplification rate (<60%)")
    
    print("="*80 + "\n")

if __name__ == "__main__":
    test_difficult_words()

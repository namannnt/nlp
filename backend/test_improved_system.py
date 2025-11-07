#!/usr/bin/env python3
"""
Test the improved SimplifyRead system with:
1. Better word validation (no incorrect substitutions)
2. ML-based grammar correction
3. Meaning and style preservation
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from research_grade_simplifier import research_simplifier
try:
    from ml_grammar_corrector import ml_grammar_corrector
    ML_AVAILABLE = True
except:
    ML_AVAILABLE = False
    print("⚠️ ML Grammar Corrector not available")

def test_word_validation():
    """Test that incorrect word substitutions are prevented."""
    print("\n" + "="*80)
    print("TEST 1: Word Validation (Prevent Incorrect Substitutions)")
    print("="*80)
    
    test_cases = [
        {
            'text': "The gears in the machine turn smoothly.",
            'should_not_contain': ['years'],  # Should NOT replace 'gears' with 'years'
            'description': "Should preserve 'gears' (not replace with 'years')"
        },
        {
            'text': "This is a paradox that challenges our understanding.",
            'should_not_contain': ['paradol', 'pair'],  # Should NOT make phonetic errors
            'description': "Should preserve 'paradox' (not replace with nonsense)"
        },
        {
            'text': "The horologist carefully examined the watch.",
            'should_contain': ['watchmaker'],  # Should replace rare word correctly
            'description': "Should replace 'horologist' with 'watchmaker'"
        }
    ]
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n{i}. {test['description']}")
        print(f"   Original: {test['text']}")
        
        result = research_simplifier.simplify_text(test['text'], 'B1')
        simplified = result['simplified_text']
        
        print(f"   Simplified: {simplified}")
        print(f"   Replacements: {result['replacements_made']}")
        
        # Check validation
        passed = True
        if 'should_not_contain' in test:
            for word in test['should_not_contain']:
                if word.lower() in simplified.lower():
                    print(f"   ❌ FAILED: Found incorrect word '{word}'")
                    passed = False
        
        if 'should_contain' in test:
            for word in test['should_contain']:
                if word.lower() not in simplified.lower():
                    print(f"   ⚠️ WARNING: Expected word '{word}' not found")
        
        if passed:
            print(f"   ✅ PASSED")

def test_grammar_correction():
    """Test ML-based grammar correction."""
    print("\n" + "="*80)
    print("TEST 2: ML Grammar Correction")
    print("="*80)
    
    if not ML_AVAILABLE:
        print("⚠️ ML Grammar Corrector not available - skipping test")
        return
    
    test_cases = [
        {
            'text': "He have a book.",
            'expected_fix': "has",
            'description': "Subject-verb agreement"
        },
        {
            'text': "I saw a elephant yesterday.",
            'expected_fix': "an elephant",
            'description': "Article correction (a/an)"
        },
        {
            'text': "The childs are playing.",
            'expected_fix': "children",
            'description': "Plural correction"
        },
        {
            'text': "She go to school every day.",
            'expected_fix': "goes",
            'description': "Verb tense"
        }
    ]
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n{i}. {test['description']}")
        print(f"   Original: {test['text']}")
        
        corrected = ml_grammar_corrector.correct_grammar(test['text'], use_model=True)
        
        print(f"   Corrected: {corrected}")
        
        if test['expected_fix'].lower() in corrected.lower():
            print(f"   ✅ PASSED: Contains expected fix '{test['expected_fix']}'")
        else:
            print(f"   ⚠️ Check: Expected '{test['expected_fix']}'")

def test_meaning_preservation():
    """Test that meaning and style are preserved."""
    print("\n" + "="*80)
    print("TEST 3: Meaning and Style Preservation")
    print("="*80)
    
    test_text = """The magnificent clockwork mechanism demonstrated extraordinary 
precision. Each intricate gear meshed perfectly with its neighbors, creating 
a symphony of mechanical harmony. The horologist meticulously examined every 
component, ensuring optimal functionality."""
    
    print(f"\nOriginal Text:")
    print(test_text)
    
    result = research_simplifier.simplify_text(test_text, 'B1')
    simplified = result['simplified_text']
    
    print(f"\nSimplified Text:")
    print(simplified)
    
    if ML_AVAILABLE:
        corrected = ml_grammar_corrector.correct_grammar(simplified, use_model=True)
        print(f"\nGrammar-Corrected Text:")
        print(corrected)
    
    print(f"\nMetrics:")
    print(f"  - Replacements: {result['replacements_made']}")
    print(f"  - Original Score: {result['original_score']}")
    print(f"  - Simplified Score: {result['simplified_score']}")
    print(f"  - Improvement: +{result['improvement']}")
    print(f"  - Zipf Improvement: +{result['zipf_improvement']}")
    
    # Check that key concepts are preserved
    key_concepts = ['clock', 'gear', 'precision', 'watchmaker']
    preserved = sum(1 for concept in key_concepts if concept in simplified.lower())
    
    print(f"\nKey Concepts Preserved: {preserved}/{len(key_concepts)}")
    if preserved >= len(key_concepts) * 0.75:
        print("✅ PASSED: Meaning well preserved")
    else:
        print("⚠️ WARNING: Some meaning may be lost")

def test_full_pipeline():
    """Test the complete pipeline with a poetic text."""
    print("\n" + "="*80)
    print("TEST 4: Full Pipeline (Poetic Text)")
    print("="*80)
    
    poetic_text = """The ephemeral beauty of the sunset illuminated the tranquil 
landscape. Golden rays cascaded through the clouds, creating an exquisite 
tapestry of colors. The serene atmosphere evoked profound contemplation."""
    
    print(f"\nOriginal Poetic Text:")
    print(poetic_text)
    
    # Step 1: Simplify
    result = research_simplifier.simplify_text(poetic_text, 'B1')
    simplified = result['simplified_text']
    
    print(f"\nAfter Simplification:")
    print(simplified)
    print(f"Replacements: {result['replacements_made']}")
    
    # Step 2: Grammar correction
    if ML_AVAILABLE:
        final = ml_grammar_corrector.correct_grammar(simplified, use_model=True)
        print(f"\nAfter Grammar Correction:")
        print(final)
    else:
        final = simplified
        print("\n⚠️ ML Grammar not available - using simplified text")
    
    # Evaluate
    print(f"\nEvaluation:")
    print(f"  Grammar: Check for correct articles, plurals, tenses")
    print(f"  Meaning: Sunset, beauty, colors should be preserved")
    print(f"  Poetic Tone: Should maintain some descriptive quality")
    print(f"  Word Choice: No incorrect substitutions")
    
    # Check for common issues
    issues = []
    if 'years' in final and 'gears' not in poetic_text:
        issues.append("Incorrect 'years' substitution")
    if ' a a' in final or ' an an' in final:
        issues.append("Duplicate articles")
    
    if issues:
        print(f"\n❌ Issues Found:")
        for issue in issues:
            print(f"  - {issue}")
    else:
        print(f"\n✅ No obvious issues detected")

if __name__ == "__main__":
    print("\n" + "="*80)
    print("IMPROVED SIMPLIFYREAD SYSTEM TEST SUITE")
    print("="*80)
    print("\nTesting improvements:")
    print("1. Word validation (prevent incorrect substitutions)")
    print("2. ML-based grammar correction")
    print("3. Meaning and style preservation")
    print("4. Full pipeline with poetic text")
    
    test_word_validation()
    test_grammar_correction()
    test_meaning_preservation()
    test_full_pipeline()
    
    print("\n" + "="*80)
    print("TEST SUITE COMPLETE")
    print("="*80)
    print("\nNext steps:")
    print("1. Install transformers: pip install transformers torch")
    print("2. Restart API server to load ML grammar corrector")
    print("3. Test with your specific texts")
    print("="*80 + "\n")

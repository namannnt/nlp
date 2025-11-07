#!/usr/bin/env python3
"""
Test script for the enhanced CEFR simplification system
"""

from enhanced_simplify import cefr_simplifier
from enhanced_grammar_corrector import enhanced_corrector
import json

def test_simplification():
    """Test the CEFR simplification with various difficulty levels."""
    
    test_texts = [
        "The implementation of sophisticated algorithms necessitates comprehensive understanding of computational complexity theory.",
        "Subsequently, the researchers demonstrated that the methodology facilitates significant improvements in performance metrics.",
        "The utilization of advanced techniques enables practitioners to achieve optimal results in complex scenarios."
    ]
    
    levels = ['A1', 'A2', 'B1', 'B2']
    
    for text in test_texts:
        print(f"\n{'='*80}")
        print(f"Original: {text}")
        print(f"{'='*80}")
        
        for level in levels:
            print(f"\n--- CEFR Level: {level} ---")
            
            try:
                result = cefr_simplifier.simplify_text(text, level)
                
                print(f"Simplified: {result['simplified_text']}")
                print(f"Replacements: {result['replacements_made']}")
                print(f"Score improvement: {result['original_score']:.1f} → {result['simplified_score']:.1f} (+{result['improvement']:.1f})")
                
                if result['replacement_log']:
                    print("Word replacements:")
                    for replacement in result['replacement_log'][:3]:  # Show first 3
                        print(f"  • {replacement['original']} → {replacement['replacement']}")
                
            except Exception as e:
                print(f"Error: {e}")

def test_grammar_correction():
    """Test the enhanced grammar correction."""
    
    test_texts = [
        "This are a test sentence with grammar error.",
        "He don't like to go there often.",
        "The book what I read yesterday was interesting."
    ]
    
    print(f"\n{'='*80}")
    print("GRAMMAR CORRECTION TESTS")
    print(f"{'='*80}")
    
    for text in test_texts:
        print(f"\nOriginal: {text}")
        
        try:
            corrected = enhanced_corrector.correct_grammar(text)
            details = enhanced_corrector.get_correction_details(text)
            
            print(f"Corrected: {corrected}")
            print(f"Method: {details.get('method', 'unknown')}")
            
            if details.get('corrections'):
                print("Corrections made:")
                for correction in details['corrections'][:2]:  # Show first 2
                    print(f"  • {correction.get('original', '')} → {correction.get('suggestion', '')}")
        
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    print("🧪 Testing Enhanced SimplifyRead System")
    print("=" * 50)
    
    test_simplification()
    test_grammar_correction()
    
    print(f"\n{'='*80}")
    print("✅ Testing completed!")
#!/usr/bin/env python3
"""
Test paragraph structure preservation
"""

from intelligent_simplifier import intelligent_simplifier

def test_paragraph_preservation():
    """Test that paragraph structure is exactly preserved."""
    
    # Multi-paragraph text with exact structure that should be preserved
    test_text = """In that instant, he understood the paradox: to master time is to be devoured by it. The next morning, the townsfolk found his shop silent, every clock frozen at exactly midnight.

To this day, travelers claim that on certain misty nights, the clocks of Eldershire tick backward — ever so faintly — as though the universe still remembers Alaric Finch's final experiment."""
    
    print("Original Text:")
    print(repr(test_text))
    print("\nOriginal Text (formatted):")
    print(test_text)
    
    result = intelligent_simplifier.simplify_text(test_text, 'A2')
    
    print(f"\nSimplified Text:")
    print(repr(result['simplified_text']))
    print(f"\nSimplified Text (formatted):")
    print(result['simplified_text'])
    
    # Check paragraph structure
    orig_paragraphs = test_text.split('\n\n')
    simp_paragraphs = result['simplified_text'].split('\n\n')
    
    print(f"\n--- STRUCTURE ANALYSIS ---")
    print(f"Original paragraphs: {len(orig_paragraphs)}")
    print(f"Simplified paragraphs: {len(simp_paragraphs)}")
    print(f"Structure preserved: {'✅' if len(orig_paragraphs) == len(simp_paragraphs) else '❌'}")
    
    print(f"\nParagraph-by-paragraph comparison:")
    for i, (orig, simp) in enumerate(zip(orig_paragraphs, simp_paragraphs), 1):
        print(f"\nParagraph {i}:")
        print(f"  Original: {orig[:80]}...")
        print(f"  Simplified: {simp[:80]}...")
    
    print(f"\nReplacements made: {result['replacements_made']}")
    print(f"Readability improvement: +{result['improvement']} points")
    
    if result['replacement_log']:
        print(f"\nWord replacements:")
        for replacement in result['replacement_log'][:5]:
            print(f"  • {replacement['original']} → {replacement['replacement']}")

if __name__ == "__main__":
    print("📝 Testing Paragraph Structure Preservation")
    print("=" * 60)
    
    test_paragraph_preservation()
    
    print(f"\n{'='*60}")
    print("✅ Paragraph preservation testing completed!")
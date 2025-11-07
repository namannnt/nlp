#!/usr/bin/env python3
"""
Comprehensive test of the fixed paragraph formatting
"""

import requests
import json

def test_paragraph_formatting():
    """Test paragraph formatting with various scenarios."""
    
    test_cases = [
        {
            'name': 'Simple single paragraph',
            'text': 'This is a simple paragraph with utilization and methodology.',
            'expected_paragraphs': 1
        },
        {
            'name': 'Two paragraphs',
            'text': 'First paragraph with sophisticated terminology.\n\nSecond paragraph with comprehensive analysis.',
            'expected_paragraphs': 2
        },
        {
            'name': 'Three paragraphs with complex words',
            'text': 'The utilization of advanced methodologies requires careful consideration.\n\nFurthermore, the implementation of optimization protocols necessitates extensive documentation.\n\nSubsequently, the development of enhancement strategies facilitates improved performance.',
            'expected_paragraphs': 3
        },
        {
            'name': 'Multiple sentences per paragraph',
            'text': 'This is the first sentence of paragraph one. This is the second sentence with utilization. This is the third sentence with methodology.\n\nThis is paragraph two with sophisticated analysis. It has multiple sentences as well. Each sentence should be preserved properly.',
            'expected_paragraphs': 2
        }
    ]

    print('🧪 COMPREHENSIVE PARAGRAPH FORMATTING TEST')
    print('=' * 60)

    all_passed = True

    for i, test_case in enumerate(test_cases, 1):
        print(f'\n📝 Test {i}: {test_case["name"]}')
        print('-' * 40)
        
        # Test via API
        try:
            response = requests.post('http://localhost:5000/simplify', 
                                   json={'text': test_case['text'], 'target_level': 'B1'},
                                   headers={'Content-Type': 'application/json'})
            
            if response.status_code == 200:
                result = response.json()
                
                input_paragraphs = len(test_case['text'].split('\n\n'))
                output_paragraphs = len(result['simplified_text'].split('\n\n'))
                
                print(f'Input paragraphs: {input_paragraphs}')
                print(f'Output paragraphs: {output_paragraphs}')
                print(f'Expected paragraphs: {test_case["expected_paragraphs"]}')
                print(f'Structure preserved: {input_paragraphs == output_paragraphs == test_case["expected_paragraphs"]}')
                print(f'Replacements made: {result["replacements_made"]}')
                print(f'Readability improvement: +{result["improvement"]} points')
                
                # Check for clean formatting
                lines = result['simplified_text'].split('\n')
                has_trailing_spaces = any(line.endswith(' ') for line in lines)
                print(f'Clean formatting (no trailing spaces): {not has_trailing_spaces}')
                
                # Verify expected paragraph count
                test_passed = (output_paragraphs == test_case['expected_paragraphs'] and 
                              input_paragraphs == output_paragraphs and 
                              not has_trailing_spaces)
                
                print(f'✅ PASSED' if test_passed else f'❌ FAILED')
                
                if not test_passed:
                    all_passed = False
                    print(f'Expected: {test_case["expected_paragraphs"]} paragraphs')
                    print(f'Got: {output_paragraphs} paragraphs')
                    print(f'Trailing spaces: {has_trailing_spaces}')
                
                print(f'\nFormatted output:')
                print(result['simplified_text'])
                
            else:
                print(f'❌ API Error: {response.status_code}')
                all_passed = False
                
        except Exception as e:
            print(f'❌ Test failed: {e}')
            all_passed = False

    print(f'\n{"=" * 60}')
    print(f'🎯 OVERALL RESULT: {"✅ ALL TESTS PASSED" if all_passed else "❌ SOME TESTS FAILED"}')
    print(f'📊 Paragraph formatting is {"WORKING PERFECTLY" if all_passed else "NEEDS ATTENTION"}')

if __name__ == "__main__":
    test_paragraph_formatting()
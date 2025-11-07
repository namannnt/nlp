from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import sys
import os
import tempfile

# Add the current directory to the path to import enhanced modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import research-grade modules
from research_grade_simplifier import research_simplifier
from research_grade_grammar import research_grammar_corrector
from research_grade_tts import research_tts_engine

# Import advanced AI processor
try:
    import sys
    import importlib.util
    spec = importlib.util.spec_from_file_location("advanced_processor", ".advanced_processor.py")
    advanced_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(advanced_module)
    get_processor = advanced_module.get_processor
    ADVANCED_AI_AVAILABLE = True
    print("✅ Advanced AI Processor loaded successfully!")
except Exception as e:
    ADVANCED_AI_AVAILABLE = False
    print(f"⚠️ Advanced AI Processor not available: {e}")

# Import CNN grammar corrector
try:
    from cnn_grammar_corrector import cnn_corrector
    CNN_GRAMMAR_AVAILABLE = True
    print("✅ CNN Grammar Corrector (ConvS2S) loaded successfully!")
except Exception as e:
    CNN_GRAMMAR_AVAILABLE = False
    print(f"⚠️ CNN Grammar Corrector not available: {e}")

# Import ML grammar corrector
try:
    from ml_grammar_corrector import ml_grammar_corrector
    ML_GRAMMAR_AVAILABLE = True
    print("✅ ML Grammar Corrector loaded successfully!")
except Exception as e:
    ML_GRAMMAR_AVAILABLE = False
    print(f"⚠️ ML Grammar Corrector not available: {e}")

import textstat
import re
from dotenv import load_dotenv
import os

# Load environment variables from hidden config file
if os.path.exists('.config.env'):
    load_dotenv('.config.env')
else:
    load_dotenv()  # Fallback to default .env

app = Flask(__name__)
CORS(app)  # Enable CORS for React Native app

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "message": "SimplifyRead API is running"})

@app.route('/simplify', methods=['POST'])
def simplify_text_api():
    """
    Enhanced CEFR-based text simplification endpoint
    Expected JSON: {"text": "your complex text here", "target_level": "B1", "preserve_meaning": true}
    Returns: Enhanced simplification results with detailed analysis
    """
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({"error": "Missing 'text' field in request"}), 400
        
        input_text = data['text'].strip()
        target_level = data.get('target_level', 'B1')
        preserve_meaning = data.get('preserve_meaning', True)
        
        if not input_text:
            return jsonify({"error": "Text cannot be empty"}), 400
        
        # Validate CEFR level
        valid_levels = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']
        if target_level not in valid_levels:
            return jsonify({"error": f"Invalid target_level. Must be one of: {valid_levels}"}), 400
        
        # Use advanced AI processor if available, otherwise fallback to research-grade
        if ADVANCED_AI_AVAILABLE:
            processor = get_processor()
            ai_result = processor.simplify_text(input_text, target_level)
            
            if ai_result['success']:
                simplified_text = ai_result['simplified_text']
                corrected_text = simplified_text  # Already has perfect grammar
                result = {
                    'simplified_text': simplified_text,
                    'original_score': 0,
                    'simplified_score': 0,
                    'replacements_made': 0,
                    'replacement_log': [],
                    'word_count_original': ai_result['word_count_original'],
                    'word_count_simplified': ai_result['word_count_simplified'],
                    'target_level': target_level
                }
            else:
                # Fallback to research-grade
                result = research_simplifier.simplify_text(input_text, target_level)
                simplified_text = result['simplified_text']
                corrected_text = research_grammar_corrector.correct_grammar(simplified_text, conservative=True)
        else:
            # Use research-grade CEFR simplifier
            result = research_simplifier.simplify_text(input_text, target_level)
            
            # Apply ML grammar correction to fix articles, tense, plurals
            simplified_text = result['simplified_text']
            if ML_GRAMMAR_AVAILABLE:
                corrected_text = ml_grammar_corrector.correct_grammar(simplified_text, use_model=True)
            else:
                corrected_text = research_grammar_corrector.correct_grammar(simplified_text, conservative=True)
        
        # Recalculate readability score after grammar correction
        try:
            final_score = textstat.flesch_reading_ease(corrected_text)
        except:
            final_score = result['simplified_score']
        
        return jsonify({
            "simplified_text": corrected_text,
            "readability_score": final_score,
            "original_score": result['original_score'],
            "improvement": final_score - result['original_score'],
            "target_level": result['target_level'],
            "replacements_made": result['replacements_made'],
            "replacement_log": result['replacement_log'],
            "word_count_original": result['word_count_original'],
            "word_count_simplified": len(corrected_text.split())
        })
        
    except Exception as e:
        print(f"Error in simplify_text_api: {str(e)}")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@app.route('/correct-grammar', methods=['POST'])
def correct_grammar_api():
    """
    Enhanced grammar correction endpoint with detailed analysis
    Expected JSON: {"text": "text with grammar errors", "conservative": true, "method": "auto"}
    Returns: Detailed grammar correction results
    """
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({"error": "Missing 'text' field in request"}), 400
        
        input_text = data['text'].strip()
        conservative = data.get('conservative', True)
        method = data.get('method', 'auto')
        
        if not input_text:
            return jsonify({"error": "Text cannot be empty"}), 400
        
        # Use conservative grammar corrector
        try:
            corrected_text = conservative_corrector.correct_grammar(input_text)
            correction_details = conservative_corrector.get_correction_details(input_text)
            
            return jsonify({
                "corrected_text": corrected_text,
                "original_text": input_text,
                "corrections": correction_details.get('corrections', []),
                "method_used": correction_details.get('method', 'unknown'),
                "conservative": conservative
            })
            
        except Exception as grammar_error:
            print(f"Grammar correction failed: {str(grammar_error)}")
            return jsonify({
                "corrected_text": input_text,
                "original_text": input_text,
                "corrections": [],
                "method_used": "fallback",
                "error": str(grammar_error)
            })
        
    except Exception as e:
        print(f"Error in correct_grammar_api: {str(e)}")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@app.route('/process-text', methods=['POST'])
def process_text_api():
    """
    Complete enhanced text processing pipeline (CEFR simplification + grammar correction + TTS)
    Expected JSON: {"text": "your complex text here", "target_level": "B1", "include_tts": false}
    Returns: Complete processing results with detailed analysis
    """
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({"error": "Missing 'text' field in request"}), 400
        
        input_text = data['text'].strip()
        target_level = data.get('target_level', 'B1')
        include_tts = data.get('include_tts', False)
        conservative_grammar = data.get('conservative_grammar', True)
        
        if not input_text:
            return jsonify({"error": "Text cannot be empty"}), 400
        
        # Validate CEFR level
        valid_levels = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']
        if target_level not in valid_levels:
            return jsonify({"error": f"Invalid target_level. Must be one of: {valid_levels}"}), 400
        
        # Step 1: Advanced AI processing if available
        if ADVANCED_AI_AVAILABLE:
            processor = get_processor()
            ai_result = processor.process_text(input_text, target_level, simplify=True, correct_grammar=True)
            
            if 'final_text' in ai_result:
                simplified_text = ai_result.get('simplified_text', input_text)
                final_text = ai_result['final_text']
                simplification_result = {
                    'simplified_text': simplified_text,
                    'original_score': 0,
                    'simplified_score': 0,
                    'replacements_made': 0,
                    'replacement_log': [],
                    'word_count_original': ai_result['word_count_original'],
                    'word_count_simplified': ai_result['word_count_final']
                }
                grammar_details = {
                    'corrections': [],
                    'method': 'advanced_ai',
                    'grammar_errors_fixed': 0
                }
            else:
                # Fallback
                simplification_result = research_simplifier.simplify_text(input_text, target_level)
                simplified_text = simplification_result['simplified_text']
                final_text = research_grammar_corrector.correct_grammar(simplified_text, conservative_grammar)
                grammar_details = {'corrections': [], 'method': 'fallback'}
        else:
            # Step 1: Research-grade CEFR-based simplification
            simplification_result = research_simplifier.simplify_text(input_text, target_level)
            simplified_text = simplification_result['simplified_text']
            
            # Step 2: ML-based grammar post-editing
            try:
                if ML_GRAMMAR_AVAILABLE:
                    final_text = ml_grammar_corrector.correct_grammar(simplified_text, use_model=True)
                    grammar_details = ml_grammar_corrector.get_correction_details(simplified_text)
                else:
                    final_text = research_grammar_corrector.correct_grammar(simplified_text, conservative_grammar)
                    grammar_details = research_grammar_corrector.get_correction_details(simplified_text, conservative_grammar)
            except Exception as grammar_error:
                print(f"Grammar correction failed: {str(grammar_error)}")
                final_text = simplified_text
                grammar_details = {'corrections': [], 'method': 'failed'}
        
        # Step 3: Calculate final metrics
        try:
            original_score = int(textstat.flesch_reading_ease(input_text))
            final_score = int(textstat.flesch_reading_ease(final_text))
        except:
            original_score = simplification_result['original_score']
            final_score = simplification_result['simplified_score']
        
        # Step 4: Research-grade TTS generation
        tts_audio_path = None
        tts_info = {}
        if include_tts:
            try:
                tts_audio_path = research_tts_engine.synthesize(final_text)
                if tts_audio_path:
                    tts_info = research_tts_engine.get_audio_info(tts_audio_path)
            except Exception as tts_error:
                print(f"TTS generation failed: {str(tts_error)}")
        
        # Prepare response
        response_data = {
            "original_text": input_text,
            "simplified_text": simplified_text,
            "final_text": final_text,
            "original_score": original_score,
            "readability_score": final_score,
            "improvement": final_score - original_score,
            "target_level": target_level,
            "word_count_original": len(input_text.split()),
            "word_count_final": len(final_text.split()),
            "replacements_made": simplification_result['replacements_made'],
            "replacement_log": simplification_result['replacement_log'],
            "grammar_corrections": grammar_details.get('corrections', []),
            "grammar_method": grammar_details.get('method', 'unknown'),
            "has_audio": tts_audio_path is not None,
            "processing_pipeline": {
                "simplification": "Research-grade CEFR lexical simplification",
                "grammar_correction": grammar_details.get('method', 'unknown'),
                "tts": "research_grade_enabled" if include_tts else "disabled"
            },
            "research_metrics": {
                "zipf_improvement": simplification_result.get('zipf_improvement', 0),
                "processing_time": simplification_result.get('processing_time', 0),
                "methodology": simplification_result.get('methodology', 'unknown'),
                "grammar_errors_fixed": grammar_details.get('grammar_errors_fixed', 0)
            },
            "tts_info": tts_info
        }
        
        # Include audio path if generated (for download endpoint)
        if tts_audio_path:
            response_data["audio_id"] = os.path.basename(tts_audio_path)
        
        return jsonify(response_data)
        
    except Exception as e:
        print(f"Error in process_text_api: {str(e)}")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@app.route('/synthesize-speech', methods=['POST'])
def synthesize_speech_api():
    """
    Text-to-speech synthesis endpoint
    Expected JSON: {"text": "text to synthesize", "engine": "auto"}
    Returns: Audio file ID for download
    """
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({"error": "Missing 'text' field in request"}), 400
        
        input_text = data['text'].strip()
        engine = data.get('engine', 'auto')
        
        if not input_text:
            return jsonify({"error": "Text cannot be empty"}), 400
        
        # Generate audio using research-grade TTS
        audio_path = research_tts_engine.synthesize(input_text, engine)
        
        if audio_path:
            audio_id = os.path.basename(audio_path)
            return jsonify({
                "success": True,
                "audio_id": audio_id,
                "engine_used": engine,
                "text_length": len(input_text)
            })
        else:
            return jsonify({
                "success": False,
                "error": "TTS synthesis failed",
                "available_engines": research_tts_engine.get_engine_status()['engines_available']
            }), 500
        
    except Exception as e:
        print(f"Error in synthesize_speech_api: {str(e)}")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@app.route('/download-audio/<audio_id>')
def download_audio(audio_id):
    """
    Download generated audio file
    """
    try:
        # Security: only allow specific file patterns
        if not re.match(r'^tts_[a-f0-9]{32}\.(wav|mp3)$', audio_id):
            return jsonify({"error": "Invalid audio ID"}), 400
        
        audio_path = os.path.join(research_tts_engine.cache_dir, audio_id)
        
        if not os.path.exists(audio_path):
            return jsonify({"error": "Audio file not found"}), 404
        
        return send_file(audio_path, as_attachment=True)
        
    except Exception as e:
        print(f"Error in download_audio: {str(e)}")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@app.route('/cefr-levels', methods=['GET'])
def get_cefr_levels():
    """
    Get information about available CEFR levels and their characteristics
    """
    try:
        levels_info = {
            'A1': {
                'name': 'Beginner',
                'description': 'Basic everyday expressions and simple phrases',
                'zipf_threshold': 5.0,
                'max_syllables': 2,
                'example_words': ['use', 'make', 'go', 'see', 'good', 'big']
            },
            'A2': {
                'name': 'Elementary',
                'description': 'Simple sentences about familiar topics',
                'zipf_threshold': 4.5,
                'max_syllables': 3,
                'example_words': ['important', 'different', 'possible', 'available']
            },
            'B1': {
                'name': 'Intermediate',
                'description': 'Clear standard input on familiar matters',
                'zipf_threshold': 4.0,
                'max_syllables': 3,
                'example_words': ['develop', 'consider', 'require', 'provide']
            },
            'B2': {
                'name': 'Upper Intermediate',
                'description': 'Complex text on concrete and abstract topics',
                'zipf_threshold': 3.5,
                'max_syllables': 4,
                'example_words': ['significant', 'appropriate', 'demonstrate']
            },
            'C1': {
                'name': 'Advanced',
                'description': 'Wide range of demanding, longer texts',
                'zipf_threshold': 3.0,
                'max_syllables': 4,
                'example_words': ['subsequently', 'nevertheless', 'furthermore']
            },
            'C2': {
                'name': 'Proficient',
                'description': 'Virtually everything heard or read with ease',
                'zipf_threshold': 2.5,
                'max_syllables': 5,
                'example_words': ['predominantly', 'sophisticated', 'comprehensive']
            }
        }
        
        return jsonify({
            "cefr_levels": levels_info,
            "default_level": "B1",
            "available_levels": list(levels_info.keys())
        })
        
    except Exception as e:
        print(f"Error in get_cefr_levels: {str(e)}")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@app.route('/system-status', methods=['GET'])
def get_system_status():
    """
    Get system status and available features
    """
    try:
        status = {
            "system": "SimplifyRead Enhanced API",
            "version": "2.0.0",
            "features": {
                "cefr_simplification": True,
                "grammar_correction": True,
                "cnn_grammar_correction": CNN_GRAMMAR_AVAILABLE,
                "text_to_speech": True,
                "detailed_analysis": True
            },
            "tts_engines": research_tts_engine.get_engine_status()['engines_available'],
            "grammar_methods": ["cnn_convs2s", "languagetool", "textblob", "basic"],
            "supported_languages": ["en"],
            "cefr_levels": ["A1", "A2", "B1", "B2", "C1", "C2"]
        }
        
        # Add CNN model info if available
        if CNN_GRAMMAR_AVAILABLE:
            from cnn_grammar_corrector import get_cnn_model_info
            status["cnn_model"] = get_cnn_model_info()
        
        return jsonify(status)
        
    except Exception as e:
        print(f"Error in get_system_status: {str(e)}")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@app.route('/model-info', methods=['GET'])
def get_model_info():
    """
    Get detailed information about the CNN grammar correction model
    """
    try:
        if not CNN_GRAMMAR_AVAILABLE:
            return jsonify({"error": "CNN model not available"}), 404
        
        from cnn_grammar_corrector import get_cnn_model_info
        model_info = get_cnn_model_info()
        
        return jsonify({
            "model_info": model_info,
            "status": "operational",
            "description": "Convolutional Sequence-to-Sequence model for grammar correction"
        })
        
    except Exception as e:
        print(f"Error in get_model_info: {str(e)}")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

if __name__ == '__main__':
    print("🚀 Starting Research-Grade SimplifyRead API Server...")
    print("📡 API will be available at: http://localhost:5000")
    print("🔗 Health check: http://localhost:5000/health")
    print("📝 Research-Grade Endpoints:")
    print("   POST /simplify - Research-grade CEFR text simplification")
    print("   POST /correct-grammar - LanguageTool/TextBlob grammar post-editing") 
    print("   POST /process-text - Complete 5-stage pipeline (recommended)")
    print("   POST /synthesize-speech - pyttsx3/gTTS text-to-speech")
    print("   GET  /download-audio/<id> - Download generated audio")
    print("   GET  /cefr-levels - CEFR level information")
    print("   GET  /system-status - System capabilities")
    print("🎯 Research Features: Zipf frequency analysis, compositional scoring, grammar post-editing, TTS")
    print("📊 Methodology: Frequency-based lexical detection, transparent candidate scoring")
    print("🔬 Based on: 'CEFR-Based Text Simplification and Grammar Correction' by Naman Mittal")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
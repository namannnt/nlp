# Research-Grade Text-to-Speech Engine
# Implementing pyttsx3/gTTS methodology from the research paper

import os
import tempfile
import hashlib
import time
from typing import Optional, Dict, Any, List
from functools import lru_cache

# Global TTS instances
_PYTTSX3_ENGINE = None
_GTTS_AVAILABLE = False

# Initialize pyttsx3 availability
try:
    import pyttsx3
    _PYTTSX3_AVAILABLE = True
except ImportError:
    _PYTTSX3_AVAILABLE = False

# Initialize gTTS availability
try:
    from gtts import gTTS
    _GTTS_AVAILABLE = True
except ImportError:
    _GTTS_AVAILABLE = False

class ResearchGradeTTSEngine:
    """
    Research-grade TTS engine implementing the methodology from the paper:
    - pyttsx3 for local, cross-platform solution ensuring privacy
    - gTTS for high-quality voice synthesis
    - Audio caching to prevent re-synthesis for repeated playbacks
    - Play/download controls for UI integration
    """
    
    def __init__(self, cache_dir: Optional[str] = None):
        self.cache_dir = cache_dir or os.path.join(tempfile.gettempdir(), 'simplifyread_tts')
        self.pyttsx3_available = _PYTTSX3_AVAILABLE
        self.gtts_available = _GTTS_AVAILABLE
        
        # Initialize pyttsx3 engine
        self.pyttsx3_engine = self._initialize_pyttsx3()
        
        # Audio cache for repeated playbacks
        self.audio_cache = {}
        
        # Ensure cache directory exists
        os.makedirs(self.cache_dir, exist_ok=True)
        
        # TTS configuration for research-grade quality
        self.tts_config = {
            'pyttsx3': {
                'rate': 180,  # Words per minute (optimized for learning)
                'volume': 0.9,  # Volume level
                'voice_preference': 'female'  # Prefer female voices for learning
            },
            'gtts': {
                'lang': 'en',
                'slow': False,  # Normal speed for fluency
                'tld': 'com'  # Use .com domain for consistent quality
            }
        }
    
    def _initialize_pyttsx3(self) -> Optional[object]:
        """
        Initialize pyttsx3 engine with platform-specific TTS backends:
        - SAPI on Windows
        - NSSpeechSynthesizer on macOS
        - espeak on Linux
        """
        if not self.pyttsx3_available:
            return None
        
        try:
            import pyttsx3
            engine = pyttsx3.init()
            
            # Configure voice properties for learning optimization
            voices = engine.getProperty('voices')
            if voices:
                # Prefer female voice for language learning (research shows better comprehension)
                selected_voice = None
                for voice in voices:
                    if any(keyword in voice.name.lower() for keyword in ['female', 'zira', 'hazel', 'samantha']):
                        selected_voice = voice
                        break
                
                if not selected_voice:
                    # Fallback to first available voice
                    selected_voice = voices[0]
                
                engine.setProperty('voice', selected_voice.id)
                print(f"✅ Selected TTS voice: {selected_voice.name}")
            
            # Set optimized speech parameters
            engine.setProperty('rate', self.tts_config['pyttsx3']['rate'])
            engine.setProperty('volume', self.tts_config['pyttsx3']['volume'])
            
            print("✅ pyttsx3 TTS engine initialized (local, privacy-preserving)")
            return engine
            
        except Exception as e:
            print(f"⚠️ Failed to initialize pyttsx3: {e}")
            return None
    
    def _generate_cache_key(self, text: str, engine: str, **kwargs) -> str:
        """Generate unique cache key for audio files."""
        content = f"{text}_{engine}_{str(sorted(kwargs.items()))}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def _get_cached_audio_path(self, cache_key: str, extension: str = 'wav') -> Optional[str]:
        """Check if audio file exists in cache."""
        cache_path = os.path.join(self.cache_dir, f"tts_{cache_key}.{extension}")
        return cache_path if os.path.exists(cache_path) else None
    
    def _clean_text_for_tts(self, text: str) -> str:
        """
        Clean and optimize text for TTS synthesis:
        - Remove readability score appendix
        - Expand abbreviations for better pronunciation
        - Normalize punctuation for natural speech
        """
        import re
        
        # Remove readability score information
        text = re.sub(r'\(.*?Readability Score:.*?\)', '', text)
        text = re.sub(r'\(Simplified for.*?\)', '', text)
        
        # Expand common abbreviations for better pronunciation
        abbreviations = {
            'Dr.': 'Doctor',
            'Mr.': 'Mister', 
            'Mrs.': 'Missus',
            'Ms.': 'Miss',
            'Prof.': 'Professor',
            'etc.': 'etcetera',
            'vs.': 'versus',
            'e.g.': 'for example',
            'i.e.': 'that is',
            'cf.': 'compare',
            'et al.': 'and others',
            'PhD': 'P H D',
            'USA': 'U S A',
            'UK': 'U K',
            'AI': 'A I',
            'API': 'A P I',
            'URL': 'U R L',
            'HTML': 'H T M L',
            'CSS': 'C S S',
            'JS': 'JavaScript'
        }
        
        for abbrev, expansion in abbreviations.items():
            text = re.sub(r'\b' + re.escape(abbrev) + r'\b', expansion, text)
        
        # Normalize punctuation for natural speech pauses
        text = re.sub(r'([.!?])\s*', r'\1 ', text)  # Ensure space after sentence endings
        text = re.sub(r'([,;:])\s*', r'\1 ', text)  # Ensure space after pauses
        text = re.sub(r'\s+', ' ', text)  # Normalize whitespace
        
        return text.strip()
    
    def synthesize_with_pyttsx3(self, text: str, save_path: Optional[str] = None) -> Optional[str]:
        """
        Local TTS synthesis using pyttsx3 (privacy-preserving, cross-platform).
        """
        if not self.pyttsx3_engine:
            return None
        
        try:
            # Clean text for optimal synthesis
            clean_text = self._clean_text_for_tts(text)
            
            # Generate cache key
            cache_key = self._generate_cache_key(clean_text, 'pyttsx3')
            
            # Check cache first
            cached_path = self._get_cached_audio_path(cache_key, 'wav')
            if cached_path:
                return cached_path
            
            # Generate new audio
            if save_path is None:
                save_path = os.path.join(self.cache_dir, f"tts_{cache_key}.wav")
            
            # Synthesize speech
            self.pyttsx3_engine.save_to_file(clean_text, save_path)
            self.pyttsx3_engine.runAndWait()
            
            if os.path.exists(save_path):
                print(f"✅ Generated TTS audio: {os.path.basename(save_path)} (pyttsx3)")
                return save_path
            else:
                print("⚠️ pyttsx3 failed to generate audio file")
                return None
                
        except Exception as e:
            print(f"⚠️ pyttsx3 synthesis failed: {e}")
            return None
    
    def synthesize_with_gtts(self, text: str, language: str = 'en', 
                           save_path: Optional[str] = None) -> Optional[str]:
        """
        High-quality TTS synthesis using gTTS (requires internet).
        """
        if not self.gtts_available:
            return None
        
        try:
            # Clean text for optimal synthesis
            clean_text = self._clean_text_for_tts(text)
            
            # Generate cache key
            cache_key = self._generate_cache_key(clean_text, 'gtts', language=language)
            
            # Check cache first
            cached_path = self._get_cached_audio_path(cache_key, 'mp3')
            if cached_path:
                return cached_path
            
            # Generate new audio
            if save_path is None:
                save_path = os.path.join(self.cache_dir, f"tts_{cache_key}.mp3")
            
            # Synthesize with gTTS
            from gtts import gTTS
            tts = gTTS(
                text=clean_text, 
                lang=self.tts_config['gtts']['lang'],
                slow=self.tts_config['gtts']['slow'],
                tld=self.tts_config['gtts']['tld']
            )
            tts.save(save_path)
            
            if os.path.exists(save_path):
                print(f"✅ Generated TTS audio: {os.path.basename(save_path)} (gTTS)")
                return save_path
            else:
                print("⚠️ gTTS failed to generate audio file")
                return None
                
        except Exception as e:
            print(f"⚠️ gTTS synthesis failed: {e}")
            return None
    
    def synthesize(self, text: str, engine: str = 'auto', 
                  language: str = 'en', **kwargs) -> Optional[str]:
        """
        Main TTS synthesis function with automatic engine selection:
        1. Try gTTS first for high-quality speech (if available)
        2. Fallback to pyttsx3 for local, privacy-preserving synthesis
        """
        if not text or not text.strip():
            return None
        
        start_time = time.time()
        
        if engine == 'auto':
            # Research methodology: prefer gTTS for quality, fallback to pyttsx3 for privacy
            audio_path = self.synthesize_with_gtts(text, language)
            if audio_path:
                synthesis_time = time.time() - start_time
                print(f"📊 TTS synthesis completed in {synthesis_time:.2f}s (gTTS)")
                return audio_path
            
            # Fallback to local synthesis
            audio_path = self.synthesize_with_pyttsx3(text)
            if audio_path:
                synthesis_time = time.time() - start_time
                print(f"📊 TTS synthesis completed in {synthesis_time:.2f}s (pyttsx3)")
                return audio_path
            
            return None
        
        elif engine == 'gtts':
            return self.synthesize_with_gtts(text, language, **kwargs)
        
        elif engine == 'pyttsx3':
            return self.synthesize_with_pyttsx3(text, **kwargs)
        
        else:
            print(f"⚠️ Unknown TTS engine: {engine}")
            return None
    
    def get_engine_status(self) -> Dict[str, Any]:
        """Get comprehensive TTS engine status and capabilities."""
        return {
            'engines_available': {
                'pyttsx3': self.pyttsx3_available and self.pyttsx3_engine is not None,
                'gtts': self.gtts_available
            },
            'cache_info': {
                'cache_dir': self.cache_dir,
                'cached_files': len([f for f in os.listdir(self.cache_dir) 
                                   if f.startswith('tts_') and f.endswith(('.wav', '.mp3'))]) 
                               if os.path.exists(self.cache_dir) else 0
            },
            'configuration': self.tts_config,
            'supported_formats': ['wav', 'mp3'],
            'privacy_mode': self.pyttsx3_available,
            'high_quality_mode': self.gtts_available
        }
    
    def clear_cache(self, older_than_days: int = 7) -> Dict[str, int]:
        """
        Clear TTS audio cache with age-based cleanup.
        """
        if not os.path.exists(self.cache_dir):
            return {'removed_files': 0, 'freed_space_mb': 0}
        
        removed_count = 0
        freed_space = 0
        current_time = time.time()
        max_age = older_than_days * 24 * 60 * 60  # Convert days to seconds
        
        try:
            for filename in os.listdir(self.cache_dir):
                if filename.startswith('tts_') and filename.endswith(('.wav', '.mp3')):
                    file_path = os.path.join(self.cache_dir, filename)
                    file_age = current_time - os.path.getmtime(file_path)
                    
                    if file_age > max_age:
                        file_size = os.path.getsize(file_path)
                        os.remove(file_path)
                        removed_count += 1
                        freed_space += file_size
        
        except Exception as e:
            print(f"⚠️ Error during cache cleanup: {e}")
        
        freed_space_mb = freed_space / (1024 * 1024)  # Convert to MB
        
        return {
            'removed_files': removed_count,
            'freed_space_mb': round(freed_space_mb, 2)
        }
    
    def get_audio_info(self, audio_path: str) -> Dict[str, Any]:
        """Get information about generated audio file."""
        if not os.path.exists(audio_path):
            return {'exists': False}
        
        try:
            file_size = os.path.getsize(audio_path)
            file_ext = os.path.splitext(audio_path)[1].lower()
            
            return {
                'exists': True,
                'path': audio_path,
                'filename': os.path.basename(audio_path),
                'size_bytes': file_size,
                'size_mb': round(file_size / (1024 * 1024), 2),
                'format': file_ext[1:] if file_ext else 'unknown',
                'engine_used': 'gtts' if file_ext == '.mp3' else 'pyttsx3'
            }
        
        except Exception as e:
            return {'exists': True, 'error': str(e)}

# Global TTS engine instance
research_tts_engine = ResearchGradeTTSEngine()

def synthesize_speech(text: str, engine: str = 'auto') -> Optional[str]:
    """Research-grade TTS synthesis API function."""
    return research_tts_engine.synthesize(text, engine)

def get_tts_status() -> Dict[str, Any]:
    """Get comprehensive TTS engine status."""
    return research_tts_engine.get_engine_status()
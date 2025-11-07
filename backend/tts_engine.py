# Text-to-Speech Engine Module
# Implements TTS functionality with pyttsx3 and gTTS support

import os
import tempfile
import hashlib
from typing import Optional, Dict, Any
from functools import lru_cache

# Global TTS instances
_PYTTSX3_ENGINE = None
_GTTS_AVAILABLE = False

# Initialize availability flags
try:
    import pyttsx3
    _PYTTSX3_AVAILABLE = True
except ImportError:
    _PYTTSX3_AVAILABLE = False

try:
    from gtts import gTTS
    _GTTS_AVAILABLE = True
except ImportError:
    _GTTS_AVAILABLE = False

class TTSEngine:
    """
    Text-to-Speech engine with multiple backend support and audio caching.
    Supports both local (pyttsx3) and online (gTTS) synthesis.
    """
    
    def __init__(self, cache_dir: Optional[str] = None):
        self.cache_dir = cache_dir or tempfile.gettempdir()
        self.pyttsx3_available = _PYTTSX3_AVAILABLE
        self.gtts_available = _GTTS_AVAILABLE
        
        # Initialize pyttsx3 engine
        self.pyttsx3_engine = self._initialize_pyttsx3()
        
        # Audio cache for repeated playbacks
        self.audio_cache = {}
        
        # Ensure cache directory exists
        os.makedirs(self.cache_dir, exist_ok=True)
    
    def _initialize_pyttsx3(self) -> Optional[object]:
        """Initialize pyttsx3 engine with error handling."""
        if not self.pyttsx3_available:
            return None
        
        try:
            import pyttsx3
            engine = pyttsx3.init()
            
            # Configure voice properties
            voices = engine.getProperty('voices')
            if voices:
                # Prefer female voice if available
                for voice in voices:
                    if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                        engine.setProperty('voice', voice.id)
                        break
                else:
                    # Use first available voice
                    engine.setProperty('voice', voices[0].id)
            
            # Set speech rate and volume
            engine.setProperty('rate', 180)  # Words per minute
            engine.setProperty('volume', 0.9)  # Volume level (0.0 to 1.0)
            
            print("✅ pyttsx3 TTS engine initialized")
            return engine
            
        except Exception as e:
            print(f"⚠️ Failed to initialize pyttsx3: {e}")
            return None
    
    def _get_cache_key(self, text: str, engine: str, **kwargs) -> str:
        """Generate cache key for audio files."""
        content = f"{text}_{engine}_{str(sorted(kwargs.items()))}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def _get_cached_audio_path(self, cache_key: str) -> Optional[str]:
        """Check if audio file exists in cache."""
        cache_path = os.path.join(self.cache_dir, f"tts_{cache_key}.wav")
        return cache_path if os.path.exists(cache_path) else None
    
    def synthesize_with_pyttsx3(self, text: str, save_path: Optional[str] = None) -> Optional[str]:
        """
        Synthesize speech using pyttsx3 (local, cross-platform).
        
        Args:
            text: Text to synthesize
            save_path: Optional path to save audio file
        
        Returns:
            Path to generated audio file or None if failed
        """
        if not self.pyttsx3_engine:
            return None
        
        try:
            # Generate cache key
            cache_key = self._get_cache_key(text, 'pyttsx3')
            
            # Check cache first
            cached_path = self._get_cached_audio_path(cache_key)
            if cached_path:
                return cached_path
            
            # Generate new audio
            if save_path is None:
                save_path = os.path.join(self.cache_dir, f"tts_{cache_key}.wav")
            
            self.pyttsx3_engine.save_to_file(text, save_path)
            self.pyttsx3_engine.runAndWait()
            
            if os.path.exists(save_path):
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
        Synthesize speech using gTTS (online, high quality).
        
        Args:
            text: Text to synthesize
            language: Language code (default: 'en')
            save_path: Optional path to save audio file
        
        Returns:
            Path to generated audio file or None if failed
        """
        if not self.gtts_available:
            return None
        
        try:
            # Generate cache key
            cache_key = self._get_cache_key(text, 'gtts', language=language)
            
            # Check cache first
            cached_path = self._get_cached_audio_path(cache_key)
            if cached_path:
                return cached_path
            
            # Generate new audio
            if save_path is None:
                save_path = os.path.join(self.cache_dir, f"tts_{cache_key}.mp3")
            
            from gtts import gTTS
            tts = gTTS(text=text, lang=language, slow=False)
            tts.save(save_path)
            
            if os.path.exists(save_path):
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
        Main synthesis function with automatic engine selection.
        
        Args:
            text: Text to synthesize
            engine: 'auto', 'pyttsx3', 'gtts'
            language: Language code for gTTS
            **kwargs: Additional engine-specific parameters
        
        Returns:
            Path to generated audio file or None if failed
        """
        if not text or not text.strip():
            return None
        
        # Clean text for TTS
        clean_text = self._clean_text_for_tts(text)
        
        if engine == 'auto':
            # Try gTTS first for better quality, fallback to pyttsx3
            audio_path = self.synthesize_with_gtts(clean_text, language)
            if audio_path:
                return audio_path
            
            audio_path = self.synthesize_with_pyttsx3(clean_text)
            return audio_path
        
        elif engine == 'gtts':
            return self.synthesize_with_gtts(clean_text, language, **kwargs)
        
        elif engine == 'pyttsx3':
            return self.synthesize_with_pyttsx3(clean_text, **kwargs)
        
        else:
            print(f"⚠️ Unknown TTS engine: {engine}")
            return None
    
    def _clean_text_for_tts(self, text: str) -> str:
        """Clean text for better TTS pronunciation."""
        import re
        
        # Remove readability score appendix
        text = re.sub(r'\(Simplified for.*?\)', '', text)
        
        # Expand common abbreviations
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
        }
        
        for abbrev, expansion in abbreviations.items():
            text = text.replace(abbrev, expansion)
        
        # Clean up extra whitespace
        text = re.sub(r'\s+', ' ', text.strip())
        
        return text
    
    def get_available_engines(self) -> Dict[str, bool]:
        """Get availability status of TTS engines."""
        return {
            'pyttsx3': self.pyttsx3_available and self.pyttsx3_engine is not None,
            'gtts': self.gtts_available
        }
    
    def clear_cache(self) -> int:
        """Clear TTS audio cache and return number of files removed."""
        removed_count = 0
        
        try:
            for filename in os.listdir(self.cache_dir):
                if filename.startswith('tts_') and filename.endswith(('.wav', '.mp3')):
                    file_path = os.path.join(self.cache_dir, filename)
                    os.remove(file_path)
                    removed_count += 1
        except Exception as e:
            print(f"⚠️ Error clearing TTS cache: {e}")
        
        return removed_count

# Global TTS engine instance
tts_engine = TTSEngine()

def synthesize_speech(text: str, engine: str = 'auto') -> Optional[str]:
    """
    Simple API function for text-to-speech synthesis.
    
    Args:
        text: Text to convert to speech
        engine: TTS engine to use ('auto', 'pyttsx3', 'gtts')
    
    Returns:
        Path to generated audio file or None if failed
    """
    return tts_engine.synthesize(text, engine)

def get_tts_status() -> Dict[str, Any]:
    """Get TTS engine availability and status."""
    return {
        'available_engines': tts_engine.get_available_engines(),
        'cache_dir': tts_engine.cache_dir,
        'pyttsx3_available': tts_engine.pyttsx3_available,
        'gtts_available': tts_engine.gtts_available
    }
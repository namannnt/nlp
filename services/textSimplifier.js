// Text simplification service - Connected to Python backend
// This connects to your existing Python simplify.py implementation

// Configuration
// Using computer's IP address for physical device testing
const API_BASE_URL = 'http://192.168.1.9:5000';

/**
 * Complete enhanced text processing using CEFR-based simplification
 * This calls the enhanced Python backend with full pipeline
 */
export const processText = async (text, options = {}) => {
  try {
    const {
      targetLevel = 'B1',
      includeTts = false,
      conservativeGrammar = true
    } = options;

    const response = await fetch(`${API_BASE_URL}/process-text`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ 
        text,
        target_level: targetLevel,
        include_tts: includeTts,
        conservative_grammar: conservativeGrammar
      }),
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.error || `HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    return {
      originalText: data.original_text,
      simplifiedText: data.simplified_text,
      finalText: data.final_text,
      originalScore: data.original_score,
      readabilityScore: data.readability_score,
      improvement: data.improvement,
      targetLevel: data.target_level,
      wordCountOriginal: data.word_count_original,
      wordCountFinal: data.word_count_final,
      replacementsMade: data.replacements_made,
      replacementLog: data.replacement_log,
      grammarCorrections: data.grammar_corrections,
      grammarMethod: data.grammar_method,
      hasAudio: data.has_audio,
      audioId: data.audio_id,
      processingPipeline: data.processing_pipeline
    };
  } catch (error) {
    console.error('Error processing text:', error);
    
    // Fallback to local processing if backend is unavailable
    if (error.message.includes('Network request failed') || error.message.includes('fetch')) {
      console.warn('Backend unavailable, using fallback processing...');
      return await fallbackProcessing(text);
    }
    
    throw error;
  }
};

/**
 * CEFR-based text simplification only (without grammar correction)
 */
export const simplifyText = async (text, targetLevel = 'B1', preserveMeaning = true) => {
  try {
    const response = await fetch(`${API_BASE_URL}/simplify`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ 
        text,
        target_level: targetLevel,
        preserve_meaning: preserveMeaning
      }),
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.error || `HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    return {
      text: data.simplified_text,
      score: data.readability_score,
      originalScore: data.original_score,
      improvement: data.improvement,
      targetLevel: data.target_level,
      replacementsMade: data.replacements_made,
      replacementLog: data.replacement_log,
      wordCountOriginal: data.word_count_original,
      wordCountSimplified: data.word_count_simplified
    };
  } catch (error) {
    console.error('Error simplifying text:', error);
    
    // Fallback to local processing if backend is unavailable
    if (error.message.includes('Network request failed') || error.message.includes('fetch')) {
      console.warn('Backend unavailable, using fallback simplification...');
      return await fallbackSimplification(text);
    }
    
    throw error;
  }
};

/**
 * Get available CEFR levels and their information
 */
export const getCEFRLevels = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/cefr-levels`, {
      method: 'GET',
    });
    
    if (response.ok) {
      const data = await response.json();
      return data;
    }
    
    throw new Error('Failed to fetch CEFR levels');
  } catch (error) {
    console.error('Error fetching CEFR levels:', error);
    // Return default levels as fallback
    return {
      cefr_levels: {
        'A1': { name: 'Beginner', description: 'Basic everyday expressions' },
        'A2': { name: 'Elementary', description: 'Simple sentences about familiar topics' },
        'B1': { name: 'Intermediate', description: 'Clear standard input on familiar matters' },
        'B2': { name: 'Upper Intermediate', description: 'Complex text on concrete and abstract topics' },
        'C1': { name: 'Advanced', description: 'Wide range of demanding, longer texts' },
        'C2': { name: 'Proficient', description: 'Virtually everything heard or read with ease' }
      },
      default_level: 'B1',
      available_levels: ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']
    };
  }
};

/**
 * Synthesize speech from text
 */
export const synthesizeSpeech = async (text, engine = 'auto') => {
  try {
    const response = await fetch(`${API_BASE_URL}/synthesize-speech`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ text, engine }),
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.error || `HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error synthesizing speech:', error);
    throw error;
  }
};

/**
 * Get audio download URL
 */
export const getAudioDownloadUrl = (audioId) => {
  return `${API_BASE_URL}/download-audio/${audioId}`;
};

/**
 * Get system status and capabilities
 */
export const getSystemStatus = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/system-status`, {
      method: 'GET',
    });
    
    if (response.ok) {
      const data = await response.json();
      return data;
    }
    
    throw new Error('Failed to fetch system status');
  } catch (error) {
    console.error('Error fetching system status:', error);
    return {
      system: "SimplifyRead",
      features: {
        cefr_simplification: false,
        grammar_correction: false,
        text_to_speech: false
      }
    };
  }
};

/**
 * Check if the backend server is running
 */
export const checkServerHealth = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/health`, {
      method: 'GET',
      timeout: 5000,
    });
    
    if (response.ok) {
      const data = await response.json();
      return { healthy: true, message: data.message };
    }
    
    return { healthy: false, message: 'Server responded with error' };
  } catch (error) {
    return { healthy: false, message: error.message };
  }
};

// Fallback processing for when backend is unavailable
const SIMPLE_REPLACEMENTS = {
  'utilize': 'use',
  'demonstrate': 'show',
  'facilitate': 'help',
  'implement': 'do',
  'subsequently': 'then',
  'approximately': 'about',
  'consequently': 'so',
  'furthermore': 'also',
  'nevertheless': 'but',
  'therefore': 'so',
  'however': 'but',
  'additionally': 'also',
  'specifically': 'exactly',
  'particularly': 'especially',
  'significantly': 'much',
  'immediately': 'right away',
  'extremely': 'very',
  'absolutely': 'completely',
  'definitely': 'surely',
  'obviously': 'clearly',
  'essentially': 'basically',
};

const calculateReadabilityScore = (text) => {
  const sentences = text.split(/[.!?]+/).filter(s => s.trim().length > 0);
  const words = text.split(/\s+/).filter(w => w.length > 0);
  
  if (sentences.length === 0 || words.length === 0) return 0;
  
  const avgWordsPerSentence = words.length / sentences.length;
  const avgSyllablesPerWord = words.reduce((total, word) => {
    return total + countSyllables(word);
  }, 0) / words.length;

  const score = 206.835 - (1.015 * avgWordsPerSentence) - (84.6 * avgSyllablesPerWord);
  return Math.max(0, Math.min(100, Math.round(score)));
};

const countSyllables = (word) => {
  word = word.toLowerCase();
  if (word.length <= 3) return 1;
  
  word = word.replace(/(?:[^laeiouy]es|ed|[^laeiouy]e)$/, '');
  word = word.replace(/^y/, '');
  const matches = word.match(/[aeiouy]{1,2}/g);
  return matches ? matches.length : 1;
};

const fallbackSimplification = async (text) => {
  await new Promise(resolve => setTimeout(resolve, 1000));
  
  let simplified = text;
  Object.entries(SIMPLE_REPLACEMENTS).forEach(([complex, simple]) => {
    const regex = new RegExp(`\\b${complex}\\b`, 'gi');
    simplified = simplified.replace(regex, simple);
  });
  
  const score = calculateReadabilityScore(simplified);
  const originalScore = calculateReadabilityScore(text);
  
  return {
    text: simplified,
    score: score,
    originalScore: originalScore,
    improvement: score - originalScore,
  };
};

const fallbackProcessing = async (text) => {
  const simplified = await fallbackSimplification(text);
  
  return {
    originalText: text,
    simplifiedText: simplified.text,
    finalText: simplified.text,
    originalScore: simplified.originalScore,
    readabilityScore: simplified.score,
    improvement: simplified.improvement,
    wordCountOriginal: text.split(/\s+/).length,
    wordCountFinal: simplified.text.split(/\s+/).length,
  };
};
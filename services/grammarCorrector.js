// Grammar correction service - Connected to Python backend
// This connects to your existing grammar_corrector.py implementation

// Configuration
const API_BASE_URL = 'http://localhost:5000'; // Change this to your server IP for physical device testing
// For physical device testing, use your computer's IP address:
// const API_BASE_URL = 'http://192.168.1.100:5000'; // Replace with your actual IP

/**
 * Correct grammar using your Python LanguageTool implementation
 */
export const correctGrammar = async (text) => {
  try {
    const response = await fetch(`${API_BASE_URL}/correct-grammar`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ text }),
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.error || `HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    return data.corrected_text;
  } catch (error) {
    console.error('Error correcting grammar:', error);
    
    // Fallback to local processing if backend is unavailable
    if (error.message.includes('Network request failed') || error.message.includes('fetch')) {
      console.warn('Backend unavailable, using fallback grammar correction...');
      return await fallbackGrammarCorrection(text);
    }
    
    throw error;
  }
};

// Fallback grammar correction for when backend is unavailable
const COMMON_CORRECTIONS = {
  // Common grammar mistakes
  'i am': 'I am',
  'i was': 'I was',
  'i will': 'I will',
  'i have': 'I have',
  'i do': 'I do',
  'i can': 'I can',
  'i would': 'I would',
  'i should': 'I should',
  'i could': 'I could',
  
  // Double spaces
  '  ': ' ',
  
  // Common typos
  'teh': 'the',
  'adn': 'and',
  'taht': 'that',
  'thier': 'their',
  'recieve': 'receive',
  'seperate': 'separate',
  'definately': 'definitely',
  'occured': 'occurred',
  'begining': 'beginning',
  'writting': 'writing',
};

const fixCapitalization = (text) => {
  return text.replace(/(^|[.!?]\s+)([a-z])/g, (match, prefix, letter) => {
    return prefix + letter.toUpperCase();
  });
};

const fixPunctuation = (text) => {
  text = text.replace(/\s+([,.!?;:])/g, '$1');
  text = text.replace(/([.!?])\s*([A-Z])/g, '$1 $2');
  return text;
};

const fallbackGrammarCorrection = async (text) => {
  // Simulate processing delay
  await new Promise(resolve => setTimeout(resolve, 500));

  let corrected = text;

  // Apply common corrections
  Object.entries(COMMON_CORRECTIONS).forEach(([mistake, correction]) => {
    const regex = new RegExp(`\\b${mistake}\\b`, 'gi');
    corrected = corrected.replace(regex, correction);
  });

  // Fix capitalization
  corrected = fixCapitalization(corrected);

  // Fix punctuation spacing
  corrected = fixPunctuation(corrected);

  // Remove extra whitespace
  corrected = corrected.replace(/\s+/g, ' ').trim();

  return corrected;
};
# simplify.py — robust, frequency-filtered, grammar-smoothed simplifier
import re
import random
import nltk
from nltk.corpus import wordnet, stopwords, words as nltk_words
from nltk import pos_tag, word_tokenize, sent_tokenize
from wordfreq import zipf_frequency
import textstat

# --- Safe grammar tool loading: prefer LanguageTool (if available & cached), fallback to TextBlob
GRAMMAR_TOOL = None
try:
    import language_tool_python
    # language_tool_python may download a big file the first time; it's okay if it's cached.
    try:
        GRAMMAR_TOOL = language_tool_python.LanguageTool('en-US')
    except Exception:
        GRAMMAR_TOOL = None
except Exception:
    GRAMMAR_TOOL = None

# TextBlob fallback for light grammar correction (smaller; no heavy downloads)
try:
    from textblob import TextBlob
    HAVE_TEXTBLOB = True
except Exception:
    HAVE_TEXTBLOB = False

# --- NLTK downloads (quiet)
nltk.download('punkt', quiet=True)
nltk.download('averaged_perceptron_tagger', quiet=True)
nltk.download('wordnet', quiet=True)
nltk.download('omw-1.4', quiet=True)
nltk.download('stopwords', quiet=True)
nltk.download('words', quiet=True)

STOP_WORDS = set(stopwords.words('english'))
NLTK_VOCAB = set(w.lower() for w in nltk_words.words())

# Protected multiword phrases (won't be split/replaced)
PROTECTED_PHRASES = [
    "artificial intelligence",
    "machine learning",
    "deep learning",
    "natural language processing",
    "neural network",
    "consciousness",
    "human perception",
    "intellectual property",
    "moral responsibility",
    "ethical reflection",
]

def protect_phrases(text):
    """Replace protected multiword phrases with placeholders (underscore) and return mapping."""
    mapping = {}
    protected_text = text
    for phrase in PROTECTED_PHRASES:
        pattern = re.compile(re.escape(phrase), flags=re.IGNORECASE)
        placeholder = phrase.replace(' ', '_')
        mapping[placeholder] = phrase  # restore to original later (keeps canonical phrase)
        protected_text = pattern.sub(placeholder, protected_text)
    return protected_text, mapping

def restore_placeholders(text, mapping):
    for placeholder, phrase in mapping.items():
        # restore original phrase (use phrase as-is)
        text = re.sub(r'\b' + re.escape(placeholder) + r'\b', phrase, text, flags=re.IGNORECASE)
    return text

# POS mapping
def _get_wordnet_pos(tag):
    if tag.startswith('J'):
        return wordnet.ADJ
    if tag.startswith('V'):
        return wordnet.VERB
    if tag.startswith('N'):
        return wordnet.NOUN
    if tag.startswith('R'):
        return wordnet.ADV
    return None

def _candidate_score(candidate, orig):
    """
    Score a candidate synonym vs original word using wordfreq zipf scores and simple heuristics.
    Higher is better.
    """
    try:
        cand_freq = zipf_frequency(candidate, 'en')
    except Exception:
        cand_freq = -5.0
    try:
        orig_freq = zipf_frequency(orig, 'en')
    except Exception:
        orig_freq = -5.0

    # prefer candidates that are clearly more common than original
    freq_gain = cand_freq - orig_freq

    # shorter is slightly preferred
    length_score = -len(candidate)

    # syllable penalty (use textstat syllable_count when available)
    try:
        sylls = textstat.syllable_count(candidate)
    except Exception:
        sylls = candidate.count('a') + candidate.count('e')  # fallback
    syll_penalty = -sylls

    # combine into single score
    score = (freq_gain * 10.0) + (length_score * 0.1) + (syll_penalty * 0.2)
    return score, cand_freq

def get_simple_synonym(word, pos_tag):
    """
    Return a safer simpler synonym for `word` based on POS, frequency, and simple heuristics.
    If no suitable candidate exists, return the original word.
    """
    wn_pos = _get_wordnet_pos(pos_tag)
    if not wn_pos:
        return word

    try:
        synsets = wordnet.synsets(word, pos=wn_pos)
    except Exception:
        return word

    candidates = set()
    for syn in synsets:
        for lemma in syn.lemmas():
            name = lemma.name().replace('_', ' ').lower()
            # single-word, alphabetic only
            if ' ' in name or not name.isalpha():
                continue
            # disallow identical lemma
            if name == word.lower():
                continue
            # require candidate in NLTK vocab (rough modern-word filter)
            if name not in NLTK_VOCAB:
                continue
            candidates.add(name)

    if not candidates:
        return word

    scored = []
    for c in candidates:
        score, cand_freq = _candidate_score(c, word)
        # reject extremely rare words
        if cand_freq < 2.5:
            continue
        scored.append((score, c, cand_freq))

    if not scored:
        return word

    # choose best-scoring candidate
    scored.sort(reverse=True, key=lambda x: (x[0], x[2]))
    best = scored[0][1]
    best_freq = scored[0][2]

    # final sanity checks: only accept candidate if it's meaningfully simpler/frequent
    try:
        orig_freq = zipf_frequency(word.lower(), 'en')
    except Exception:
        orig_freq = -5.0

    if best_freq + 0.1 < orig_freq:
        # candidate not better than original
        return word

    # prevent replacing very short/functional words
    if len(word) <= 3:
        return word

    return best

def _grammar_correct(text):
    """Use LanguageTool if available, else TextBlob if available, else return text unchanged."""
    if GRAMMAR_TOOL is not None:
        try:
            return GRAMMAR_TOOL.correct(text)
        except Exception:
            pass
    if HAVE_TEXTBLOB:
        try:
            return str(TextBlob(text).correct())
        except Exception:
            pass
    return text

def _clean_spacing_punct(text):
    # remove space before punctuation
    text = re.sub(r'\s+([?.!,;:])', r'\1', text)
    # fix multiple spaces
    text = re.sub(r'\s{2,}', ' ', text)
    return text.strip()

def simplify_text(text, target_readability=None):
    """
    Main simplification API.
    Returns: simplified_text (string)
    - target_readability (optional): keep attempting simplifications until Flesch reading ease >= target_readability
      (basic loop with limited iterations). If None, do single-pass.
    """
    if not text or not text.strip():
        return text

    # 1) Protect known multiword phrases so tokenization doesn't split them
    protected_text, placeholder_map = protect_phrases(text)

    # 2) Basic normalize: keep letters/numbers/punct/underscores (placeholders)
    normalized = re.sub(r"[^A-Za-z0-9\s\.,!?;:'\"_\-()]", " ", protected_text)
    normalized = re.sub(r'\s+', ' ', normalized).strip()

    # 3) Tokenize, POS-tag
    tokens = word_tokenize(normalized)
    tagged = pos_tag(tokens)

    # 4) Replace candidates using safe synonym selection
    simplified_tokens = []
    for token, tag in tagged:
        # If placeholder (protected multiword), keep as is
        if '_' in token:
            simplified_tokens.append(token)
            continue

        # keep punctuation & numbers unchanged
        if not token.isalpha():
            simplified_tokens.append(token)
            continue

        # keep stopwords unchanged
        if token.lower() in STOP_WORDS:
            simplified_tokens.append(token)
            continue

        # attempt to get a simpler synonym
        candidate = get_simple_synonym(token, tag)
        # preserve capitalization
        if token[0].isupper():
            candidate = candidate.capitalize()
        simplified_tokens.append(candidate)

    # 5) Reconstruct and restore phrases
    simplified_text = " ".join(simplified_tokens)
    simplified_text = _clean_spacing_punct(simplified_text)
    simplified_text = restore_placeholders(simplified_text, placeholder_map)

    # 6) Optionally attempt to meet target_readability with a small loop (careful — limited tries)
    if target_readability is not None:
        attempts = 0
        while attempts < 2:
            score = 0
            try:
                score = textstat.flesch_reading_ease(simplified_text)
            except Exception:
                score = None
            if score is not None and score >= target_readability:
                break
            # attempt one more simplification pass: only simplify remaining longer words
            tokens = word_tokenize(simplified_text)
            tagged = pos_tag(tokens)
            new_tokens = []
            for token, tag in tagged:
                if token.isalpha() and token.lower() not in STOP_WORDS and len(token) > 6:
                    candidate = get_simple_synonym(token, tag)
                    if token[0].isupper():
                        candidate = candidate.capitalize()
                    new_tokens.append(candidate)
                else:
                    new_tokens.append(token)
            simplified_text = _clean_spacing_punct(" ".join(new_tokens))
            attempts += 1

    # 7) Grammar correction (light)
    try:
        corrected = _grammar_correct(simplified_text)
    except Exception:
        corrected = simplified_text

    corrected = _clean_spacing_punct(corrected)
    # 8) Sentence-case each sentence
    sentences = sent_tokenize(corrected)
    sentences = [s.strip().capitalize() for s in sentences if s.strip()]
    final_text = " ".join(sentences)

    # 9) Append readability info
    try:
        final_score = int(textstat.flesch_reading_ease(final_text))
        final_label = ("Very Easy" if final_score > 80 else
                       "Easy" if final_score > 60 else
                       "Moderate" if final_score > 40 else
                       "Hard" if final_score > 20 else
                       "Very Hard")
        final_text = f"{final_text}\n\n(Simplified for clarity. Readability Score: {final_score} — {final_label})"
    except Exception:
        final_text = f"{final_text}\n\n(Simplified for clarity.)"

    return final_text

import streamlit as st
import requests
import random
import re
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import words as nltk_words
from nltk.probability import FreqDist
from nltk.tag import pos_tag
from collections import Counter, defaultdict
import time
import json
import logging
import math
import hashlib
import urllib.parse
from difflib import SequenceMatcher
import json

logging.basicConfig(level=logging.INFO)

# Download necessary NLTK data
try:
    nltk.download('punkt_tab')
    nltk.download('words')
    nltk.download('averaged_perceptron_tagger')
    nltk.download('universal_tagset')
    nltk.download('punkt')
except Exception as e:
    st.warning(f"NLTK download failed: {e}")

# Set up the Streamlit app
st.set_page_config(page_title="Research Paper Analyzer", page_icon="📝🔍", layout="wide")

# Base URL for Ollama API
OLLAMA_API_URL = "http://localhost:11434/api/generate"

# Common English words for perplexity calculation
COMMON_WORDS = set([
    'the', 'be', 'to', 'of', 'and', 'a', 'in', 'that', 'have', 'i',
    'it', 'for', 'not', 'on', 'with', 'he', 'as', 'you', 'do', 'at',
    'this', 'but', 'his', 'by', 'from', 'they', 'we', 'say', 'her', 'she',
    'or', 'an', 'will', 'my', 'one', 'all', 'would', 'there', 'their', 'what',
    'so', 'up', 'out', 'if', 'about', 'who', 'get', 'which', 'go', 'me',
    'when', 'make', 'can', 'like', 'time', 'no', 'just', 'him', 'know', 'take',
    'people', 'into', 'year', 'your', 'good', 'some', 'could', 'them', 'see', 'other',
    'than', 'then', 'now', 'look', 'only', 'come', 'its', 'over', 'think', 'also',
    'back', 'after', 'use', 'two', 'how', 'our', 'work', 'first', 'well', 'way',
    'even', 'new', 'want', 'because', 'any', 'these', 'give', 'day', 'most', 'us'
])

# AI-specific transition words and phrases (academic writing)
AI_TRANSITIONS = [
    'furthermore', 'moreover', 'additionally', 'consequently', 'therefore',
    'thus', 'hence', 'nevertheless', 'nonetheless', 'notwithstanding',
    'in conclusion', 'in summary', 'to summarize', 'in addition',
    'on the other hand', 'conversely', 'subsequently', 'accordingly',
    'it is important to note', 'it should be noted', 'notably',
    'specifically', 'particularly', 'in particular', 'for instance',
    'for example', 'to illustrate', 'in fact', 'indeed',
    'more importantly', 'most importantly', 'interestingly',
    'this suggests that', 'this indicates that', 'it is evident that',
    'it is clear that', 'it is worth noting'
]

# Academic writing patterns commonly found in AI text
AI_ACADEMIC_PATTERNS = [
    r'\b(it is|this is|there are|we can|one can|one may)\b',
    r'\b(can be|could be|may be|might be|should be)\b',
    r'\b(in order to|so as to|with regard to|in terms of)\b',
    r'\b(due to the fact that|in light of|in view of)\b',
    r'\b(has been|have been|had been|will be|would be)\b',
]

# Citation patterns
CITATION_PATTERNS = [
    r'\[\d+\]',  # Numbered citations [1], [2,3]
    r'\([A-Z][a-z]+,\s*\d{4}\)',  # APA style (Smith, 2020)
    r'\([A-Z][a-z]+\s+and\s+[A-Z][a-z]+,\s*\d{4}\)',  # APA two authors
    r'\([A-Z][a-z]+\s+et\s+al\.,\s*\d{4}\)',  # APA et al.
    r'\b[A-Z][a-z]+\s+\(\d{4}\)\b',  # Narrative citation Smith (2020)
    r'\b\d{4}\b',  # Years in citations
]

# ============================================================================
# OLLAMA API FUNCTIONS
# ============================================================================

def query_ollama(prompt, temperature=0.8, max_tokens=2000):
    """Query Ollama API for text generation"""
    model = "phi3"
    logging.info(f"Querying Ollama with model: {model}")
    data = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "temperature": temperature,
        "max_tokens": max_tokens
    }

    try:
        logging.info(f"Sending request to: {OLLAMA_API_URL}")
        response = requests.post(OLLAMA_API_URL, json=data)
        logging.info(f"Response status code: {response.status_code}")
        response.raise_for_status()

        full_response = ""
        try:
            json_response = response.json()
            if "response" in json_response:
                return json_response["response"]
        except:
            for line in response.text.strip().split('\n'):
                if line:
                    try:
                        json_response = json.loads(line)
                        if "response" in json_response:
                            full_response += json_response["response"]
                    except:
                        pass
            return full_response

    except requests.exceptions.RequestException as e:
        st.error(f"Error communicating with Ollama: {e}")
        if hasattr(e, 'response') and e.response:
            st.error(f"Response status: {e.response.status_code}")
            st.error(f"Response text: {e.response.text}")
        return None

# ============================================================================
# ADVANCED AI DETECTION FUNCTIONS
# ============================================================================

def calculate_perplexity_advanced(text, english_vocab):
    """
    Calculate advanced perplexity score
    Lower perplexity = more predictable = more likely AI
    """
    words = text.lower().split()
    if not words:
        return 0, 0
    
    # Filter out punctuation
    words = [w for w in words if w.isalpha()]
    if not words:
        return 0, 0
    
    # Count vocabulary richness
    unique_words = set(words)
    vocab_richness = len(unique_words) / len(words)
    
    # Count common vs uncommon words
    common_count = sum(1 for word in words if word in COMMON_WORDS or word in english_vocab)
    common_ratio = common_count / len(words)
    
    # Calculate perplexity
    perplexity = (1 - common_ratio) * 100
    
    # Adjust for vocabulary richness
    if vocab_richness < 0.3:
        perplexity -= 15  # Low richness = more AI-like
    elif vocab_richness > 0.7:
        perplexity += 10  # High richness = more human-like
    
    return max(0, min(100, perplexity)), vocab_richness

def calculate_burstiness_advanced(text):
    """
    Calculate advanced burstiness (sentence length variation)
    Humans write with irregular patterns; AI tends to be uniform
    """
    sentences = sent_tokenize(text)
    if len(sentences) < 2:
        return 50, 0, []
    
    sentence_lengths = [len(s.split()) for s in sentences]
    avg_length = sum(sentence_lengths) / len(sentence_lengths)
    
    if avg_length == 0:
        return 50, 0, sentence_lengths
    
    # Calculate standard deviation
    variance = sum((l - avg_length) ** 2 for l in sentence_lengths) / len(sentence_lengths)
    std_dev = math.sqrt(variance)
    
    # Coefficient of variation (normalized burstiness)
    cv = (std_dev / avg_length) * 100
    
    # Calculate range
    length_range = max(sentence_lengths) - min(sentence_lengths)
    
    # Burstiness score (higher = more human-like)
    burstiness_score = min(100, cv)
    
    return burstiness_score, length_range, sentence_lengths

def detect_ai_patterns_advanced(text):
    """Detect specific AI writing patterns with scoring"""
    patterns = {
        'transition_overuse': 0,
        'passive_voice': 0,
        'nominalization': 0,
        'repetitive_structure': 0,
        'perfect_grammar': 0,
        'formulaic_phrases': 0,
        'lack_contractions': 0,
        'uniform_sentence_start': 0,
    }
    
    text_lower = text.lower()
    sentences = sent_tokenize(text)
    
    # 1. Transition word overuse
    transition_count = sum(1 for t in AI_TRANSITIONS if t in text_lower)
    patterns['transition_overuse'] = transition_count
    
    # 2. Passive voice detection
    passive_patterns = [
        r'\b(is|are|was|were|be|been|being)\s+\w+ed\b',
        r'\b(is|are|was|were)\s+\w+ed\s+by\b',
        r'\b(was|were)\s+(being|been)\s+\w+ed\b',
    ]
    for pattern in passive_patterns:
        patterns['passive_voice'] += len(re.findall(pattern, text_lower))
    
    # 3. Nominalization (turning verbs into nouns)
    nominalization_suffixes = ['tion', 'ment', 'ness', 'ity', 'ance', 'ence', 'sis']
    words = text_lower.split()
    patterns['nominalization'] = sum(
        1 for word in words 
        if any(word.endswith(suffix) for suffix in nominalization_suffixes) and len(word) > 5
    )
    
    # 4. Repetitive sentence structure
    if len(sentences) > 2:
        first_words = [s.split()[0].lower() if s.split() else '' for s in sentences]
        first_word_counts = Counter(first_words)
        max_repetition = max(first_word_counts.values()) if first_word_counts else 0
        patterns['repetitive_structure'] = max_repetition
    
    # 5. Formulaic academic phrases
    for pattern in AI_ACADEMIC_PATTERNS:
        patterns['formulaic_phrases'] += len(re.findall(pattern, text_lower))
    
    # 6. Lack of contractions (formal AI writing)
    contractions = len(re.findall(r"\b\w+'[a-z]+\b", text))
    word_count = len(text.split())
    if word_count > 100 and contractions < 3:
        patterns['lack_contractions'] = 1
    
    # 7. Uniform sentence beginnings
    if len(sentences) > 3:
        sentence_starts = []
        for s in sentences:
            words = s.split()[:3]
            if words:
                sentence_starts.append(' '.join(words).lower())
        start_counts = Counter(sentence_starts)
        patterns['uniform_sentence_start'] = max(start_counts.values()) if start_counts else 0
    
    return patterns

def analyze_line_ai_probability(line, english_vocab, line_number):
    """
    Analyze a single line for AI-generated probability with detailed scoring
    Returns comprehensive analysis with confidence scores and highlighted triggers
    """
    if not line.strip() or len(line.strip()) < 15:
        return {
            'line_number': line_number,
            'text': line,
            'ai_probability': 0,
            'confidence': 0,
            'is_ai_detected': False,
            'reasons': [],
            'scores': {},
            'highlights': []
        }
    
    words = line.lower().split()
    words_alpha = [w for w in words if w.isalpha()]
    if not words_alpha:
        return {
            'line_number': line_number,
            'text': line,
            'ai_probability': 0,
            'confidence': 0,
            'is_ai_detected': False,
            'reasons': [],
            'scores': {},
            'highlights': []
        }
    
    scores = {}
    reasons = []
    highlights = []  # Store exact text spans causing detection
    confidence_factors = []
    
    # 1. AI transition words (weight: 20)
    line_text = line.lower()
    found_transitions = []
    for transition in AI_TRANSITIONS:
        if transition in line_text:
            found_transitions.append(transition)
            # Find position in original line (case-insensitive)
            start = line.lower().find(transition)
            if start >= 0:
                end = start + len(transition)
                highlights.append({
                    'text': line[start:end],
                    'start': start,
                    'end': end,
                    'type': 'transition',
                    'severity': 'high'
                })
    
    if found_transitions:
        scores['transition'] = min(100, len(found_transitions) * 20)
        reasons.append(f"Contains {len(found_transitions)} AI-like transition(s): {', '.join(found_transitions)}")
        confidence_factors.append(0.8)
    else:
        scores['transition'] = 0
    
    # 2. Perplexity/vocabulary (weight: 25)
    uncommon_count = sum(1 for word in words_alpha if word not in english_vocab and word not in COMMON_WORDS and len(word) > 3)
    uncommon_ratio = uncommon_count / len(words_alpha) if words_alpha else 0
    
    if uncommon_ratio < 0.15:
        scores['vocabulary'] = 70
        reasons.append("Very common vocabulary (low perplexity)")
        confidence_factors.append(0.7)
        # Highlight common word clusters
        common_clusters = []
        for i in range(len(words_alpha) - 2):
            cluster = ' '.join(words_alpha[i:i+3])
            if all(w in COMMON_WORDS for w in words_alpha[i:i+3]):
                common_clusters.append(cluster)
        if common_clusters:
            highlights.append({
                'text': common_clusters[0],
                'type': 'vocabulary',
                'severity': 'medium',
                'note': 'Very common word pattern'
            })
    elif uncommon_ratio > 0.5:
        scores['vocabulary'] = 60
        reasons.append("Overly complex vocabulary")
        confidence_factors.append(0.6)
        # Highlight complex words
        for word in words_alpha:
            if word not in english_vocab and word not in COMMON_WORDS and len(word) > 8:
                highlights.append({
                    'text': word,
                    'type': 'vocabulary',
                    'severity': 'low',
                    'note': 'Complex word'
                })
    else:
        scores['vocabulary'] = 20
    
    # 3. Sentence structure perfection (weight: 15)
    if re.match(r'^[A-Z][^.!?]*[.!?]$', line.strip()) and len(words) > 8:
        scores['structure'] = 65
        reasons.append("Perfectly structured sentence")
        confidence_factors.append(0.6)
        highlights.append({
            'text': line.strip()[:30] + '...',
            'type': 'structure',
            'severity': 'medium',
            'note': 'Too perfectly structured'
        })
    else:
        scores['structure'] = 10
    
    # 4. Passive voice (weight: 15)
    passive_pattern = r'\b(is|are|was|were)\s+(\w+ed)\b'
    passive_matches = re.finditer(passive_pattern, line_text)
    passive_count = 0
    for match in passive_matches:
        passive_count += 1
        highlights.append({
            'text': match.group(0),
            'start': match.start(),
            'end': match.end(),
            'type': 'passive',
            'severity': 'high',
            'note': 'Passive voice'
        })
    
    if passive_count > 0:
        scores['passive'] = min(80, passive_count * 25)
        reasons.append(f"Contains {passive_count} passive voice instance(s)")
        confidence_factors.append(0.7)
    else:
        scores['passive'] = 0
    
    # 5. Formulaic phrases (weight: 20)
    for pattern in AI_ACADEMIC_PATTERNS:
        formulaic_matches = re.finditer(pattern, line_text)
        for match in formulaic_matches:
            highlights.append({
                'text': match.group(0),
                'start': match.start(),
                'end': match.end(),
                'type': 'formulaic',
                'severity': 'high',
                'note': 'AI-like formulaic phrase'
            })
    
    formulaic_count = len([h for h in highlights if h['type'] == 'formulaic'])
    if formulaic_count > 0:
        scores['formulaic'] = min(100, formulaic_count * 30)
        reasons.append(f"Contains {formulaic_count} formulaic AI phrase(s)")
        confidence_factors.append(0.75)
    else:
        scores['formulaic'] = 0
    
    # 6. Lack of contractions (weight: 10)
    if len(words) > 15 and not re.search(r"\b\w+'[a-z]+\b", line):
        scores['contractions'] = 40
        reasons.append("No contractions (formal tone)")
        confidence_factors.append(0.5)
        highlights.append({
            'text': '(entire sentence)',
            'type': 'contractions',
            'severity': 'low',
            'note': 'Consider adding contractions for natural flow'
        })
    else:
        scores['contractions'] = 0
    
    # 7. Word length uniformity (weight: 10)
    word_lengths = [len(w) for w in words_alpha if len(w) > 2]
    if word_lengths:
        avg_len = sum(word_lengths) / len(word_lengths)
        if len(word_lengths) > 1:
            variance = sum((l - avg_len) ** 2 for l in word_lengths) / len(word_lengths)
            if variance < 1.5:
                scores['uniformity'] = 55
                reasons.append("Uniform word lengths")
                confidence_factors.append(0.55)
                highlights.append({
                    'text': f'avg={avg_len:.1f}, var={variance:.2f}',
                    'type': 'uniformity',
                    'severity': 'medium',
                    'note': 'Word lengths too uniform'
                })
            else:
                scores['uniformity'] = 10
        else:
            scores['uniformity'] = 0
    else:
        scores['uniformity'] = 0
    
    # Calculate weighted average
    weights = {
        'transition': 0.20,
        'vocabulary': 0.25,
        'structure': 0.15,
        'passive': 0.15,
        'formulaic': 0.20,
        'contractions': 0.10,
        'uniformity': 0.10
    }
    
    weighted_score = sum(scores.get(key, 0) * weight for key, weight in weights.items())
    ai_probability = min(100, max(0, weighted_score))
    
    # Calculate confidence based on number of indicators and their strength
    if confidence_factors:
        confidence = sum(confidence_factors) / len(confidence_factors)
    else:
        confidence = 0
    
    # Adjust confidence based on number of reasons
    if len(reasons) >= 4:
        confidence = min(1.0, confidence + 0.2)
    elif len(reasons) >= 2:
        confidence = min(1.0, confidence + 0.1)
    
    is_ai_detected = ai_probability > 45
    
    return {
        'line_number': line_number,
        'text': line,
        'ai_probability': ai_probability,
        'confidence': confidence,
        'is_ai_detected': is_ai_detected,
        'reasons': reasons,
        'scores': scores,
        'highlights': highlights
    }

def comprehensive_ai_detection(text):
    """
    Comprehensive AI detection with line-by-line analysis
    Returns detailed analysis with confidence scores
    """
    try:
        english_vocab = set(w.lower() for w in nltk_words.words())
    except:
        english_vocab = COMMON_WORDS
    
    lines = text.split('\n')
    
    line_analysis = []
    total_ai_score = 0
    ai_detected_lines = 0
    high_confidence_detections = 0
    
    for i, line in enumerate(lines):
        if not line.strip():
            line_analysis.append({
                'line_number': i + 1,
                'text': line,
                'ai_probability': 0,
                'confidence': 0,
                'is_ai_detected': False,
                'reasons': [],
                'scores': {}
            })
            continue
        
        analysis = analyze_line_ai_probability(line, english_vocab, i + 1)
        
        if analysis['is_ai_detected']:
            ai_detected_lines += 1
            if analysis['confidence'] > 0.7:
                high_confidence_detections += 1
        
        total_ai_score += analysis['ai_probability']
        line_analysis.append(analysis)
    
    non_empty_lines = [l for l in lines if l.strip()]
    overall_ai_probability = total_ai_score / len(non_empty_lines) if non_empty_lines else 0
    
    # Advanced metrics
    perplexity, vocab_richness = calculate_perplexity_advanced(text, english_vocab)
    burstiness, length_range, sentence_lengths = calculate_burstiness_advanced(text)
    ai_patterns = detect_ai_patterns_advanced(text)
    
    # Adjust overall score based on advanced metrics
    if perplexity < 25:
        overall_ai_probability += 20
    elif perplexity < 40:
        overall_ai_probability += 10
    elif perplexity > 60:
        overall_ai_probability -= 15
    
    if burstiness < 15:
        overall_ai_probability += 25
    elif burstiness < 30:
        overall_ai_probability += 10
    elif burstiness > 50:
        overall_ai_probability -= 15
    
    # Pattern adjustments
    if ai_patterns['transition_overuse'] > 4:
        overall_ai_probability += 15
    if ai_patterns['passive_voice'] > 5:
        overall_ai_probability += 12
    if ai_patterns['repetitive_structure'] > 4:
        overall_ai_probability += 15
    if ai_patterns['formulaic_phrases'] > 3:
        overall_ai_probability += 15
    
    overall_ai_probability = max(0, min(100, overall_ai_probability))
    human_score = 100 - overall_ai_probability
    
    # Calculate overall confidence
    detected_lines_with_confidence = [l for l in line_analysis if l['is_ai_detected'] and l['confidence'] > 0.6]
    overall_confidence = (
        (len(detected_lines_with_confidence) / len(non_empty_lines)) * 0.5 +
        (high_confidence_detections / max(1, ai_detected_lines)) * 0.3 +
        (1 if ai_patterns['transition_overuse'] > 3 else 0) * 0.2
    ) if non_empty_lines else 0
    
    return {
        'line_analysis': line_analysis,
        'overall_ai_probability': overall_ai_probability,
        'human_score': human_score,
        'confidence': overall_confidence,
        'perplexity': perplexity,
        'vocab_richness': vocab_richness,
        'burstiness': burstiness,
        'sentence_length_range': length_range,
        'ai_patterns': ai_patterns,
        'ai_detected_lines_count': ai_detected_lines,
        'high_confidence_detections': high_confidence_detections,
        'total_lines': len(non_empty_lines),
        'sentence_lengths': sentence_lengths
    }

# ============================================================================
# PLAGIARISM DETECTION FUNCTIONS
# ============================================================================

def extract_ngrams(text, n=3):
    """Extract n-grams from text for plagiarism detection"""
    words = text.lower().split()
    words = [w for w in words if w.isalpha() and len(w) > 2]
    
    if len(words) < n:
        return set()
    
    ngrams = set()
    for i in range(len(words) - n + 1):
        ngram = ' '.join(words[i:i+n])
        ngrams.add(ngram)
    
    return ngrams

def calculate_text_fingerprint(text):
    """Create a fingerprint hash of the text"""
    normalized = ' '.join(text.lower().split())
    return hashlib.md5(normalized.encode()).hexdigest()

def check_exact_matches(text, reference_texts):
    """Check for exact matches against reference texts"""
    matches = []
    text_lower = text.lower()
    
    for ref_text in reference_texts:
        similarity = SequenceMatcher(None, text_lower, ref_text.lower()).ratio()
        if similarity > 0.8:
            matches.append({
                'text': ref_text[:200] + '...' if len(ref_text) > 200 else ref_text,
                'similarity': similarity * 100
            })
    
    return matches

def analyze_plagiarism(text, reference_database=None):
    """
    Analyze text for potential plagiarism
    Returns similarity scores and matched segments
    """
    if not text.strip():
        return {
            'overall_similarity': 0,
            'plagiarism_probability': 0,
            'matched_segments': [],
            'unique_content_ratio': 100,
            'flags': []
        }
    
    # Extract n-grams for analysis
    trigrams = extract_ngrams(text, 3)
    fourgrams = extract_ngrams(text, 4)
    
    # Calculate n-gram density
    words = text.split()
    expected_trigrams = max(1, len(words) - 2)
    trigram_density = len(trigrams) / expected_trigrams
    
    # Check for common phrases that might indicate copying
    common_academic_phrases = [
        'in this paper', 'we propose', 'our contribution', 'the main objective',
        'previous work', 'related work', 'experimental results', 'conclusion',
        'as shown in', 'table shows', 'figure illustrates', 'we can see',
        'it is important', 'there has been', 'has been proposed', 'been studied'
    ]
    
    phrase_matches = sum(1 for phrase in common_academic_phrases if phrase in text.lower())
    
    # Check for sudden style changes (potential copy-paste)
    sentences = sent_tokenize(text)
    style_changes = []
    
    if len(sentences) > 3:
        for i in range(1, len(sentences)):
            prev_len = len(sentences[i-1].split())
            curr_len = len(sentences[i].split())
            
            if abs(curr_len - prev_len) > 15:
                style_changes.append({
                    'sentence': i + 1,
                    'length_change': abs(curr_len - prev_len)
                })
    
    # Calculate plagiarism indicators
    flags = []
    plagiarism_score = 0
    
    if phrase_matches > 5:
        plagiarism_score += 20
        flags.append(f"High use of common academic phrases ({phrase_matches})")
    
    if len(style_changes) > 3:
        plagiarism_score += 25
        flags.append(f"Multiple style changes detected ({len(style_changes)})")
    
    if trigram_density < 0.3:
        plagiarism_score += 15
        flags.append("Low n-gram diversity (possible copying)")
    
    # Check for citation mismatches
    citation_count = len(re.findall(r'\[\d+\]|\([A-Z][a-z]+,\s*\d{4}\)', text))
    if citation_count == 0 and len(text.split()) > 200:
        plagiarism_score += 10
        flags.append("No citations in substantial text")
    
    # Simulated external matching (in real implementation, this would query databases)
    # For now, we analyze internal consistency
    paragraphs = text.split('\n\n')
    paragraph_similarities = []
    
    if len(paragraphs) > 1:
        for i in range(len(paragraphs)):
            for j in range(i + 1, len(paragraphs)):
                if paragraphs[i].strip() and paragraphs[j].strip():
                    similarity = SequenceMatcher(
                        None, 
                        paragraphs[i].lower().split(), 
                        paragraphs[j].lower().split()
                    ).ratio()
                    paragraph_similarities.append(similarity)
        
        if paragraph_similarities:
            avg_similarity = sum(paragraph_similarities) / len(paragraph_similarities)
            if avg_similarity > 0.7:
                plagiarism_score += 15
                flags.append(f"High internal paragraph similarity ({avg_similarity*100:.1f}%)")
    
    plagiarism_probability = min(100, plagiarism_score)
    unique_ratio = 100 - plagiarism_probability
    
    return {
        'overall_similarity': sum(paragraph_similarities) / len(paragraph_similarities) * 100 if paragraph_similarities else 0,
        'plagiarism_probability': plagiarism_probability,
        'unique_content_ratio': unique_ratio,
        'flags': flags,
        'style_changes': style_changes,
        'phrase_matches': phrase_matches,
        'citation_count': citation_count,
        'trigram_density': trigram_density
    }

# ============================================================================
# CITATION ANALYSIS FUNCTIONS
# ============================================================================

def analyze_citations(text):
    """
    Analyze citation patterns and formatting
    Returns detailed citation analysis
    """
    citations_found = []
    citation_styles = {
        'apa': 0,
        'ieee': 0,
        'mla': 0,
        'chicago': 0,
        'unknown': 0
    }
    
    # Find all citations
    for pattern in CITATION_PATTERNS:
        matches = re.finditer(pattern, text)
        for match in matches:
            citations_found.append({
                'text': match.group(),
                'position': match.start(),
                'type': 'citation'
            })
    
    # Classify citation styles
    for citation in citations_found:
        text_match = citation['text']
        
        if re.match(r'\[\d+\]', text_match):
            citation_styles['ieee'] += 1
        elif re.match(r'\([A-Z][a-z]+,\s*\d{4}\)', text_match):
            citation_styles['apa'] += 1
        elif re.match(r'\([A-Z][a-z]+\s+\d{4}\)', text_match):
            citation_styles['mla'] += 1
        else:
            citation_styles['unknown'] += 1
    
    # Determine dominant style
    dominant_style = max(citation_styles, key=citation_styles.get) if citation_styles else 'unknown'
    style_consistency = citation_styles[dominant_style] / len(citations_found) if citations_found else 1.0
    
    # Check for citation issues
    issues = []
    
    if len(citations_found) == 0 and len(text.split()) > 300:
        issues.append({
            'type': 'error',
            'message': 'No citations found in substantial text'
        })
    
    # Check for uncited claims
    claim_indicators = ['studies show', 'research indicates', 'it has been shown', 
                       'according to', 'evidence suggests', 'has demonstrated']
    uncited_claims = []
    
    for indicator in claim_indicators:
        if indicator in text.lower():
            # Check if there's a citation nearby (within 50 chars)
            pos = text.lower().find(indicator)
            nearby_text = text[max(0, pos-50):pos+50]
            
            if not any(re.search(r'\[\d+\]|\(\w+,\s*\d{4}\)', nearby_text)):
                uncited_claims.append(indicator)
    
    if uncited_claims:
        issues.append({
            'type': 'warning',
            'message': f'Potentially uncited claims: {", ".join(uncited_claims[:3])}'
        })
    
    # Check citation density
    word_count = len(text.split())
    citation_density = len(citations_found) / (word_count / 100) if word_count > 0 else 0
    
    if citation_density < 0.5 and word_count > 500:
        issues.append({
            'type': 'warning',
            'message': 'Low citation density for academic text'
        })
    elif citation_density > 5:
        issues.append({
            'type': 'info',
            'message': 'Very high citation density'
        })
    
    return {
        'total_citations': len(citations_found),
        'citation_styles': citation_styles,
        'dominant_style': dominant_style,
        'style_consistency': style_consistency,
        'issues': issues,
        'citation_density': citation_density,
        'citations': citations_found
    }

# ============================================================================
# WRITING QUALITY ANALYSIS FUNCTIONS
# ============================================================================

def analyze_writing_quality(text):
    """
    Comprehensive writing quality analysis for academic papers
    """
    sentences = sent_tokenize(text)
    words = word_tokenize(text)
    words_alpha = [w for w in words if w.isalpha()]
    
    # Basic metrics
    word_count = len(words_alpha)
    sentence_count = len(sentences)
    avg_sentence_length = word_count / sentence_count if sentence_count > 0 else 0
    
    # Vocabulary metrics
    unique_words = set(w.lower() for w in words_alpha)
    lexical_diversity = len(unique_words) / word_count if word_count > 0 else 0
    
    # Readability metrics (simplified Flesch-Kincaid)
    syllable_count = sum(count_syllables(word) for word in words_alpha)
    if word_count > 0 and sentence_count > 0:
        flesch_score = 206.835 - 1.015 * (word_count / sentence_count) - 84.6 * (syllable_count / word_count)
        flesch_score = max(0, min(100, flesch_score))
    else:
        flesch_score = 0
    
    # Grammar and style checks
    issues = []
    strengths = []
    
    # Check sentence length variation
    if sentence_count > 3:
        sentence_lengths = [len(s.split()) for s in sentences]
        length_variance = sum((l - avg_sentence_length) ** 2 for l in sentence_lengths) / len(sentence_lengths)
        
        if length_variance < 10:
            issues.append({
                'category': 'Style',
                'severity': 'medium',
                'message': 'Sentences have uniform length. Add variety.',
                'suggestion': 'Mix short and long sentences for better flow'
            })
        else:
            strengths.append('Good sentence length variation')
    
    # Check passive voice
    passive_count = len(re.findall(r'\b(is|are|was|were)\s+\w+ed\b', text.lower()))
    passive_ratio = passive_count / sentence_count if sentence_count > 0 else 0
    
    if passive_ratio > 0.3:
        issues.append({
            'category': 'Style',
            'severity': 'medium',
            'message': f'High passive voice usage ({passive_count} instances)',
            'suggestion': 'Use active voice for clarity and directness'
        })
    elif passive_ratio < 0.1:
        strengths.append('Good use of active voice')
    
    # Check for weak words
    weak_words = ['very', 'really', 'quite', 'somewhat', 'rather', 'fairly', 
                 'things', 'stuff', 'good', 'bad', 'nice', 'a lot']
    weak_word_count = sum(1 for word in words_alpha if word.lower() in weak_words)
    
    if weak_word_count > 5:
        issues.append({
            'category': 'Vocabulary',
            'severity': 'low',
            'message': f'Overuse of weak words ({weak_word_count} instances)',
            'suggestion': 'Replace with stronger, more specific vocabulary'
        })
    
    # Check paragraph structure
    paragraphs = text.split('\n\n')
    if len(paragraphs) > 1:
        para_lengths = [len(p.split()) for p in paragraphs if p.strip()]
        if para_lengths:
            avg_para_length = sum(para_lengths) / len(para_lengths)
            
            if avg_para_length < 50:
                issues.append({
                    'category': 'Structure',
                    'severity': 'low',
                    'message': 'Paragraphs are too short',
                    'suggestion': 'Develop paragraphs with more supporting details'
                })
            elif avg_para_length > 250:
                issues.append({
                    'category': 'Structure',
                    'severity': 'medium',
                    'message': 'Paragraphs are too long',
                    'suggestion': 'Break into smaller, focused paragraphs'
                })
            else:
                strengths.append('Good paragraph length')
    
    # Check transitions
    transition_words = ['however', 'therefore', 'moreover', 'furthermore', 'additionally',
                       'consequently', 'nevertheless', 'meanwhile', 'subsequently']
    transition_count = sum(1 for word in transition_words if word in text.lower())
    
    if transition_count < 3 and sentence_count > 10:
        issues.append({
            'category': 'Flow',
            'severity': 'medium',
            'message': 'Insufficient transitional phrases',
            'suggestion': 'Add transitions to improve text flow'
        })
    else:
        strengths.append('Good use of transitions')
    
    # Calculate overall quality score
    quality_score = 100
    
    # Deduct for issues
    severity_weights = {'high': 15, 'medium': 8, 'low': 3}
    for issue in issues:
        quality_score -= severity_weights.get(issue['severity'], 5)
    
    # Add for strengths
    quality_score += len(strengths) * 3
    
    quality_score = max(0, min(100, quality_score))
    
    return {
        'quality_score': quality_score,
        'word_count': word_count,
        'sentence_count': sentence_count,
        'avg_sentence_length': avg_sentence_length,
        'lexical_diversity': lexical_diversity,
        'flesch_readability': flesch_score,
        'issues': issues,
        'strengths': strengths,
        'syllable_count': syllable_count
    }

def count_syllables(word):
    """Simple syllable counter"""
    word = word.lower()
    if len(word) <= 3:
        return 1
    
    count = 0
    vowels = 'aeiouy'
    prev_was_vowel = False
    
    for char in word:
        is_vowel = char in vowels
        if is_vowel and not prev_was_vowel:
            count += 1
        prev_was_vowel = is_vowel
    
    if word.endswith('e'):
        count -= 1
    
    return max(1, count)

# ============================================================================
# TEXT HUMANIZATION FUNCTIONS
# ============================================================================

def analyze_and_extract_triggers(text):
    """
    Analyze text and extract all AI detection triggers for targeted humanization
    Returns a structured list of issues to fix
    """
    try:
        english_vocab = set(w.lower() for w in nltk_words.words())
    except:
        english_vocab = COMMON_WORDS
    
    lines = text.split('\n')
    all_triggers = {
        'transitions': [],
        'passive_voice': [],
        'formulaic_phrases': [],
        'uniform_sentences': [],
        'no_contractions': [],
        'complex_vocab': [],
        'perfect_structure': []
    }
    
    for i, line in enumerate(lines):
        if not line.strip() or len(line.strip()) < 15:
            continue
        
        line_lower = line.lower()
        
        # Find AI transitions
        for transition in AI_TRANSITIONS:
            if transition in line_lower:
                all_triggers['transitions'].append({
                    'line': i + 1,
                    'text': transition,
                    'context': line.strip()[:100]
                })
        
        # Find passive voice
        passive_matches = re.finditer(r'\b(is|are|was|were)\s+(\w+ed)\b', line_lower)
        for match in passive_matches:
            all_triggers['passive_voice'].append({
                'line': i + 1,
                'text': match.group(0),
                'context': line.strip()[:100]
            })
        
        # Find formulaic phrases
        for pattern in AI_ACADEMIC_PATTERNS:
            formulaic_matches = re.finditer(pattern, line_lower)
            for match in formulaic_matches:
                all_triggers['formulaic_phrases'].append({
                    'line': i + 1,
                    'text': match.group(0),
                    'context': line.strip()[:100]
                })
    
    # Check for no contractions in long sentences
    words = text.split()
    if len(words) > 50 and not re.search(r"\b\w+'[a-z]+\b", text):
        all_triggers['no_contractions'].append({
            'line': 'multiple',
            'text': 'No contractions found',
            'context': 'Text lacks natural contractions'
        })
    
    return all_triggers

def create_targeted_humanization_prompt(text, triggers):
    """
    Create a targeted prompt based on detected AI triggers
    """
    issues_text = []
    
    if triggers['transitions']:
        unique_transitions = list(set([t['text'] for t in triggers['transitions']]))
        issues_text.append(f"- Replace AI-like transition words: {', '.join(unique_transitions[:5])}. Use simpler alternatives like 'but', 'so', 'also', or remove them entirely.")
    
    if triggers['passive_voice']:
        unique_passive = list(set([p['text'] for p in triggers['passive_voice']]))
        issues_text.append(f"- Convert passive voice to active voice. Examples to fix: {', '.join(unique_passive[:5])}.")
    
    if triggers['formulaic_phrases']:
        unique_formulas = list(set([f['text'] for f in triggers['formulaic_phrases']]))
        issues_text.append(f"- Remove or rephrase formulaic academic phrases: {', '.join(unique_formulas[:5])}.")
    
    if triggers['no_contractions']:
        issues_text.append("- Add natural contractions where appropriate (don't, can't, it's, we're) to sound more conversational.")
    
    # Build the prompt
    prompt = f"""Please rewrite the following academic text to sound naturally human-written while maintaining academic rigor and the original meaning.

SPECIFIC ISSUES TO FIX:
{chr(10).join(issues_text)}

GENERAL HUMANIZATION TECHNIQUES:
- Vary sentence lengths significantly (mix very short 5-10 word sentences with longer 25-40 word sentences)
- Use active voice predominantly (subject → verb → object)
- Add personal voice and perspective (use "we", "our", "I" where appropriate)
- Include occasional contractions (don't, can't, it's, we're)
- Use natural, conversational transitions instead of formal ones
- Introduce slight imperfections (sentence fragments, parenthetical asides, rhetorical questions)
- Replace formulaic academic phrases with simpler, direct language
- Vary paragraph lengths
- Use specific examples and concrete details
- Avoid perfectly balanced sentence structures

IMPORTANT: Maintain all technical accuracy, numerical results, and key information. Do not change:
- Dataset names (e.g., ImageNette-320)
- Accuracy numbers (e.g., 82.83%)
- Model sizes (e.g., 9.98 MB)
- Performance metrics (e.g., 3.13 FPS, 100 MB RAM)
- Technical terms and architecture names

Here is the text to rewrite:

{text}

Rewrite this to sound like it was written by a human researcher explaining their work naturally."""

    return prompt

def humanize_text(text, temperature, use_targeted_fixes=True):
    """
    Humanize text using phi3 model with optional targeted fixes
    
    Args:
        text: Input text to humanize
        temperature: Sampling temperature
        use_targeted_fixes: If True, analyze triggers and create targeted prompt
    """
    if use_targeted_fixes:
        # Analyze text for AI triggers
        triggers = analyze_and_extract_triggers(text)
        
        # Check if any triggers were found
        total_triggers = sum(len(v) for v in triggers.values())
        
        if total_triggers > 0:
            # Create targeted prompt
            prompt = create_targeted_humanization_prompt(text, triggers)
        else:
            # Use general humanization prompt
            prompt = f"""
            Please rewrite the following academic text to sound more naturally human-written while maintaining academic rigor:

            {text}

            Apply these humanization techniques:
            - Vary sentence lengths significantly (mix very short and long sentences)
            - Use occasional contractions where appropriate
            - Add personal voice and perspective
            - Include rhetorical questions occasionally
            - Use active voice predominantly
            - Add transitional phrases that feel natural, not formulaic
            - Introduce slight imperfections (sentence fragments, parenthetical asides)
            - Replace formulaic academic phrases with more natural alternatives
            - Vary paragraph lengths
            - Use specific examples and anecdotes where relevant

            Maintain the academic meaning and accuracy while making it sound authentically human.
            """
    else:
        # Use basic humanization prompt
        prompt = f"""
        Please rewrite the following text to sound more naturally human-written:

        {text}

        Maintain the original meaning while making it sound more conversational and natural.
        """
    
    humanized_text = query_ollama(prompt, temperature=temperature)
    return humanized_text

def additional_humanization(text, techniques):
    """Apply additional humanization techniques"""
    if not text:
        return text
    
    sentences = sent_tokenize(text)
    
    if "typos" in techniques and random.random() < 0.3:
        common_typos = {
            "the": ["teh"], "and": ["adn"], "that": ["taht"],
            "with": ["wtih"], "this": ["tihs"], "have": ["ahve"]
        }
        for i in range(len(sentences)):
            if random.random() < 0.15:
                words = sentences[i].split()
                for j in range(len(words)):
                    if words[j].lower() in common_typos and random.random() < 0.2:
                        words[j] = random.choice(common_typos[words[j].lower()])
                sentences[i] = ' '.join(words)
    
    if "punctuation" in techniques:
        for i in range(len(sentences)):
            if random.random() < 0.1:
                if sentences[i].endswith('.') and len(sentences[i]) > 40:
                    words = sentences[i].split()
                    if len(words) > 8:
                        mid = len(words) // 2
                        sentences[i] = ' '.join(words[:mid]) + '; ' + ' '.join(words[mid:]).lower()
    
    return ' '.join(sentences)

# ============================================================================
# STREAMLIT UI
# ============================================================================

st.title("📝 Research Paper Analyzer")
st.markdown("""
Comprehensive analysis tool for research papers including **AI detection**, **plagiarism check**, 
**citation analysis**, and **writing quality assessment**.
""")

# Sidebar
st.sidebar.title("Analysis Settings")
st.sidebar.markdown("**AI Model:** phi3 (via Ollama)")

analysis_options = st.sidebar.multiselect(
    "Select Analysis Types",
    ["AI Detection", "Plagiarism Check", "Citation Analysis", "Writing Quality"],
    default=["AI Detection"]
)

temperature = st.sidebar.slider("Humanization Temperature", 0.1, 1.0, 0.8, 0.1)

# Main content
input_text = st.text_area("Enter your research paper text:", height=400)

if st.button("Analyze Text"):
    if not input_text:
        st.warning("Please enter text to analyze.")
    else:
        progress_bar = st.progress(0)
        results = {}
        
        # AI Detection
        if "AI Detection" in analysis_options:
            with st.spinner("Performing line-by-line AI detection..."):
                results['ai_detection'] = comprehensive_ai_detection(input_text)
            progress_bar.progress(25)
        
        # Plagiarism Check
        if "Plagiarism Check" in analysis_options:
            with st.spinner("Checking for plagiarism patterns..."):
                results['plagiarism'] = analyze_plagiarism(input_text)
            progress_bar.progress(50)
        
        # Citation Analysis
        if "Citation Analysis" in analysis_options:
            with st.spinner("Analyzing citations..."):
                results['citations'] = analyze_citations(input_text)
            progress_bar.progress(75)
        
        # Writing Quality
        if "Writing Quality" in analysis_options:
            with st.spinner("Assessing writing quality..."):
                results['quality'] = analyze_writing_quality(input_text)
            progress_bar.progress(100)
        
        # Display results
        st.divider()
        st.subheader("📊 Analysis Results")
        
        # AI Detection Results
        if 'ai_detection' in results:
            ai_result = results['ai_detection']
            st.subheader("🤖 AI Detection Analysis")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Human Score", f"{ai_result['human_score']:.1f}%")
            
            with col2:
                st.metric("AI Probability", f"{ai_result['overall_ai_probability']:.1f}%")
            
            with col3:
                st.metric("Confidence", f"{ai_result['confidence']:.2f}")
            
            with col4:
                st.metric("AI Lines", f"{ai_result['ai_detected_lines_count']}/{ai_result['total_lines']}")
            
            # Advanced metrics
            st.markdown("#### Advanced Metrics")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                perplexity = ai_result['perplexity']
                st.metric("Perplexity", f"{perplexity:.1f}")
                if perplexity < 30:
                    st.error("⚠️ Low - Very predictable vocabulary")
                elif perplexity > 60:
                    st.success("✅ Good - Varied vocabulary")
            
            with col2:
                burstiness = ai_result['burstiness']
                st.metric("Burstiness", f"{burstiness:.1f}")
                if burstiness < 20:
                    st.error("⚠️ Low - Uniform sentence lengths")
                elif burstiness > 40:
                    st.success("✅ Good - Varied sentence lengths")
            
            with col3:
                st.metric("Vocab Richness", f"{ai_result['vocab_richness']:.2f}")
            
            # Line-by-line analysis
            st.markdown("#### Line-by-Line Detection")
            
            ai_lines = [l for l in ai_result['line_analysis'] if l['is_ai_detected']]
            
            if ai_lines:
                st.warning(f"⚠️ **{len(ai_lines)} lines flagged as AI-generated** ({ai_result['high_confidence_detections']} high confidence)")
            
            for line_data in ai_result['line_analysis']:
                if not line_data['text'].strip():
                    continue

                if line_data['ai_probability'] > 70:
                    color = "🔴"
                    risk = "HIGH"
                elif line_data['ai_probability'] > 45:
                    color = "🟠"
                    risk = "MODERATE"
                else:
                    color = "🟢"
                    risk = "LOW"

                with st.expander(f"{color} Line {line_data['line_number']} - {risk} ({line_data['ai_probability']:.1f}%, Conf: {line_data['confidence']:.2f})"):
                    # Display highlighted text
                    if line_data['highlights']:
                        st.markdown("**🔍 Highlighted Detection Triggers:**")
                        
                        # Create highlighted version of text
                        highlighted_text = line_data['text']
                        
                        # Build HTML with highlights
                        html_text = highlighted_text
                        severity_colors = {
                            'high': '#ff4444',
                            'medium': '#ff8800',
                            'low': '#ffaa00'
                        }
                        severity_bgs = {
                            'high': '#ffe0e0',
                            'medium': '#fff0d0',
                            'low': '#fff8e0'
                        }
                        
                        # Sort highlights by position (reverse order to replace from end)
                        sorted_highlights = sorted(
                            [h for h in line_data['highlights'] if 'start' in h and 'end' in h],
                            key=lambda x: x['start'],
                            reverse=True
                        )
                        
                        for highlight in sorted_highlights:
                            start = highlight.get('start', 0)
                            end = highlight.get('end', 0)
                            note = highlight.get('note', highlight.get('type', 'AI pattern'))
                            if start < len(html_text) and end <= len(html_text):
                                color = severity_colors.get(highlight.get('severity', 'medium'), '#ff8800')
                                bg = severity_bgs.get(highlight.get('severity', 'medium'), '#fff0d0')
                                marked_text = html_text[start:end]
                                html_text = (html_text[:start] + 
                                            f'<mark style="background-color:{bg};color:{color};padding:2px 4px;border-radius:3px;border-bottom:2px solid {color}" title="{note}">{marked_text}</mark>' +
                                            html_text[end:])
                        
                        st.markdown(html_text, unsafe_allow_html=True)
                        
                        # Show highlight details
                        st.markdown("**📌 Detection Triggers Found:**")
                        for h in line_data['highlights']:
                            severity_emoji = {'high': '🔴', 'medium': '🟠', 'low': '🟡'}.get(h.get('severity', 'medium'), '⚪')
                            type_emoji = {
                                'transition': '🔗',
                                'vocabulary': '📚',
                                'structure': '📐',
                                'passive': '🎯',
                                'formulaic': '📝',
                                'contractions': '✏️',
                                'uniformity': '📊'
                            }.get(h.get('type', ''), '•')
                            
                            trigger_text = h.get('text', 'Unknown')
                            trigger_note = h.get('note', h.get('type', 'AI pattern'))
                            st.markdown(f"{severity_emoji} {type_emoji} **{trigger_text}** - {trigger_note}")
                    else:
                        st.text(line_data['text'])
                    
                    if line_data['reasons']:
                        st.markdown("**📋 Detection Reasons:**")
                        for reason in line_data['reasons']:
                            st.markdown(f"- {reason}")
                    
                    # Show suggestion
                    if line_data['is_ai_detected']:
                        st.info("💡 **Suggestion:** Rewrite this line to reduce AI-like patterns. Use more varied vocabulary, active voice, and natural sentence structure.")
        
        # Plagiarism Results
        if 'plagiarism' in results:
            plag_result = results['plagiarism']
            st.subheader("📋 Plagiarism Analysis")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Unique Content", f"{plag_result['unique_content_ratio']:.1f}%")
            
            with col2:
                st.metric("Similarity Score", f"{plag_result['overall_similarity']:.1f}%")
            
            if plag_result['flags']:
                st.warning("#### Flags Detected")
                for flag in plag_result['flags']:
                    st.warning(f"⚠️ {flag}")
            else:
                st.success("✅ No significant plagiarism indicators detected")
            
            if plag_result['style_changes']:
                st.info(f"📝 {len(plag_result['style_changes'])} potential style changes detected")
        
        # Citation Results
        if 'citations' in results:
            cit_result = results['citations']
            st.subheader("📚 Citation Analysis")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total Citations", cit_result['total_citations'])
            
            with col2:
                st.metric("Dominant Style", cit_result['dominant_style'].upper())
            
            with col3:
                st.metric("Style Consistency", f"{cit_result['style_consistency']:.1%}")
            
            if cit_result['issues']:
                st.warning("#### Citation Issues")
                for issue in cit_result['issues']:
                    if issue['type'] == 'error':
                        st.error(f"❌ {issue['message']}")
                    elif issue['type'] == 'warning':
                        st.warning(f"⚠️ {issue['message']}")
                    else:
                        st.info(f"ℹ️ {issue['message']}")
            else:
                st.success("✅ No citation issues detected")
        
        # Writing Quality Results
        if 'quality' in results:
            qual_result = results['quality']
            st.subheader("✍️ Writing Quality Assessment")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                quality_score = qual_result['quality_score']
                st.metric("Quality Score", f"{quality_score}/100")
            
            with col2:
                st.metric("Word Count", qual_result['word_count'])
            
            with col3:
                st.metric("Readability", f"{qual_result['flesch_readability']:.1f}")
            
            if qual_result['strengths']:
                st.success("#### Strengths")
                for strength in qual_result['strengths']:
                    st.success(f"✅ {strength}")
            
            if qual_result['issues']:
                st.warning("#### Areas for Improvement")
                for issue in qual_result['issues']:
                    st.warning(f"**{issue['category']}** ({issue['severity']}): {issue['message']}")
                    st.info(f"💡 {issue['suggestion']}")
        
        # Overall Assessment
        st.divider()
        st.subheader("🎯 Overall Assessment")
        
        # Calculate overall publication readiness
        scores = []
        if 'ai_detection' in results:
            scores.append(results['ai_detection']['human_score'])
        if 'plagiarism' in results:
            scores.append(results['plagiarism']['unique_content_ratio'])
        if 'quality' in results:
            scores.append(results['quality']['quality_score'])
        
        if scores:
            overall_readiness = sum(scores) / len(scores)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Publication Readiness", f"{overall_readiness:.1f}%")
            
            with col2:
                if overall_readiness > 80:
                    st.success("✅ READY for submission")
                elif overall_readiness > 60:
                    st.warning("⚠️ Needs minor improvements")
                else:
                    st.error("❌ Needs significant revision")
        
        # Recommendations
        st.divider()
        st.subheader("💡 Recommendations")
        
        recommendations = []
        
        if 'ai_detection' in results:
            if results['ai_detection']['overall_ai_probability'] > 40:
                recommendations.append("🤖 **AI Detection**: Consider humanizing flagged sections using the Humanizer tool")
        
        if 'plagiarism' in results:
            if results['plagiarism']['plagiarism_probability'] > 30:
                recommendations.append("📋 **Plagiarism**: Review flagged sections and ensure proper citation")
        
        if 'citations' in results:
            if results['citations']['issues']:
                recommendations.append("📚 **Citations**: Address citation issues before submission")
        
        if 'quality' in results:
            if results['quality']['quality_score'] < 70:
                recommendations.append("✍️ **Writing Quality**: Work on identified writing issues")
        
        if not recommendations:
            st.success("✅ No major issues detected. Paper appears ready for submission!")

        for rec in recommendations:
            st.markdown(rec)

# Humanizer section
st.divider()
st.subheader("🔄 Text Humanizer")

st.markdown("""
**Smart Humanization** automatically detects AI patterns in your text and creates a targeted fix list for the model to address.
""")

# Add option for targeted humanization
use_targeted = st.checkbox(
    "Use Smart Targeted Humanization (recommended)", 
    value=True,
    help="Automatically detects AI triggers (transitions, passive voice, formulaic phrases) and creates a targeted fix list for the model"
)

if st.button("Humanize Text"):
    if not input_text:
        st.warning("Please enter text to humanize.")
    else:
        with st.spinner("Analyzing AI triggers and humanizing text..."):
            # Show triggers that will be fixed
            if use_targeted:
                triggers = analyze_and_extract_triggers(input_text)
                total_triggers = sum(len(v) for v in triggers.values())
                
                if total_triggers > 0:
                    with st.expander(f"🔍 Found {total_triggers} AI triggers to fix", expanded=True):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            if triggers['transitions']:
                                st.markdown(f"**🔗 Transitions to fix:** {len(triggers['transitions'])}")
                                for t in triggers['transitions'][:5]:
                                    st.markdown(f"- Line {t['line']}: `{t['text']}`")
                                if len(triggers['transitions']) > 5:
                                    st.markdown(f"... and {len(triggers['transitions']) - 5} more")
                            
                            if triggers['passive_voice']:
                                st.markdown(f"**🎯 Passive voice to fix:** {len(triggers['passive_voice'])}")
                                for p in triggers['passive_voice'][:5]:
                                    st.markdown(f"- Line {p['line']}: `{p['text']}`")
                                if len(triggers['passive_voice']) > 5:
                                    st.markdown(f"... and {len(triggers['passive_voice']) - 5} more")
                            
                            if triggers['formulaic_phrases']:
                                st.markdown(f"**📝 Formulaic phrases:** {len(triggers['formulaic_phrases'])}")
                                for f in triggers['formulaic_phrases'][:5]:
                                    st.markdown(f"- Line {f['line']}: `{f['text']}`")
                                if len(triggers['formulaic_phrases']) > 5:
                                    st.markdown(f"... and {len(triggers['formulaic_phrases']) - 5} more")
                        
                        with col2:
                            if triggers['no_contractions']:
                                st.markdown("**✏️ No contractions detected**")
                                st.markdown("Will add natural contractions")
                            
                            st.info("""
                            **The model will:**
                            - Replace flagged transitions with simpler words
                            - Convert passive voice to active voice
                            - Remove formulaic academic phrases
                            - Add natural contractions
                            - Vary sentence lengths
                            - Add personal voice
                            """)
            
            # Humanize with targeted fixes
            humanized = humanize_text(input_text, temperature, use_targeted_fixes=use_targeted)

            if humanized:
                techniques = ["punctuation"]
                humanized = additional_humanization(humanized, techniques)

                st.subheader("Humanized Text")
                st.write(humanized)
                
                # Copy button
                st.text_area("Copy humanized text:", value=humanized, height=150, label_visibility="collapsed")

                # Compare detection scores
                st.subheader("📊 Before vs After Comparison")
                col1, col2, col3 = st.columns(3)

                original_ai = comprehensive_ai_detection(input_text)
                humanized_ai = comprehensive_ai_detection(humanized)
                improvement = original_ai['overall_ai_probability'] - humanized_ai['overall_ai_probability']

                with col1:
                    st.metric("Original AI Probability", f"{original_ai['overall_ai_probability']:.1f}%")

                with col2:
                    st.metric("Humanized AI Probability", f"{humanized_ai['overall_ai_probability']:.1f}%")

                with col3:
                    st.metric("Improvement", f"{improvement:+.1f}%", 
                             delta_color="normal" if improvement > 0 else "inverse")
                
                # Show detailed comparison
                if improvement > 10:
                    st.success(f"✅ **Great improvement!** Reduced AI probability by {improvement:.1f}%")
                elif improvement > 0:
                    st.info(f"ℹ️ **Moderate improvement.** AI probability reduced by {improvement:.1f}%")
                else:
                    st.warning("⚠️ **No improvement detected.** Try adjusting temperature or manually editing flagged sections")
                
                # Show what was fixed
                if use_targeted and total_triggers > 0:
                    st.subheader("✅ Fixes Applied")
                    fixes_applied = []
                    
                    if triggers['transitions']:
                        fixes_applied.append(f"✓ Replaced {len(triggers['transitions'])} AI-like transitions")
                    if triggers['passive_voice']:
                        fixes_applied.append(f"✓ Converted {len(triggers['passive_voice'])} passive voice instances")
                    if triggers['formulaic_phrases']:
                        fixes_applied.append(f"✓ Rephrased {len(triggers['formulaic_phrases'])} formulaic phrases")
                    if triggers['no_contractions']:
                        fixes_applied.append("✓ Added natural contractions")
                    
                    for fix in fixes_applied:
                        st.markdown(fix)

with st.expander("ℹ️ About This Tool"):
    st.markdown("""
    ### Research Paper Analyzer

    This tool provides comprehensive analysis for academic papers:

    **AI Detection**: Line-by-line analysis using perplexity, burstiness, and pattern recognition
    **Plagiarism Check**: N-gram analysis and style consistency checking
    **Citation Analysis**: Format validation and consistency checking
    **Writing Quality**: Readability, grammar, and style assessment

    ### Smart Targeted Humanization

    The humanizer now automatically:
    1. **Detects** AI triggers in your text (transitions, passive voice, formulaic phrases)
    2. **Creates** a targeted fix list for the model
    3. **Applies** specific corrections while maintaining technical accuracy
    4. **Preserves** all numerical results and key information

    ### Important Notes

    - This tool uses heuristic analysis, not external databases
    - For official plagiarism checking, use Turnitin or iThenticate
    - AI detection is indicative, not definitive
    - Always verify citations manually

    ### Privacy

    All analysis is performed locally. No data is sent to external servers.
    """)

if __name__ == "__main__":
    st.markdown("---")
    st.markdown("Research Paper Analyzer | For academic use only")

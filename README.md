# Research Paper Analyzer

## Overview 📝🔍

A comprehensive analysis tool for research papers featuring **precision AI detection**, **plagiarism analysis**, **citation validation**, and **writing quality assessment**. Designed specifically for academic researchers preparing papers for publication.

## Features ✨

### 🤖 AI Detection (GPTZero-Style)
- **Line-by-line analysis** with confidence scores
- **Perplexity measurement** (vocabulary predictability)
- **Burstiness analysis** (sentence length variation)
- **Pattern recognition** (AI writing signatures)
- **Visual highlighting** (🔴 High, 🟠 Moderate, 🟢 Low risk)
- **Exact trigger detection** (highlights specific words/phrases causing detection)

### 🔄 Smart Targeted Humanization (NEW!)
- **Automatic trigger detection** - Finds all AI patterns in your text
- **Targeted fix list** - Creates specific instructions for the model
- **Before/after comparison** - Shows improvement metrics
- **Fixes applied summary** - Lists what was corrected:
  - 🔗 AI-like transitions (furthermore, therefore, thus)
  - 🎯 Passive voice instances
  - 📝 Formulaic academic phrases
  - ✏️ Missing contractions
- **Preserves technical accuracy** - Maintains numerical results and key information

### 📋 Plagiarism Detection
- **N-gram analysis** (3-grams and 4-grams)
- **Style consistency checking**
- **Phrase pattern matching**
- **Internal similarity detection**
- **Citation density analysis**
- **Copy-paste pattern recognition**

### 📚 Citation Analysis
- **Multi-style support** (APA, IEEE, MLA, Chicago)
- **Citation format validation**
- **Style consistency checking**
- **Uncited claim detection**
- **Citation density metrics**
- **Issue flagging** (errors, warnings, info)

### ✍️ Writing Quality Assessment
- **Readability scoring** (Flesch-Kincaid)
- **Lexical diversity analysis**
- **Grammar and style checking**
- **Passive voice detection**
- **Sentence length variation**
- **Paragraph structure analysis**
- **Transition usage evaluation**
- **Weak word identification**

## Installation 🚀

```bash
# Install dependencies
pip install -r requirements.txt

# Download NLTK data (required for analysis)
python -c "import nltk; nltk.download('punkt_tab'); nltk.download('words'); nltk.download('averaged_perceptron_tagger'); nltk.download('universal_tagset'); nltk.download('punkt')"

# Start Ollama with phi3 model
ollama run phi3

# Launch the application
streamlit run ai_humanizer.py
```

## Usage Guide 📖

### Quick Start

1. **Enter your text** in the main text area
2. **Select analysis types** from the sidebar:
   - AI Detection
   - Plagiarism Check
   - Citation Analysis
   - Writing Quality
3. **Click "Analyze Text"**
4. **Review results** in each section
5. **Follow recommendations** for improvements

### Smart Targeted Humanization

**How to use:**
1. Scroll to the "**Text Humanizer**" section at the bottom
2. Enable "**Use Smart Targeted Humanization**" (recommended)
3. Click "Humanize Text"
4. Review the detected triggers that will be fixed
5. Compare before/after AI detection scores
6. Copy the humanized text

**What it fixes:**
- 🔗 **AI-like transitions** (furthermore, therefore, thus, moreover)
- 🎯 **Passive voice** instances (was conducted, is shown)
- 📝 **Formulaic phrases** (it is important to note, this suggests that)
- ✏️ **Missing contractions** (adds don't, can't, it's, we're)

**Benefits:**
- Automatically detects all AI patterns in your text
- Creates targeted instructions for the model
- Shows you exactly what issues are being addressed
- Preserves technical accuracy and numerical results
- Provides before/after comparison metrics

### AI Detection Analysis

**What it measures:**
- **Perplexity**: How predictable is the vocabulary?
  - < 30: Very predictable (AI-like) ⚠️
  - 30-60: Moderate ✅
  - > 60: Varied (Human-like) ✅

- **Burstiness**: How varied are sentence lengths?
  - < 20: Uniform (AI-like) ⚠️
  - 20-40: Moderate ✅
  - > 40: Varied (Human-like) ✅

- **Line-by-Line Detection**:
  - 🔴 **Red** (>70%): High AI probability
  - 🟠 **Orange** (45-70%): Moderate AI probability
  - 🟢 **Green** (<45%): Low AI probability

**How to reduce AI detection:**
1. Click on flagged lines to see detection reasons
2. Use the Humanizer tool to automatically rewrite
3. Manually edit remaining flagged sections
4. Re-analyze to verify improvement

### Plagiarism Check

**What it analyzes:**
- N-gram diversity (unique phrase patterns)
- Style consistency across paragraphs
- Common academic phrase overuse
- Sudden style changes (potential copy-paste)
- Citation presence in claims

**Flags to watch for:**
- ⚠️ High use of common academic phrases
- ⚠️ Multiple style changes detected
- ⚠️ Low n-gram diversity
- ⚠️ No citations in substantial text

**How to fix:**
1. Review flagged sections
2. Ensure proper paraphrasing
3. Add citations where needed
4. Rewrite sections with style inconsistencies

### Citation Analysis

**What it checks:**
- Citation format (APA, IEEE, MLA, Chicago)
- Style consistency throughout paper
- Citation density (citations per 100 words)
- Uncited claims requiring references
- Missing bibliography entries

**Common issues:**
- ❌ **Error**: No citations in substantial text
- ⚠️ **Warning**: Potentially uncited claims
- ⚠️ **Warning**: Low citation density
- ℹ️ **Info**: Very high citation density

**How to fix:**
1. Ensure all claims have supporting citations
2. Maintain consistent citation style
3. Target 1-3 citations per 100 words
4. Verify all in-text citations have bibliography entries

### Writing Quality

**Metrics provided:**
- **Quality Score** (0-100)
- **Word Count** and **Sentence Count**
- **Average Sentence Length**
- **Lexical Diversity** (vocabulary variety)
- **Flesch Readability** Score

**Common issues flagged:**
- **Style**: Uniform sentence lengths, high passive voice
- **Vocabulary**: Overuse of weak words (very, really, quite)
- **Structure**: Paragraphs too short/long
- **Flow**: Insufficient transitions

**How to improve:**
1. Address each flagged issue
2. Build on identified strengths
3. Target quality score > 70
4. Aim for readability score 50-70 (academic)

## Understanding Results 📊

### Publication Readiness Score

| Score | Status | Action |
|-------|--------|--------|
| 80-100% | ✅ Ready | Submit to journal/conference |
| 60-79% | ⚠️ Minor Issues | Address flagged items before submission |
| < 60% | ❌ Needs Work | Significant revision recommended |

### AI Detection Confidence

The tool provides confidence scores (0-1) for each detection:
- **> 0.7**: High confidence - likely AI-generated
- **0.5-0.7**: Moderate confidence - possible AI influence
- **< 0.5**: Low confidence - likely human-written

### Plagiarism Indicators

| Indicator | Threshold | Concern Level |
|-----------|-----------|---------------|
| Unique Content | > 80% | ✅ Low |
| Unique Content | 60-80% | ⚠️ Moderate |
| Unique Content | < 60% | ❌ High |

## Tips for Passing AI Detection 💡

### Writing Techniques

1. **Vary Sentence Length**
   - Mix very short (5-10 words) and long (25-40 words) sentences
   - Avoid uniform 15-20 word sentences

2. **Use Active Voice**
   - "We conducted the experiment" vs "The experiment was conducted"
   - Reduces AI-like passive constructions

3. **Add Personal Voice**
   - Include your perspective and reasoning
   - Use "we argue", "we propose", "our findings suggest"

4. **Vary Vocabulary**
   - Replace common words with specific alternatives
   - Use domain-specific terminology appropriately

5. **Include Transitions Naturally**
   - Use varied transitional phrases
   - Avoid overusing "therefore", "thus", "moreover"

6. **Add Specific Examples**
   - Include concrete details and examples
   - Reference specific cases or applications

7. **Use Contractions (where appropriate)**
   - "don't", "can't", "it's" in less formal sections
   - Avoid in highly formal academic writing

### Before Submission Checklist

- [ ] AI Detection: Human Score > 70%
- [ ] Plagiarism: Unique Content > 80%
- [ ] Citations: No uncited claims
- [ ] Writing Quality: Score > 70
- [ ] Readability: 50-70 (academic range)
- [ ] All flagged issues addressed
- [ ] Manual review completed

## Limitations ⚠️

### Important Notes

1. **Heuristic Analysis**: This tool uses pattern recognition, not external databases
2. **Not Definitive**: Results are indicative, not absolute proof
3. **Official Checking**: For publication, use official services:
   - **Plagiarism**: Turnitin, iThenticate, Crossref Similarity Check
   - **AI Detection**: GPTZero, Turnitin AI Detection, Copyleaks
4. **Context Matters**: Some fields have different writing conventions
5. **False Positives**: Academic writing can trigger AI detection

### When to Use Official Services

- Journal submission requirements
- Conference paper review
- Thesis/dissertation submission
- Grant application verification
- Legal/compliance requirements

## Technical Details 🔧

### AI Detection Algorithm

1. **Perplexity Calculation**
   - Vocabulary rarity scoring
   - Common vs uncommon word ratios
   - Adjusted for vocabulary richness

2. **Burstiness Measurement**
   - Sentence length variance
   - Coefficient of variation
   - Range analysis

3. **Pattern Recognition**
   - AI transition word detection
   - Passive voice identification
   - Formulaic phrase matching
   - Sentence structure analysis
   - Word length uniformity

4. **Line-by-Line Scoring**
   - Weighted multi-factor analysis
   - Confidence score calculation
   - Reason extraction

### Plagiarism Detection Method

1. **N-gram Extraction**
   - 3-gram and 4-gram analysis
   - Density calculation
   - Diversity scoring

2. **Style Analysis**
   - Sentence length tracking
   - Paragraph comparison
   - Consistency checking

3. **Pattern Matching**
   - Common phrase identification
   - Citation presence verification
   - Claim-citation linking

## Privacy & Security 🔒

- **Local Processing**: All analysis performed on your machine
- **No External Calls**: Except to local Ollama instance
- **Data Retention**: No data stored or transmitted
- **Open Source**: Code is transparent and auditable

## Requirements 💻

- Python 3.7+
- Ollama with phi3 model
- NLTK library
- Streamlit
- Requests

## Troubleshooting 🔧

### NLTK Download Failed
```bash
python -c "import nltk; nltk.download('punkt_tab'); nltk.download('words'); nltk.download('averaged_perceptron_tagger')"
```

### Ollama Connection Error
```bash
# Ensure Ollama is running
ollama serve

# Verify phi3 model is installed
ollama run phi3
```

### Analysis Taking Too Long
- Reduce text length (analyze in sections)
- Ensure Ollama is responsive
- Check system resources

### False Positives in AI Detection
- Academic writing naturally triggers some patterns
- Review confidence scores, not just probabilities
- Use as guidance, not absolute judgment

## Best Practices 📚

### For Researchers

1. **Early Analysis**: Check drafts early in writing process
2. **Iterative Improvement**: Analyze → Revise → Re-analyze
3. **Section-by-Section**: Analyze individual sections for detailed feedback
4. **Manual Review**: Always review flagged content manually
5. **Official Verification**: Use official services before submission

### For Students

1. **Learning Tool**: Use feedback to improve writing skills
2. **Draft Checking**: Check before submitting assignments
3. **Citation Practice**: Learn proper citation from feedback
4. **Style Development**: Build personal writing style

## Ethical Use ⚖️

### Appropriate Uses ✅
- Improving writing quality
- Learning to avoid AI-like patterns
- Checking original work
- Pre-publication review
- Self-assessment

### Inappropriate Uses ❌
- Academic dishonesty
- Evading plagiarism detection for copied work
- Misrepresenting AI work as human
- Deceiving reviewers/editors
- Violating institutional policies

## Contributing 🤝

Contributions welcome! Areas for improvement:
- Additional citation styles
- More language support
- Enhanced plagiarism detection
- Integration with external APIs
- Custom detection rules

## References 📖

### AI Detection Research
- Mitchell, E. et al. (2023). "DetectGPT: Zero-Shot Machine-Generated Text Detection"
- Li, Y. et al. (2023). "GPTZero: AI Text Detection"
- Turnitin AI Detection White Paper

### Plagiarism Detection
- Clough, P. (2000). "Plagiarism in Natural and Programming Languages"
- Potthast, M. et al. (2010). "A Survey of Plagiarism Detection Techniques"

### Writing Quality
- Flesch, R. (1948). "A New Readability Yardstick"
- Kincaid, J.P. et al. (1975). "Derivation of New Readability Formulas"

---

**Made with ❤️ for the research community**

*For ethical academic use only. Not a substitute for official plagiarism checking services.*

# Quick Start Guide 🚀

## Minimum Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| **RAM** | 8 GB | 16 GB |
| **CPU** | 4 cores | 6+ cores |
| **Storage** | 5 GB free | 10 GB SSD |
| **Python** | 3.8+ | 3.10+ |
| **Ollama** | Any version | Latest |

## 5-Minute Setup

### Step 1: Install Python
```bash
# Check if Python is installed
python --version

# If not, download from python.org
```

### Step 2: Install Ollama
```bash
# Windows: Download from https://ollama.com
# macOS:
brew install ollama

# Linux:
curl -fsSL https://ollama.com/install.sh | sh
```

### Step 3: Setup Project
```bash
# Navigate to project folder
cd ai_humanizer

# Install dependencies
pip install -r requirements.txt

# Download NLTK data
python -c "import nltk; nltk.download('punkt_tab'); nltk.download('words'); nltk.download('averaged_perceptron_tagger'); nltk.download('punkt')"

# Pull phi3 model (3.8 GB, one-time download)
ollama pull phi3
```

### Step 4: Run Application
```bash
# Start Ollama (if not running)
ollama serve

# Run the analyzer
streamlit run ai_humanizer.py
```

The app will open in your browser at `http://localhost:8501`

## Usage Examples 📝

### Check AI Detection
1. Paste your text in the input box
2. Select "AI Detection" from sidebar
3. Click "Analyze Text"
4. Review highlighted sections (🔴 = high AI, 🟢 = low AI)
5. Click on flagged lines to see exact triggers

### Humanize Text
1. Paste AI-generated text
2. Click "Humanize Text" button
3. Compare before/after scores
4. Copy the humanized version

### Check Citations
1. Select "Citation Analysis"
2. Paste your paper
3. Review citation style consistency
4. Fix any uncited claims

## Understanding Results 📊

### AI Detection Scores

| Score | Risk Level | Action |
|-------|-----------|--------|
| 0-45% | 🟢 Low | Good to go |
| 45-70% | 🟠 Moderate | Consider rewriting |
| 70-100% | 🔴 High | Rewrite recommended |

### Highlighted Text Colors

- 🔴 **Red highlight**: High severity trigger
- 🟠 **Orange highlight**: Medium severity trigger  
- 🟡 **Yellow highlight**: Low severity trigger

### Common Triggers

| Trigger | Example | Fix |
|---------|---------|-----|
| 🔗 Transition | "furthermore", "therefore" | Use simpler words |
| 🎯 Passive | "was conducted", "is shown" | Use active voice |
| 📝 Formulaic | "it is important to note" | Remove or rephrase |
| 📐 Structure | Perfect sentences | Add variation |

## Troubleshooting 🔧

### "Ollama connection failed"
```bash
# Start Ollama
ollama serve

# Test connection
ollama list
```

### "NLTK data not found"
```bash
# Re-download NLTK data
python -c "import nltk; nltk.download('all')"
```

### App runs slowly
- Close other applications
- Use smaller text chunks (< 2000 words)
- Ensure SSD storage
- Check RAM usage (need 4GB+ free)

### High AI false positives
- Academic writing naturally triggers some patterns
- Review highlighted triggers, not just scores
- Use as guidance, not absolute judgment
- Check confidence scores (> 0.7 = reliable)

## Tips for Best Results 💡

### To Pass AI Detection:
1. **Vary sentence length** - Mix short (5-10 words) and long (25-40 words)
2. **Use active voice** - "We conducted" vs "It was conducted"
3. **Add personal voice** - Include your perspective
4. **Avoid formulaic phrases** - Remove "it is important to note"
5. **Use contractions** - "don't", "can't" (where appropriate)
6. **Add specific examples** - Concrete details

### Before Submission:
- [ ] Human Score > 70%
- [ ] No 🔴 high-risk lines
- [ ] Citations consistent
- [ ] Writing Quality > 70
- [ ] Manual review completed

## Commands Reference

```bash
# Check Python version
python --version

# Check pip
pip --version

# Install dependencies
pip install -r requirements.txt

# Update dependencies
pip install -r requirements.txt --upgrade

# List Ollama models
ollama list

# Pull phi3 model
ollama pull phi3

# Start Ollama
ollama serve

# Run Streamlit app
streamlit run ai_humanizer.py

# Download NLTK data
python -c "import nltk; nltk.download('punkt_tab')"
```

## File Structure

```
ai_humanizer/
├── ai_humanizer.py          # Main application
├── requirements.txt          # Python dependencies
├── README.md                 # Full documentation
├── SYSTEM_REQUIREMENTS.md    # Detailed requirements
├── QUICK_START.md           # This file
├── human/                    # Human model data
└── screenshots/              # Example images
```

## Next Steps

1. ✅ Complete setup using this guide
2. 📖 Read README.md for detailed features
3. 📊 Check SYSTEM_REQUIREMENTS.md for hardware specs
4. 🚀 Start analyzing your papers!

---

**Need Help?** Check README.md for full documentation or SYSTEM_REQUIREMENTS.md for detailed specs.

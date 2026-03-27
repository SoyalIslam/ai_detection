# System Requirements

## Minimum Requirements 💻

### Hardware
- **CPU**: Intel Core i3 / AMD Ryzen 3 (4 cores) or equivalent
- **RAM**: 8 GB (16 GB recommended for better performance)
- **Storage**: 5 GB free space
- **GPU**: Not required (CPU-only inference)

### Software
- **Operating System**: Windows 10 / macOS 10.15 / Linux (Ubuntu 18.04+)
- **Python**: 3.8 or higher (3.10+ recommended)
- **Internet**: Required for initial setup and NLTK downloads

### Ollama Requirements
- **Ollama**: Version 0.1.0 or higher
- **Model**: phi3 (3.8GB) - automatically downloaded on first run
- **RAM for Model**: 4 GB minimum for phi3 model

## Recommended Requirements ⭐

### Hardware
- **CPU**: Intel Core i5 / AMD Ryzen 5 (6+ cores)
- **RAM**: 16 GB
- **Storage**: 10 GB free space (SSD recommended)
- **GPU**: Optional (NVIDIA GPU with 4GB VRAM for faster inference)

### Software
- **Python**: 3.10 or 3.11
- **Ollama**: Latest version
- **Model**: phi3 or llama3 for better quality

## Installation Steps 📥

### 1. Install Python

**Windows:**
```bash
# Download from python.org or use winget
winget install Python.Python.3.11
```

**macOS:**
```bash
# Using Homebrew
brew install python@3.11
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip
```

### 2. Install Ollama

**Windows:**
- Download from: https://ollama.com/download/windows
- Run installer
- Ollama will run automatically

**macOS:**
```bash
brew install ollama
ollama serve
```

**Linux:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama serve
```

### 3. Setup Project

```bash
# Navigate to project directory
cd /run/media/gaffer/Gaffer/sudharja/ai_humanizer

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Download NLTK data
python -c "import nltk; nltk.download('punkt_tab'); nltk.download('words'); nltk.download('averaged_perceptron_tagger'); nltk.download('universal_tagset'); nltk.download('punkt')"

# Pull phi3 model
ollama pull phi3

# Run the application
streamlit run ai_humanizer.py
```

## Performance Expectations ⚡

### Analysis Speed (Approximate)

| Text Length | AI Detection | Full Analysis |
|-------------|--------------|---------------|
| 500 words   | 2-5 seconds  | 5-10 seconds  |
| 1000 words  | 5-10 seconds | 10-20 seconds |
| 5000 words  | 20-30 seconds| 30-60 seconds |

### Humanization Speed

| Text Length | Time (phi3 on CPU) | Time (with GPU) |
|-------------|-------------------|-----------------|
| 500 words   | 10-20 seconds     | 5-10 seconds    |
| 1000 words  | 20-40 seconds     | 10-20 seconds   |
| 5000 words  | 2-5 minutes       | 1-2 minutes     |

## Troubleshooting 🔧

### Common Issues

#### 1. "Ollama connection failed"
```bash
# Check if Ollama is running
ollama list

# Start Ollama service
ollama serve

# Verify phi3 model is installed
ollama run phi3
```

#### 2. "NLTK download failed"
```bash
# Download manually in Python
python
>>> import nltk
>>> nltk.download('punkt_tab')
>>> nltk.download('words')
>>> nltk.download('averaged_perceptron_tagger')
>>> nltk.download('universal_tagset')
>>> nltk.download('punkt')
```

#### 3. "Out of memory" errors
- Close other applications
- Reduce text length (analyze in chunks)
- Increase system RAM if possible
- Use swap space (Linux)

#### 4. Slow performance
- Use SSD storage
- Close unnecessary applications
- Consider GPU acceleration
- Analyze text in smaller sections

## Resource Usage 📊

### Memory Usage
- **Base Application**: ~200 MB
- **NLTK Data**: ~100 MB
- **Ollama (phi3)**: ~4 GB during inference
- **Total**: ~4.3 GB RAM

### Disk Space
- **Python + Dependencies**: ~1 GB
- **NLTK Data**: ~500 MB
- **Ollama + phi3 Model**: ~4 GB
- **Total**: ~5.5 GB

### CPU Usage
- **Idle**: < 5%
- **During Analysis**: 20-50%
- **During Humanization**: 80-100% (temporary)

## Optional Enhancements 🚀

### For Better Performance
1. **GPU Acceleration** (NVIDIA)
   - Install CUDA-enabled Ollama
   - Requires NVIDIA GPU with 4GB+ VRAM
   - 2-3x faster inference

2. **More RAM**
   - Upgrade to 32 GB for large documents
   - Better multitasking

3. **SSD Storage**
   - Faster model loading
   - Quicker application startup

### For Better Quality
1. **Upgrade Model**
   ```bash
   # Try llama3 for better quality (requires more resources)
   ollama pull llama3
   # Update code to use "llama3" instead of "phi3"
   ```

2. **Increase Context**
   - phi3: 4K context
   - llama3: 8K context
   - Better for long documents

## Cloud Alternatives ☁️

If local resources are insufficient:

### Google Colab (Free)
```python
# Install in Colab
!pip install streamlit nltk requests
!nltk.download('punkt_tab')
!nltk.download('words')

# Run with ngrok for web access
!npm install -g localtunnel
!streamlit run ai_humanizer.py &
```

### RunPod / Vast.ai
- Rent GPU server (~$0.20-0.50/hour)
- Install Ollama + dependencies
- Access via web browser

## Comparison with Online Tools 📈

| Feature | This Tool | GPTZero | Turnitin |
|---------|-----------|---------|----------|
| Cost | Free | $10-20/mo | $ institution |
| Privacy | ✅ Local | ❌ Cloud | ❌ Cloud |
| Speed | Medium | Fast | Slow |
| Accuracy | Good | Very Good | Excellent |
| Plagiarism | Basic | No | Yes |
| Citations | Yes | No | Yes |
| Customization | Full | Limited | None |

## Support & Resources 📚

### Documentation
- [Streamlit Docs](https://docs.streamlit.io)
- [Ollama Docs](https://ollama.com/help)
- [NLTK Docs](https://www.nltk.org)

### Community
- [GitHub Issues](https://github.com/your-repo/issues)
- [Stack Overflow](https://stackoverflow.com/questions/tagged/streamlit)

### Updates
- Check for new phi3 versions: `ollama pull phi3`
- Update Python packages: `pip install -r requirements.txt --upgrade`

---

**Last Updated**: March 2025  
**Tested On**: Python 3.11, Ollama 0.1.40, Ubuntu 22.04

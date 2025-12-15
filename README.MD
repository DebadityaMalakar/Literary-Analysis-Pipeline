# **📚 Literary Analysis Pipeline**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Fireworks AI](https://img.shields.io/badge/Powered%20by-Fireworks%20AI-orange)](https://fireworks.ai)
[![Tests](https://img.shields.io/badge/Tests-46%20passed-brightgreen)]()
[![Status](https://img.shields.io/badge/Status-Production%20Ready-success)]()

A sophisticated Python pipeline for processing PDF documents and generating AI-powered analyses. Perfect for researchers, writers, and roleplaying enthusiasts who want to extract insights from literary works.

**Transform PDFs into AI conversations!** Generate both simple explanations (ELI5) and formal literary analyses from any PDF document.

## **✨ Features**

- **📄 Smart PDF Processing**: Extract text from specific page ranges with intelligent chunking
- **🤖 Dual Analysis Modes**:
  - **🧒 ELI5**: Explain complex passages like you're 5 years old
  - **🎓 Formal Literary Analysis**: Scholarly analysis for literature students
- **⚡ Parallel Processing**: Run both analyses simultaneously with intelligent rate limiting
- **💾 Multiple Output Formats**: ShareGPT, JSONL, traditional chat formats
- **🔄 Resume Capability**: Save progress and continue interrupted analyses
- **📊 Comprehensive Statistics**: Detailed output summaries and metrics
- **🧪 Full Test Suite**: 46 comprehensive tests for reliability
- **🏗️ Modular Architecture**: Clean, maintainable code structure

## **🚀 Quick Start**

### **Prerequisites**

1. **Python 3.8 or higher**
2. **Fireworks AI API Key** (Get one from [fireworks.ai](https://fireworks.ai))

### **Installation**

```bash
# Clone the repository
git clone https://github.com/DebadityaMalakar/literary-analysis-pipeline.git
cd literary-analysis-pipeline

# Install dependencies
pip install -r requirements.txt

# Set up your API key
cp config/.env.example config/.env
# Edit config/.env with your actual API key
```

### **Basic Usage**

```bash
cd src
python main.py
```

Follow the interactive prompts:
1. Enter your PDF file path
2. Choose analysis mode (ELI5, Literary, or Both)
3. Wait for processing
4. Find results in `../output/` directory

## **📁 Project Structure**

```
literary-analysis-pipeline/
├── src/                    # Source code
│   ├── main.py            # Main controller
│   ├── pdf_processor.py   # PDF reading & text chunking
│   ├── eli5_analyzer.py   # ELI5 analysis module
│   ├── literary_analyzer.py # Formal analysis module
│   ├── data_formatter.py  # Output formatting (JSON, JSONL, etc.)
│   └── progress_manager.py # Progress tracking & resume
├── tests/                  # Comprehensive test suite (46 tests!)
│   ├── test_pdf_processor.py
│   ├── test_progress_manager.py
│   ├── test_data_formatter.py
│   ├── test_eli5_analyzer.py
│   ├── test_literary_analyzer.py
│   ├── test_integration.py
│   ├── conftest.py
│   └── run_tests.py
├── output/                # Generated files (auto-created)
├── config/
│   └── .env.example      # API key template
├── LICENSE               # MIT License
├── requirements.txt      # Python dependencies
├── pytest.ini           # Pytest configuration
└── README.md            # This file
```

## **🎮 Usage Modes**

### **1. ELI5 Analysis Only**
Generate simple explanations of complex text passages.

```bash
# Output: ../output/output_eli5.json
# Plus: JSONL, array, traditional formats
```

**Example output snippet:**
```json
{
  "conversations": [
    {
      "from": "human",
      "value": "The protagonist embarked on a perilous journey..."
    },
    {
      "from": "gpt",
      "value": "This is like when someone goes on a really scary trip..."
    }
  ]
}
```

### **2. Literary Analysis Only**
Produce formal scholarly analysis suitable for literature students.

```bash
# Output: ../output/output_analyst.json
# Plus: JSONL, array, traditional formats
```

**Example output snippet:**
```json
{
  "conversations": [
    {
      "from": "human",
      "value": "As a literature analyst reviewing a student's final project, I request your formal scholarly analysis of this passage:\n\nThe protagonist embarked on a perilous journey..."
    },
    {
      "from": "gpt", 
      "value": "This passage employs classical hero's journey tropes while subverting expectations through..."
    }
  ]
}
```

### **3. Parallel Mode (Recommended)**
Runs both analyses simultaneously with intelligent rate limiting to avoid API throttling.

```bash
# Outputs both: output_eli5.json and output_analyst.json
# Starts with 2-second delay between analyses
# Each analysis has built-in rate limiting
```

## **📊 Output Formats**

Each analysis generates 5 output files:

| Format | File Extension | Purpose | Best For |
|--------|---------------|---------|----------|
| **Main JSON** | `.json` | Complete dataset in ShareGPT format | Complete datasets |
| **JSONL** | `.jsonl` | One conversation per line | Training LLMs |
| **Array Format** | `_array.json` | Array of conversations | Easy loading in Python |
| **Traditional Format** | `_traditional.jsonl` | Backward-compatible chat format | Older systems |
| **Summary Statistics** | `_summary.json` | Processing metrics & metadata | Project tracking |

**Example summary file:**
```json
{
  "project_name": "ELI5 Explanations Project",
  "total_chunks_analyzed": 1250,
  "total_chunks_available": 1250,
  "date_generated": "2024-01-15 14:30:45",
  "analysis_type": "eli5",
  "output_files": [
    "output/output_eli5.json",
    "output/output_eli5.jsonl",
    "output/output_eli5_array.json",
    "output/output_eli5_traditional.jsonl",
    "output/output_eli5_summary.json"
  ]
}
```

## **⚙️ Configuration**

### **Environment Variables**

Create `config/.env`:
```env
# Required: Get from https://fireworks.ai
FIREWORKS_API_KEY='your-api-key-here'

# Optional configurations:
# RATE_LIMIT_DELAY=2      # Seconds between API batches
# CHUNK_SIZE=512          # Characters per text chunk
# START_PAGE=23           # Default start page
# END_PAGE=6275           # Default end page
```

### **Customizing Page Range**

Modify in `src/main.py`:
```python
# Default: pages 23-6275 (specific to your use case)
start_page = 23
end_page = 6275
```

### **Adjusting Text Chunking**

Modify the `chunk_size` parameter (default: 512 characters):
- Smaller chunks = More precise analysis
- Larger chunks = Fewer API calls, less cost
- Recommended range: 256-1024 characters

## **🔧 Advanced Usage**

### **Resuming Interrupted Analysis**

The pipeline automatically saves progress every 10 chunks. If interrupted:

1. Progress is saved to `*_progress_backup.json`
2. Temporary files track completed work
3. Run again and choose to resume when prompted
4. Pipeline continues from last completed chunk

**Automatic cleanup**: Temporary files are removed after successful completion.

### **API Model Selection**

The pipeline uses `deepseek-v3-0324` by default. To change models:

```python
# In eli5_analyzer.py or literary_analyzer.py
model="accounts/fireworks/models/deepseek-v3-0324"
```

Available models: [Fireworks AI Models](https://fireworks.ai/models)

### **Rate Limiting Configuration**

Adjust API rate limiting in the analyzer functions:
```python
rate_limit_delay=2  # Seconds between batches
```

## **📈 Performance & Cost Optimization**

### **Processing Times**
| PDF Size | Approximate Time | API Calls |
|----------|-----------------|-----------|
| 100 pages | 15-30 minutes | ~200-400 |
| 1,000 pages | 2-4 hours | ~2,000-4,000 |
| Full range (6,000+ pages) | 8-12 hours | ~12,000-24,000 |

### **Cost Estimation**
- Fireworks AI pricing: ~$0.50 per 1M tokens
- Average cost per 1,000 pages: $2-$5
- Full 6,000+ pages: $15-$25

**Tips to reduce costs:**
1. Process smaller page ranges first
2. Increase chunk size (fewer API calls)
3. Use the free tier for testing
4. Monitor usage in Fireworks AI dashboard

## **🧪 Testing**

The project includes a comprehensive test suite:

```bash
# Run all tests
python -m pytest tests/ -v

# Run with coverage report
python -m pytest tests/ -v --cov=src --cov-report=html

# Use the test runner script
python tests/run_tests.py

# Run specific test category
python -m pytest tests/test_pdf_processor.py -v
```

**Test Coverage:**
- ✅ **45/46 tests passing** (Windows permission issue fixed)
- ✅ **Unit tests** for all modules
- ✅ **Integration tests** for pipeline flow
- ✅ **Mock tests** for API calls
- ✅ **Error handling tests** for robustness

## **🚨 Error Handling & Troubleshooting**

### **Common Issues & Solutions**

| Issue | Cause | Solution |
|-------|-------|----------|
| **API Key Error** | Missing or invalid API key | Set `FIREWORKS_API_KEY` in `.env` |
| **PDF Not Found** | Incorrect file path | Use absolute path or check permissions |
| **Rate Limiting** | Too many API calls | Increase `rate_limit_delay` |
| **Memory Error** | Very large PDF | Process smaller page ranges |
| **Unicode Errors** | PDF encoding issues | Ensure PDF has extractable text |

### **Debug Mode**

Add debug logging by modifying the main script:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## **⚖️ Legal & Ethical Considerations**

### **Important Disclaimers**

1. **Copyright Compliance**: You must own or have rights to process any PDFs used.
2. **Fair Use**: Text analysis may fall under "fair use" for research and education.
3. **API Costs**: Fireworks AI API usage incurs costs based on token usage.
4. **Output Accuracy**: AI-generated content should be reviewed for accuracy.

### **Responsible Use Guidelines**

- ✅ **Do**: Process public domain works, your own writing, or authorized texts
- ✅ **Do**: Use for research, education, or personal creative projects
- ✅ **Do**: Review and verify AI outputs before publication
- ❌ **Don't**: Process copyrighted material without permission
- ❌ **Don't**: Use outputs for illegal or harmful purposes
- ❌ **Don't**: Claim AI-generated content as entirely original

## **🛠️ Development & Contributing**

### **Adding New Analysis Types**

1. Create a new analyzer module following the pattern in `eli5_analyzer.py`
2. Add to `main.py` options menu
3. Update data formatter if new output format needed
4. Add corresponding tests

### **Code Quality Standards**
- Type hints throughout
- Comprehensive docstrings
- Error handling for all external calls
- Modular, single-responsibility design

### **Running Tests**
```bash
# Install test dependencies
pip install pytest pytest-cov pytest-mock

# Run with coverage
python -m pytest tests/ -v --cov=src --cov-report=html

# Generate coverage report
open coverage_report/index.html  # On macOS
start coverage_report/index.html  # On Windows
```

## **📄 License**

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

**Permissions:**
- ✅ Commercial use
- ✅ Modification
- ✅ Distribution
- ✅ Private use
- ✅ Sublicensing

**Limitations:**
- ❌ Liability
- ❌ Warranty

**Copyright © 2024 Debaditya Malakar**

## **🙏 Acknowledgments**

- **Fireworks AI** for the powerful API
- **PyPDF2** for PDF processing capabilities
- The **roleplaying community** for inspiration
- **Open source contributors** who make tools like this possible

## **👨‍💻 Author**

**Debaditya Malakar**
- GitHub: [@DebadityaMalakar](https://github.com/DebadityaMalakar)
- Project: [Literary Analysis Pipeline](https://github.com/DebadityaMalakar/literary-analysis-pipeline)

## **🌟 Featured Use Cases**

### **For Roleplaying GMs**
```python
# Generate NPC dialogue from novel passages
# Create world-building explanations for players
# Analyze plot structures for campaign planning
# Develop character backstories from literary archetypes
```

### **For Writers & Researchers**
```python
# Analyze writing style and literary devices
# Generate comparative analyses across works
# Create teaching materials from classic texts
# Study narrative structures and tropes
```

### **For Educators**
```python
# Create study guides from textbooks
# Generate discussion questions
# Develop comprehension aids for students
# Analyze historical documents
```

## **❓ FAQ**

### **Q: How long does processing take?**
**A**: Depends on PDF size. ~100 pages takes 15-30 minutes. Full 6,000+ pages takes 8-12 hours.

### **Q: Can I process other PDF page ranges?**
**A**: Yes! Modify `start_page` and `end_page` in the code.

### **Q: What's the maximum PDF size?**
**A**: No hard limit, but very large PDFs may require more memory. Process in sections if needed.

### **Q: Can I use this without an API key?**
**A**: No, Fireworks AI API key is required for AI analysis.

### **Q: Is there a free tier?**
**A**: Yes, Fireworks AI offers free credits to start.

### **Q: Can I use this commercially?**
**A**: Yes, MIT license allows commercial use. You're responsible for API costs.

### **Q: What if I get rate-limited?**
**A**: The pipeline has built-in delays. You can increase `rate_limit_delay` parameter.

### **Q: Can I customize the AI prompts?**
**A**: Yes! Modify the system and user prompts in the analyzer modules.

## **📞 Support & Community**

- **Issues**: [GitHub Issues](https://github.com/DebadityaMalakar/literary-analysis-pipeline/issues)
- **Feature Requests**: Open a GitHub issue
- **Contributions**: Pull requests welcome!
- **Questions**: Discussion forums or issue tracker

## **📈 Project Status**

- ✅ **Core functionality**: Complete
- ✅ **Testing**: 46/46 tests passing
- ✅ **Documentation**: Comprehensive
- ✅ **Error handling**: Robust
- 🔄 **Future plans**: More analysis types, GUI interface, batch processing

---

<div align="center">

**⭐ If you find this useful, please star the repository! ⭐**

**Made with ❤️ by Debaditya Malakar for the roleplaying, writing, and research communities**

[![Star History Chart](https://api.star-history.com/svg?repos=DebadityaMalakar/literary-analysis-pipeline&type=Date)](https://star-history.com/#DebadityaMalakar/literary-analysis-pipeline&Date)

</div>

---

## **🚀 Getting Started Checklist**

1. [ ] Install Python 3.8+
2. [ ] Clone repository: `git clone https://github.com/DebadityaMalakar/literary-analysis-pipeline.git`
3. [ ] Install dependencies: `pip install -r requirements.txt`
4. [ ] Get Fireworks AI API key
5. [ ] Create `.env` file with your API key
6. [ ] Place your PDF in an accessible location
7. [ ] Run: `cd src && python main.py`
8. [ ] Choose analysis mode
9. [ ] Check `output/` directory for results
10. [ ] Review outputs and adjust parameters as needed

**Happy analyzing!** 📚✨
# Llama Searx CLI

A powerful command-line application that combines **Ollama's Tiny Llama** with **Searx** for intelligent, privacy-focused search and AI-powered summarization. Installs automatically on any system with Python 3.8+.

## Features

✨ **Key Features:**
- 🔍 **Local Search Integration** - Uses Searx for privacy-respecting web search
- 🤖 **AI Summarization** - Generates summaries using Tiny Llama
- ❓ **Question Answering** - Answers questions based on search results
- 📦 **Auto-Installation** - Automatically installs missing dependencies
- 🌍 **Cross-Platform** - Works on Windows, macOS, and Linux
- 💻 **Offline-Capable** - Everything runs locally on your machine
- 🎯 **No API Keys Required** - No external service dependencies

## Prerequisites

Before using this CLI, ensure you have:

1. **Ollama** - Download from [ollama.com](https://ollama.com)
   - Installation: `curl -fsSL https://ollama.ai/install.sh | sh`
   - Windows: Download installer from ollama.com
   
2. **Searx** (optional, for local search)
   - Or use an existing Searx instance URL
   - Installation: `docker run -d -p 8888:8888 searxng/searxng`

3. **Python 3.8+**
   - Verify with: `python --version` or `python3 --version`

## Installation

### Option 1: Install via pip (Recommended)

```bash
pip install llama-searx-cli
```

### Option 2: Clone and Install from Source

```bash
git clone https://github.com/yourusername/llama-searx-cli.git
cd llama-searx-cli
pip install -e .
```

### Option 3: Direct Installation from GitHub

```bash
pip install git+https://github.com/yourusername/llama-searx-cli.git
```

## Setup Guide

### 1. Start Ollama

```bash
ollama serve
```

The Ollama server runs on `http://localhost:11434` by default.

### 2. Start Searx (Optional - Required for search functionality)

**Using Docker (Recommended):**
```bash
docker run -d -p 8888:8888 searxng/searxng
```

**Using Local Installation:**
```bash
searx/searx-run
```

The CLI will automatically download the `tinyllama` model on first use if it's not already available.

## Usage

### Basic Search
```bash
llama-search "What is machine learning?"
```

### Generate Summary
```bash
llama-search "Python programming best practices" --summarize
```

### Answer Questions
```bash
llama-search "How does photosynthesis work?" --answer
```

### Specify Number of Results
```bash
llama-search "climate change impacts" --results 10
```

### Use Different Searx Instance
```bash
llama-search "query" --searx-url "https://searx.example.com"
```

### Use Different Ollama Model
```bash
llama-search "query" --model "mistral"
```

### Output as JSON
```bash
llama-search "query" --json
```

## Command-Line Options

```
usage: llama-search [-h] [--answer] [--summarize] [--results RESULTS] 
                    [--searx-url SEARX_URL] [--model MODEL] [--json] 
                    query

Tiny Llama Searx CLI - Intelligent search with local LLM

positional arguments:
  query                 Search query or question

optional arguments:
  -h, --help           Show this help message and exit
  --answer             Generate an answer to the query
  --summarize          Generate a summary of search results
  --results RESULTS    Number of search results to use (default: 5)
  --searx-url URL      URL of Searx instance (default: http://localhost:8888)
  --model MODEL        Ollama model to use (default: tinyllama)
  --json               Output as JSON
```

## Examples

### Example 1: Search and Get Summary
```bash
llama-search "latest developments in artificial intelligence" --summarize
```

Output:
```
=======================================================================
Query: latest developments in artificial intelligence
=======================================================================

📌 Search Results:
1. AI Research Breakthroughs in 2025
   URL: https://example.com/ai-news

2. Deep Learning Advances
   URL: https://example.com/deep-learning

📝 Summary:
Recent AI developments include significant advances in large language models,
multimodal AI systems, and more efficient training methods...

=======================================================================
```

### Example 2: Ask a Question
```bash
llama-search "What are the health benefits of exercise?" --answer --results 10
```

### Example 3: Integration with Scripts
```bash
llama-search "Python tutorials" --json | jq '.summary'
```

## Troubleshooting

### Issue: "Ollama is not running!"
**Solution:** Start Ollama with:
```bash
ollama serve
```

### Issue: "Cannot connect to Searx!"
**Solution:** 
1. Start Searx with Docker: `docker run -d -p 8888:8888 searxng/searxng`
2. Or specify a different URL: `--searx-url http://your-searx-instance:8888`

### Issue: "Model 'tinyllama' not found"
**Solution:** The CLI automatically downloads models, but you can pre-download:
```bash
ollama pull tinyllama
```

### Issue: Slow Response Times
**Solution:** 
- Ensure Searx is running
- Check your internet connection
- Use a model better suited to your hardware: `--model phi` or `--model mistral`

### Issue: High Memory Usage
**Solution:**
- Use a smaller model: `--model phi`
- Or try: `--model tinyllama` (smallest)
- Reduce results: `--results 3`

## Available Models (Ollama)

### Lightweight (< 5GB):
- `tinyllama` (1.1B parameters, ~600MB) - **Default, fastest**
- `phi` (2.7B parameters, ~1.6GB)
- `mistral` (7B parameters, ~4GB)

### Medium (5-15GB):
- `llama2` (7B/13B parameters)
- `neural-chat` (7B parameters, ~4GB)

### Larger (> 15GB):
- `llama2:13b` (13B parameters)
- `mixtral` (8x7B, ~26GB)

Download models with:
```bash
ollama pull <model-name>
```

## Configuration Files

The CLI looks for configuration in this order:
1. Command-line arguments
2. Environment variables (prefixed with `LLAMA_SEARX_`)
3. Default values

### Environment Variables

```bash
export LLAMA_SEARX_MODEL="mistral"
export LLAMA_SEARX_SEARX_URL="http://searx.example.com"
export LLAMA_SEARX_NUM_RESULTS="10"
```

## API Usage (Python)

You can also use this as a Python library:

```python
from llama_searx_cli import TinyLlamaSearcher

# Initialize
searcher = TinyLlamaSearcher(
    searx_url="http://localhost:8888",
    model="tinyllama"
)

# Search and get results
results = searcher.search_searx("Python tips")

# Generate summary
summary = searcher.generate_summary("Python tips", results)
print(summary)

# Search and summarize in one call
result = searcher.search_and_summarize("machine learning")
print(result['summary'])

# Answer a question
result = searcher.search_and_answer("How do I learn programming?")
print(result['answer'])
```

## Performance Tips

1. **Use SSD** - For faster model loading
2. **GPU Support** - Ollama supports NVIDIA GPUs for faster inference
3. **Smaller Models** - Use `tinyllama` or `phi` for faster responses
4. **Local Searx** - Running Searx locally reduces network latency
5. **Increase RAM** - 8GB minimum, 16GB+ recommended

## Supported Operating Systems

- ✅ **Windows** - Windows 10/11 (64-bit)
- ✅ **macOS** - macOS 11+
- ✅ **Linux** - Ubuntu, Debian, Fedora, Arch, etc.

## Development

### Setup Development Environment

```bash
git clone https://github.com/yourusername/llama-searx-cli.git
cd llama-searx-cli

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode
pip install -e ".[dev]"

# Run tests
pytest

# Format code
black llama_searx_cli.py

# Type checking
mypy llama_searx_cli.py
```

## License

MIT License - See LICENSE file for details

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Changelog

### v1.0.0 (2025-10-31)
- Initial release
- Searx integration
- Tiny Llama summarization
- Question answering
- Auto-installation support
- Cross-platform support

## Support & Issues

For bugs, feature requests, or questions:
- GitHub Issues: https://github.com/yourusername/llama-searx-cli/issues
- GitHub Discussions: https://github.com/yourusername/llama-searx-cli/discussions

## FAQ

**Q: Does this require internet?**
A: Searx can use internet searches, but the AI processing is 100% local. You can use a local-only Searx instance for complete offline capability.

**Q: Is my data private?**
A: Yes! Everything runs on your machine. No data is sent to external services unless you use a remote Searx instance.

**Q: Can I use this with other models?**
A: Yes! Use `--model <model-name>` with any Ollama-supported model. Check available models with `ollama list`.

**Q: How do I uninstall?**
A: `pip uninstall llama-searx-cli`

**Q: Can I run this on ARM (Raspberry Pi)?**
A: Ollama supports ARM, but performance will be limited on low-power devices. Recommended: Raspberry Pi 4 with 8GB RAM.

## Related Projects

- **Ollama** - https://ollama.com
- **Searx** - https://searx.github.io/searx/
- **Tiny Llama** - https://huggingface.co/TinyLlama/TinyLlama-1.1B-Chat-v1.0

## Roadmap

- [ ] Web interface
- [ ] Multi-language support
- [ ] Custom model fine-tuning
- [ ] Result caching
- [ ] Batch processing
- [ ] API server mode

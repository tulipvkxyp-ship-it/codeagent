# 🤖 CodeAgent

<div align="center">

[![Python Version](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![CI Status](https://github.com/yourusername/codeagent/actions/workflows/ci.yml/badge.svg)](https://github.com/yourusername/codeagent/actions)
[![Code Style: Black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

**AI-Driven Automated Code Review & Refactoring System**

*Multi-Agent Collaboration • Long-Chain Reasoning • Closed-Loop Verification*

</div>

---

## 🎯 Overview

CodeAgent is an AI-powered code analysis system that uses **multi-agent collaboration** to automatically detect technical debt, generate refactoring proposals, and validate changes through automated testing.

### Key Features

- 🔍 **Smart Code Scanning**: AST-based analysis for complexity, code smells, and duplication
- 🤖 **Multi-Agent Architecture**: Three specialized agents working together
- 💡 **AI-Powered Refactoring**: LLM-driven code improvement suggestions
- ✅ **Closed-Loop Validation**: Automated testing to verify changes
- 📊 **Rich Reporting**: Detailed reports in Markdown, JSON, or HTML

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    CodeAgent System                      │
├─────────────┬─────────────┬─────────────────────────────┤
│  Agent 1    │  Agent 2    │  Agent 3                    │
│  Scanner    │  Refactor   │  Validator                  │
│  代码扫描    │  重构生成    │  测试验证                    │
├─────────────┴─────────────┴─────────────────────────────┤
│              Multi-Agent Orchestrator                    │
├─────────────────────────────────────────────────────────┤
│              LLM Provider (Claude/GPT/MiMo)             │
└─────────────────────────────────────────────────────────┘
```

### Three Core Agents

| Agent | Responsibility | Input | Output |
|-------|---------------|-------|--------|
| **Scanner** | Analyze code for issues | Codebase path | Issues with severity scores |
| **Refactor** | Generate improvement proposals | Scanner output | Refactoring suggestions |
| **Validator** | Verify changes with tests | Refactored code | Test results & validation |

---

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/codeagent.git
cd codeagent

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -e .
```

### Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your API keys
# LLM_PROVIDER=claude
# ANTHROPIC_API_KEY=your_api_key_here
```

### Basic Usage

```bash
# Analyze a codebase
codeagent analyze --path ./your_project

# Scan only (no refactoring)
codeagent scan --path ./your_project

# Refactor with dry-run
codeagent refactor --path ./your_project --dry-run

# Run demo
python examples/demo.py
```

---

## 📖 Usage Examples

### Python API

```python
from codeagent import Orchestrator, Config

# Load configuration
config = Config.from_env()

# Create orchestrator
orchestrator = Orchestrator(config)

# Run analysis
result = orchestrator.run("./your_project")

print(f"Issues found: {result.total_issues}")
print(f"Suggestions: {result.total_suggestions}")
print(f"Tests passed: {result.tests_passed}/{result.total_tests}")
```

### Command Line Interface

```bash
# Full analysis pipeline
codeagent analyze --path ./src --output ./reports --format markdown

# Scan with verbose output
codeagent scan --path ./src --verbose

# Refactor and apply changes
codeagent refactor --path ./src

# Show version
codeagent version
```

---

## 📊 Sample Output

### Console Output

```
🤖 CodeAgent - AI-Driven Code Review & Refactoring System

Analyzing codebase: /path/to/your/project

Scanner Agent: Analyzing codebase... [████████████████████████████] 100%
Refactor Agent: Generating proposals... [████████████████████████████] 100%
Validator Agent: Running tests... [████████████████████████████] 100%

✓ Analysis Complete!

Report saved to: ./reports/codeagent_report_20240115_143022.md
Issues found: 42
Refactoring suggestions: 15
Tests validated: 28/30
```

### Report Preview

| Metric | Value |
|--------|-------|
| Total Issues Found | 42 |
| Refactoring Suggestions | 15 |
| Tests Passed | 28/30 |
| Execution Time | 45.2s |

---

## 🔧 Supported LLM Providers

| Provider | Models | Status |
|----------|--------|--------|
| **Claude** (Anthropic) | claude-3-opus, claude-3-sonnet | ✅ Supported |
| **GPT** (OpenAI) | gpt-4-turbo, gpt-4 | ✅ Supported |
| **MiMo** (Xiaomi) | MiMo series | ✅ Supported |

---

## 📁 Project Structure

```
codeagent/
├── src/
│   └── codeagent/
│       ├── agents/          # Multi-agent system
│       │   ├── scanner.py   # Code scanning agent
│       │   ├── refactor.py  # Refactoring agent
│       │   └── validator.py # Test validation agent
│       ├── analyzers/       # Static analysis tools
│       │   ├── complexity.py
│       │   ├── smells.py
│       │   └── duplication.py
│       ├── llm/             # LLM integration
│       │   └── provider.py
│       └── utils/           # Utilities
│           ├── parser.py
│           └── reporter.py
├── tests/                   # Test suite
├── examples/                # Usage examples
└── docs/                    # Documentation
```

---

## 🧪 Testing

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=codeagent --cov-report=html

# Run specific test
pytest tests/test_scanner.py -v
```

---

## 📚 Documentation

- [Architecture Guide](docs/architecture.md) - Detailed system design
- [API Reference](docs/api.md) - Complete API documentation
- [Examples](docs/examples.md) - More usage examples

---

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- [Anthropic](https://www.anthropic.com/) for Claude API
- [OpenAI](https://openai.com/) for GPT API
- [Rich](https://github.com/Textualize/rich) for beautiful terminal output
- [Click](https://click.palletsprojects.com/) for CLI framework

---

## 📧 Contact

- **Issues**: [GitHub Issues](https://github.com/yourusername/codeagent/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/codeagent/discussions)

---

<div align="center">

**Made with ❤️ by the CodeAgent Team**

[⬆ Back to Top](#-codeagent)

</div>

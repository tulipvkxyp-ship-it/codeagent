# CodeAgent Examples

This document provides various examples of using CodeAgent for different scenarios.

## Table of Contents

1. [Basic Usage](#basic-usage)
2. [Python API](#python-api)
3. [Command Line Interface](#command-line-interface)
4. [Advanced Scenarios](#advanced-scenarios)
5. [Integration Examples](#integration-examples)

---

## Basic Usage

### Analyzing a Single File

```python
from codeagent import Orchestrator, Config

# Load configuration
config = Config.from_env()

# Create orchestrator
orchestrator = Orchestrator(config)

# Analyze a single file
result = orchestrator.run("./my_module.py")

print(f"Issues found: {result.total_issues}")
```

### Analyzing a Directory

```python
from pathlib import Path
from codeagent import Orchestrator, Config

config = Config.from_env()
orchestrator = Orchestrator(config)

# Analyze entire directory
result = orchestrator.run(Path("./src"))

# Print summary
print(f"Files scanned: {result.scanner_result['files_scanned']}")
print(f"Issues: {result.total_issues}")
print(f"Suggestions: {result.total_suggestions}")
```

---

## Python API

### Custom Configuration

```python
from codeagent import Config
from codeagent.config import LLMConfig, AnalysisConfig, OutputConfig

# Create custom configuration
config = Config(
    llm=LLMConfig(
        provider="claude",
        model="claude-3-opus-20240229",
        max_tokens_per_request=8192,
    ),
    analysis=AnalysisConfig(
        complexity_threshold=15,
        duplication_threshold=10,
        max_smell_severity="high",
    ),
    output=OutputConfig(
        report_format="html",
        output_dir="./custom_reports",
    ),
)

orchestrator = Orchestrator(config)
result = orchestrator.run("./my_project")
```

### Scan Only (No Refactoring)

```python
from codeagent import Orchestrator, Config

config = Config.from_env()
orchestrator = Orchestrator(config)

# Scan without refactoring
result = orchestrator.scan_only("./my_project")

print(f"Issues found: {result.total_issues}")

# Review issues
for issue in result.scanner_result['issues']:
    print(f"  {issue.severity}: {issue.description}")
    print(f"    File: {issue.file_path}:{issue.line_number}")
```

### Dry-Run Refactoring

```python
from codeagent import Orchestrator, Config

config = Config.from_env()
orchestrator = Orchestrator(config)

# Refactor with dry-run (no changes applied)
result = orchestrator.refactor_only("./my_project", dry_run=True)

print(f"Suggestions: {result.total_suggestions}")

# Review proposals
for proposal in result.refactor_result['proposals']:
    print(f"  {proposal.description}")
    print(f"    File: {proposal.file_path}")
    print(f"    Impact: {proposal.estimated_impact}")
```

### Processing Results

```python
from codeagent import Orchestrator, Config

config = Config.from_env()
orchestrator = Orchestrator(config)

result = orchestrator.run("./my_project")

# Access scanner findings
if result.scanner_result:
    issues = result.scanner_result.get('issues', [])

    # Group by severity
    severity_counts = {}
    for issue in issues:
        severity = issue.severity if hasattr(issue, 'severity') else issue.get('severity', 'unknown')
        severity_counts[severity] = severity_counts.get(severity, 0) + 1

    print("Issues by severity:")
    for severity, count in sorted(severity_counts.items()):
        print(f"  {severity}: {count}")

# Access refactoring proposals
if result.refactor_result:
    proposals = result.refactor_result.get('proposals', [])

    print(f"\nRefactoring proposals: {len(proposals)}")
    for proposal in proposals[:5]:  # Top 5
        print(f"  - {proposal.description}")

# Access validation results
if result.validator_result:
    print(f"\nTests: {result.tests_passed}/{result.total_tests} passed")
```

---

## Command Line Interface

### Basic Commands

```bash
# Analyze a codebase
codeagent analyze --path ./src

# Scan only
codeagent scan --path ./src

# Refactor with dry-run
codeagent refactor --path ./src --dry-run

# Show version
codeagent version
```

### Advanced Options

```bash
# Analyze with custom output directory
codeagent analyze --path ./src --output ./reports

# Analyze with JSON format
codeagent analyze --path ./src --format json

# Analyze with verbose output
codeagent analyze --path ./src --verbose

# Analyze with custom config file
codeagent analyze --path ./src --config .env.production

# Scan with verbose output
codeagent scan --path ./src --verbose

# Refactor and apply changes
codeagent refactor --path ./src
```

### Combining Options

```bash
# Full analysis with all options
codeagent analyze \
    --path ./src \
    --output ./reports \
    --format html \
    --verbose

# Scan with custom config
codeagent scan \
    --path ./src \
    --config .env.custom \
    --verbose
```

---

## Advanced Scenarios

### Analyzing Large Codebases

```python
from pathlib import Path
from codeagent import Orchestrator, Config
from codeagent.config import LLMConfig

# Configure for large codebases
config = Config(
    llm=LLMConfig(
        provider="claude",
        max_tokens_per_request=4096,
        max_tokens_per_session=10000000,  # 10M tokens
    ),
)

orchestrator = Orchestrator(config)

# Analyze with progress tracking
result = orchestrator.run(Path("./large_project"), verbose=True)

# Save detailed report
report_path = result.report_path
print(f"Detailed report: {report_path}")
```

### Custom Analysis Pipeline

```python
from codeagent import Orchestrator, Config
from codeagent.agents.scanner import ScannerAgent
from codeagent.agents.refactor import RefactorAgent
from codeagent.agents.validator import ValidatorAgent

config = Config.from_env()

# Create individual agents
scanner = ScannerAgent(config, LLMProvider(config.llm))
refactor = RefactorAgent(config, LLMProvider(config.llm))
validator = ValidatorAgent(config, LLMProvider(config.llm))

# Run custom pipeline
codebase_path = Path("./my_project")

# Step 1: Scan
scan_result = scanner.run(codebase_path, verbose=True)
print(f"Found {scan_result['total_issues']} issues")

# Step 2: Refactor (with custom logic)
if scan_result['total_issues'] > 10:
    refactor_result = refactor.run(
        codebase_path,
        scanner_result=scan_result,
        dry_run=True,
        verbose=True,
    )
    print(f"Generated {refactor_result['total_suggestions']} suggestions")

# Step 3: Validate (if changes applied)
if refactor_result.get('applied_proposals', 0) > 0:
    validate_result = validator.run(
        codebase_path,
        refactor_result=refactor_result,
        verbose=True,
    )
    print(f"Tests: {validate_result['tests_passed']}/{validate_result['total_tests']}")
```

### Batch Processing

```python
from pathlib import Path
from codeagent import Orchestrator, Config

config = Config.from_env()
orchestrator = Orchestrator(config)

# Process multiple projects
projects = [
    Path("./project1"),
    Path("./project2"),
    Path("./project3"),
]

results = {}
for project in projects:
    print(f"\nAnalyzing {project}...")
    result = orchestrator.run(project)
    results[str(project)] = {
        "issues": result.total_issues,
        "suggestions": result.total_suggestions,
        "tests": f"{result.tests_passed}/{result.total_tests}",
    }

# Print summary
print("\n" + "=" * 60)
print("Batch Analysis Summary")
print("=" * 60)
for project, stats in results.items():
    print(f"\n{project}:")
    print(f"  Issues: {stats['issues']}")
    print(f"  Suggestions: {stats['suggestions']}")
    print(f"  Tests: {stats['tests']}")
```

---

## Integration Examples

### CI/CD Integration

```yaml
# .github/workflows/code-review.yml
name: Code Review

on:
  pull_request:
    branches: [ main ]

jobs:
  code-review:
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v4

    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'

    - name: Install dependencies
      run: |
        pip install codeagent

    - name: Run CodeAgent
      env:
        ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
      run: |
        codeagent analyze --path ./src --format json --output ./reports

    - name: Upload Report
      uses: actions/upload-artifact@v3
      with:
        name: code-review-report
        path: ./reports/
```

### Pre-commit Hook

```yaml
# .pre-commit-config.yaml
repos:
  - repo: local
    hooks:
      - id: codeagent
        name: CodeAgent Review
        entry: codeagent scan --path
        language: system
        files: \.py$
        pass_filenames: true
```

### GitHub Actions with PR Comments

```python
# scripts/pr_comment.py
import json
from pathlib import Path

def post_pr_comment(report_path):
    """Post CodeAgent results as PR comment."""
    with open(report_path) as f:
        report = json.load(f)

    summary = report['summary']
    comment = f"""## 🤖 CodeAgent Review

| Metric | Value |
|--------|-------|
| Issues Found | {summary['total_issues']} |
| Suggestions | {summary['total_suggestions']} |
| Tests Passed | {summary['tests_passed']}/{summary['total_tests']} |

See full report for details.
"""

    # Post comment using GitHub API
    # ...

if __name__ == "__main__":
    post_pr_comment("./reports/codeagent_report.json")
```

---

## Error Handling Examples

### Handling API Errors

```python
from codeagent import Orchestrator, Config

config = Config.from_env()
orchestrator = Orchestrator(config)

try:
    result = orchestrator.run("./my_project")
except RuntimeError as e:
    if "API" in str(e):
        print(f"LLM API error: {e}")
        print("Falling back to static analysis only...")
        # Run scan only
        result = orchestrator.scan_only("./my_project")
    else:
        raise
```

### Handling Missing Dependencies

```python
try:
    from codeagent import Orchestrator, Config
except ImportError as e:
    print(f"Missing dependency: {e}")
    print("Please install requirements: pip install -r requirements.txt")
    exit(1)
```

---

## Best Practices

1. **Start with scan-only**: Use `scan_only()` to understand issues before refactoring
2. **Use dry-run first**: Always test with `dry_run=True` before applying changes
3. **Review proposals**: Manually review high-impact proposals before applying
4. **Run tests**: Always validate changes with the Validator Agent
5. **Configure thresholds**: Adjust complexity and smell thresholds for your codebase
6. **Use version control**: Commit before refactoring to easily revert if needed

---

## Troubleshooting

### Common Issues

1. **API Key Not Set**
   ```
   Error: Anthropic API key not configured
   ```
   Solution: Set `ANTHROPIC_API_KEY` in `.env` file

2. **No Tests Found**
   ```
   Warning: No test files found
   ```
   Solution: Ensure test files follow `test_*.py` naming convention

3. **Timeout Errors**
   ```
   Error: Test execution timed out
   ```
   Solution: Reduce codebase size or increase timeout in config

4. **Memory Errors**
   ```
   MemoryError: Unable to allocate memory
   ```
   Solution: Process files in batches or increase system memory

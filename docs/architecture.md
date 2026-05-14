# CodeAgent Architecture

## Overview

CodeAgent is a multi-agent system designed for automated code review and refactoring. The system uses three specialized agents that work together to analyze, improve, and validate codebases.

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      User Interface                          │
│                    (CLI / Python API)                         │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                    Orchestrator                               │
│              (Multi-Agent Coordinator)                        │
│                                                              │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐     │
│  │   Scanner    │───▶│   Refactor  │───▶│  Validator  │     │
│  │    Agent     │    │    Agent    │    │    Agent     │     │
│  └─────────────┘    └─────────────┘    └─────────────┘     │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                    LLM Provider                              │
│              (Claude / GPT / MiMo)                           │
└─────────────────────────────────────────────────────────────┘
```

## Agent Design

### 1. Scanner Agent

**Purpose**: Analyze codebases for technical debt and code smells.

**Components**:
- **AST Parser**: Parse Python code into Abstract Syntax Trees
- **Complexity Analyzer**: Calculate cyclomatic and cognitive complexity
- **Smell Detector**: Identify common code smells and anti-patterns
- **Duplication Detector**: Find duplicate code blocks

**Workflow**:
1. Collect all Python files from the codebase
2. Parse each file into AST
3. Run complexity analysis
4. Run smell detection
5. Run duplication detection
6. Use LLM for deeper analysis (optional)
7. Compile and return findings

**Output**:
```python
{
    "issues": [CodeIssue],
    "total_issues": int,
    "files_scanned": int,
    "complexity_summary": dict,
    "smell_summary": dict,
    "duplication_summary": dict
}
```

### 2. Refactor Agent

**Purpose**: Generate refactoring proposals based on Scanner findings.

**Components**:
- **Issue Grouper**: Group issues by file for efficient processing
- **Proposal Generator**: Use LLM to generate refactoring suggestions
- **Code Applier**: Apply changes to the codebase (with backup)

**Workflow**:
1. Receive Scanner output
2. Group issues by file
3. For each file:
   - Build LLM prompt with issues and code
   - Generate refactoring proposals
   - Parse LLM response into structured proposals
4. Sort proposals by priority
5. Apply changes (if not dry-run)
6. Return results

**Output**:
```python
{
    "proposals": [RefactoringProposal],
    "total_suggestions": int,
    "files_modified": int,
    "applied_proposals": int
}
```

### 3. Validator Agent

**Purpose**: Run tests to verify refactoring changes.

**Components**:
- **Test Runner**: Execute test suites using pytest
- **Result Parser**: Parse test output into structured results
- **Failure Analyzer**: Use LLM to analyze test failures

**Workflow**:
1. Check if any changes were applied
2. Discover test files
3. Run pytest with verbose output
4. Parse test results
5. Analyze failures using LLM (if any)
6. Compile validation report

**Output**:
```python
{
    "test_results": [TestResult],
    "total_tests": int,
    "tests_passed": int,
    "tests_failed": int,
    "execution_time": float,
    "validation_passed": bool,
    "failure_analysis": [dict]
}
```

## Data Flow

```
Codebase
    │
    ▼
┌─────────────────┐
│  Scanner Agent  │
│                 │
│  - AST Parsing  │
│  - Complexity   │
│  - Smells       │
│  - Duplication  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Issues List     │
│ + Severity      │
│ + Suggestions   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Refactor Agent  │
│                 │
│  - LLM Analysis │
│  - Code Gen     │
│  - Apply Changes│
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Modified Code   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Validator Agent │
│                 │
│  - Run Tests    │
│  - Parse Results│
│  - Analyze Fail │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Final Report   │
│  - Issues       │
│  - Suggestions  │
│  - Test Results │
└─────────────────┘
```

## LLM Integration

### Prompt Engineering

Each agent uses carefully crafted prompts to maximize LLM effectiveness:

1. **Scanner Prompts**: Focus on identifying issues and providing severity scores
2. **Refactor Prompts**: Emphasize code quality improvements while preserving functionality
3. **Validator Prompts**: Analyze test failures and suggest fixes

### Token Management

- **Per-request limits**: Configurable max tokens per LLM call
- **Session limits**: Track total token usage across the session
- **Batching**: Process multiple files efficiently

### Provider Abstraction

```python
class LLMProvider:
    def analyze(self, prompt: str) -> str
    def refactor(self, prompt: str) -> str
    def complete(self, prompt: str, max_tokens: int) -> str
```

Supports:
- Claude (Anthropic)
- GPT (OpenAI)
- MiMo (Xiaomi)

## Error Handling

### Graceful Degradation

- If LLM fails, fall back to static analysis only
- If tests fail to run, report as "validation skipped"
- If file cannot be parsed, skip and continue

### Retry Logic

- LLM calls retry up to 3 times with exponential backoff
- Test execution timeout after 5 minutes

## Performance Considerations

### Parallel Processing

- Files can be analyzed in parallel (future enhancement)
- LLM calls can be batched

### Caching

- AST parsing results can be cached
- LLM responses can be cached for repeated analysis

### Resource Limits

- Configurable file size limits
- Configurable number of files to analyze
- Token budget management

## Security Considerations

### Code Safety

- All code modifications are reversible (backup before apply)
- Dry-run mode available for testing
- No execution of analyzed code

### API Key Security

- API keys loaded from environment variables
- Never logged or included in reports
- Support for key rotation

## Extensibility

### Adding New Agents

1. Create a new agent class inheriting from `BaseAgent`
2. Implement the `execute()` method
3. Register with the Orchestrator

### Adding New Analyzers

1. Create a new analyzer class
2. Implement the `analyze()` method
3. Register with the Scanner Agent

### Adding New LLM Providers

1. Create a new provider class inheriting from `BaseLLMProvider`
2. Implement required methods
3. Register with the LLMProvider factory

## Future Enhancements

- [ ] Support for more languages (JavaScript, TypeScript, Java)
- [ ] Git integration for tracking changes over time
- [ ] IDE plugins (VSCode, PyCharm)
- [ ] Web dashboard for visualization
- [ ] CI/CD integration
- [ ] Custom rule definitions
- [ ] Team collaboration features

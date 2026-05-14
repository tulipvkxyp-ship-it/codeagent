#!/usr/bin/env python3
"""
CodeAgent Demo Script

This script demonstrates the CodeAgent system by analyzing a sample codebase.
"""

import sys
from pathlib import Path

# Add the parent directory to the path so we can import codeagent
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from codeagent.config import Config
from codeagent.orchestrator import Orchestrator


def main():
    """Run the CodeAgent demo."""
    print("=" * 60)
    print("🤖 CodeAgent Demo - AI-Driven Code Review & Refactoring")
    print("=" * 60)
    print()

    # Use the sample code directory
    sample_code_path = Path(__file__).parent / "sample_code"

    if not sample_code_path.exists():
        print("❌ Sample code directory not found!")
        print(f"   Expected: {sample_code_path}")
        sys.exit(1)

    print(f"📁 Analyzing codebase: {sample_code_path}")
    print()

    # Load configuration
    config = Config.from_env()

    # Create orchestrator
    orchestrator = Orchestrator(config)

    # Run analysis
    print("🚀 Starting analysis pipeline...")
    print()

    try:
        result = orchestrator.run(sample_code_path, verbose=True)

        print()
        print("=" * 60)
        print("📊 Analysis Results")
        print("=" * 60)
        print()
        print(f"  📋 Issues Found:          {result.total_issues}")
        print(f"  💡 Refactoring Suggestions: {result.total_suggestions}")
        print(f"  ✅ Tests Passed:           {result.tests_passed}/{result.total_tests}")
        print(f"  ⏱️  Execution Time:         {result.execution_time:.2f} seconds")
        print()

        if result.report_path:
            print(f"  📄 Report saved to: {result.report_path}")
            print()

        # Show some example issues
        if result.scanner_result and result.scanner_result.get("issues"):
            print("🔍 Example Issues Found:")
            print("-" * 40)
            issues = result.scanner_result["issues"][:5]
            for i, issue in enumerate(issues, 1):
                severity = issue.severity if hasattr(issue, "severity") else issue.get("severity", "unknown")
                description = issue.description if hasattr(issue, "description") else issue.get("description", "")
                file_path = issue.file_path if hasattr(issue, "file_path") else issue.get("file_path", "")
                line = issue.line_number if hasattr(issue, "line_number") else issue.get("line_number", 0)

                severity_icon = {"low": "ℹ️", "medium": "⚠️", "high": "🔴", "critical": "💀"}.get(severity, "❓")
                print(f"  {i}. {severity_icon} {severity.upper()}: {description}")
                print(f"     📍 {file_path}:{line}")
                print()

        print("=" * 60)
        print("✨ Demo completed successfully!")
        print("=" * 60)

    except Exception as e:
        print(f"❌ Error during analysis: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

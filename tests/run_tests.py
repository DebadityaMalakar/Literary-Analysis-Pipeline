#!/usr/bin/env python3
"""
Test runner script for the Literary Analysis Pipeline.
"""
import subprocess
import sys
import os
import argparse

def check_dependencies():
    """Check if required test dependencies are installed."""
    required = ["pytest"]
    optional = ["pytest-cov", "pytest-mock"]
    
    print("🔍 Checking dependencies...")
    
    for package in required:
        try:
            __import__(package.replace("-", "_"))
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} is not installed")
            print(f"     Install with: pip install {package}")
            return False
    
    for package in optional:
        try:
            __import__(package.replace("-", "_"))
            print(f"  ✅ {package} (optional)")
        except ImportError:
            print(f"  ⚠️  {package} is not installed (optional)")
    
    return True

def run_tests(verbose=True, with_coverage=False):
    """Run all tests and display results."""
    print("🔬 Running Literary Analysis Pipeline Tests")
    print("=" * 50)
    
    # Get the project root directory
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # Build pytest command
    cmd = [sys.executable, "-m", "pytest", "tests/"]
    
    if verbose:
        cmd.append("-v")
    
    if with_coverage:
        cmd.extend(["--cov=src", "--cov-report=term", "--cov-report=html:coverage_report"])
    
    print(f"Command: {' '.join(cmd)}")
    print(f"Directory: {project_root}")
    print("-" * 50)
    
    try:
        result = subprocess.run(cmd, cwd=project_root)
    except FileNotFoundError:
        print("\n❌ Error: pytest not found. Please install it first:")
        print("pip install pytest")
        return 1
    
    print("\n" + "=" * 50)
    
    if result.returncode == 0:
        print("✅ All tests passed!")
    else:
        print("❌ Some tests failed.")
    
    if with_coverage:
        print(f"\n📊 Coverage report available at: {project_root}/coverage_report/index.html")
    
    return result.returncode

def main():
    """Main function for test runner."""
    parser = argparse.ArgumentParser(description="Run tests for Literary Analysis Pipeline")
    parser.add_argument("--no-verbose", action="store_true", help="Run tests without verbose output")
    parser.add_argument("--coverage", action="store_true", help="Run tests with coverage report")
    parser.add_argument("--quick", action="store_true", help="Run quick test (no verbose, no coverage)")
    parser.add_argument("--list", action="store_true", help="List all test files")
    
    args = parser.parse_args()
    
    if args.list:
        print("📋 Test files:")
        test_dir = os.path.join(os.path.dirname(__file__))
        for file in sorted(os.listdir(test_dir)):
            if file.startswith("test_") and file.endswith(".py"):
                print(f"  - {file}")
        return 0
    
    # Check dependencies
    if not check_dependencies():
        return 1
    
    # Determine options
    verbose = not (args.no_verbose or args.quick)
    coverage = args.coverage and not args.quick
    
    # Run tests
    return run_tests(verbose=verbose, with_coverage=coverage)

if __name__ == "__main__":
    sys.exit(main())
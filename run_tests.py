#!/usr/bin/env python3
"""
Comprehensive test runner for AI Flashcard Generator.

This script runs all tests and generates coverage reports.
It includes:
- Unit tests
- Integration tests
- Security tests
- Performance tests
- Code quality checks

Usage:
    python run_tests.py [options]

Options:
    --unit          Run unit tests only
    --integration   Run integration tests only
    --security      Run security tests only
    --all           Run all tests (default)
    --coverage      Generate coverage report
    --quality       Run code quality checks
    --performance   Run performance tests
    --verbose       Verbose output
"""

import sys
import subprocess
import os
import time
from pathlib import Path


class TestRunner:
    """Comprehensive test runner for the AI Flashcard Generator."""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.test_results = {}
        self.start_time = time.time()
    
    def run_command(self, command, description, capture_output=True):
        """Run a command and return the result."""
        print(f"\n{'='*60}")
        print(f"🔧 {description}")
        print(f"{'='*60}")
        print(f"Running: {' '.join(command)}")
        
        try:
            if capture_output:
                result = subprocess.run(
                    command, 
                    capture_output=True, 
                    text=True, 
                    cwd=self.project_root
                )
            else:
                result = subprocess.run(command, cwd=self.project_root)
            
            success = result.returncode == 0
            
            if capture_output and result.stdout:
                print("Output:")
                print(result.stdout)
            
            if capture_output and result.stderr:
                print("Errors:")
                print(result.stderr)
            
            if success:
                print(f"✅ {description} - PASSED")
            else:
                print(f"❌ {description} - FAILED")
            
            return success, result
            
        except Exception as e:
            print(f"❌ {description} - ERROR: {e}")
            return False, None
    
    def run_unit_tests(self):
        """Run unit tests."""
        command = [
            sys.executable, "-m", "pytest", 
            "tests/test_models.py", "tests/test_security.py",
            "-v", "--tb=short"
        ]
        return self.run_command(command, "Unit Tests")
    
    def run_integration_tests(self):
        """Run integration tests."""
        command = [
            sys.executable, "test_enhanced_api.py"
        ]
        return self.run_command(command, "Integration Tests", capture_output=False)
    
    def run_security_tests(self):
        """Run security tests."""
        command = [
            sys.executable, "-m", "pytest", 
            "tests/test_security.py",
            "-v", "--tb=short"
        ]
        return self.run_command(command, "Security Tests")
    
    def run_coverage_tests(self):
        """Run tests with coverage report."""
        command = [
            sys.executable, "-m", "pytest",
            "tests/",
            "--cov=.",
            "--cov-report=html",
            "--cov-report=term-missing",
            "--cov-fail-under=80"
        ]
        return self.run_command(command, "Coverage Tests")
    
    def run_code_quality_checks(self):
        """Run code quality checks."""
        checks = [
            (["black", "--check", "."], "Code Formatting (Black)"),
            (["flake8", "."], "Code Linting (Flake8)"),
            (["mypy", "."], "Type Checking (MyPy)"),
            (["bandit", "-r", "."], "Security Linting (Bandit)")
        ]
        
        results = []
        for command, description in checks:
            success, _ = self.run_command(command, description)
            results.append((description, success))
        
        return all(success for _, success in results)
    
    def run_performance_tests(self):
        """Run performance tests."""
        # Check if locust is available
        try:
            command = [
                sys.executable, "-m", "locust", 
                "--headless", 
                "--users", "10", 
                "--spawn-rate", "2", 
                "--run-time", "30s",
                "--host", "http://127.0.0.1:5000"
            ]
            return self.run_command(command, "Performance Tests")
        except FileNotFoundError:
            print("⚠️  Locust not installed. Skipping performance tests.")
            print("   Install with: pip install locust")
            return True
    
    def generate_test_report(self):
        """Generate a comprehensive test report."""
        end_time = time.time()
        duration = end_time - self.start_time
        
        print(f"\n{'='*60}")
        print("📊 TEST SUMMARY REPORT")
        print(f"{'='*60}")
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results.values() if result)
        failed_tests = total_tests - passed_tests
        
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {failed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%" if total_tests > 0 else "N/A")
        print(f"Duration: {duration:.2f} seconds")
        
        print(f"\nDetailed Results:")
        for test_name, result in self.test_results.items():
            status = "✅ PASSED" if result else "❌ FAILED"
            print(f"  {test_name}: {status}")
        
        if failed_tests == 0:
            print(f"\n🎉 All tests passed! The application is ready for production.")
        else:
            print(f"\n⚠️  {failed_tests} test(s) failed. Please review and fix issues.")
        
        return failed_tests == 0
    
    def run_all_tests(self):
        """Run all tests."""
        print("🚀 Starting comprehensive test suite for AI Flashcard Generator")
        print(f"Project root: {self.project_root}")
        
        # Run different test categories
        self.test_results["Unit Tests"] = self.run_unit_tests()[0]
        self.test_results["Integration Tests"] = self.run_integration_tests()[0]
        self.test_results["Security Tests"] = self.run_security_tests()[0]
        self.test_results["Coverage Tests"] = self.run_coverage_tests()[0]
        self.test_results["Code Quality"] = self.run_code_quality_checks()
        self.test_results["Performance Tests"] = self.run_performance_tests()
        
        # Generate report
        return self.generate_test_report()


def main():
    """Main function to run tests based on command line arguments."""
    if len(sys.argv) == 1:
        # Run all tests by default
        runner = TestRunner()
        success = runner.run_all_tests()
        sys.exit(0 if success else 1)
    
    runner = TestRunner()
    success = True
    
    for arg in sys.argv[1:]:
        if arg == "--unit":
            success &= runner.run_unit_tests()[0]
        elif arg == "--integration":
            success &= runner.run_integration_tests()[0]
        elif arg == "--security":
            success &= runner.run_security_tests()[0]
        elif arg == "--coverage":
            success &= runner.run_coverage_tests()[0]
        elif arg == "--quality":
            success &= runner.run_code_quality_checks()
        elif arg == "--performance":
            success &= runner.run_performance_tests()
        elif arg == "--all":
            success = runner.run_all_tests()
        elif arg == "--help" or arg == "-h":
            print(__doc__)
            sys.exit(0)
        else:
            print(f"Unknown option: {arg}")
            print("Use --help for usage information")
            sys.exit(1)
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()


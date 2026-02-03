"""
NoMo Skill Test Runner

Automates test execution and creates timestamped folders in testrun/nomo/ for each test run.
Each test run gets its own isolated workspace to avoid conflicts.

Usage:
    python test_runner.py              # Run all tests
    python test_runner.py init         # Run only initialization tests
    python test_runner.py core         # Run only core tests
    python test_runner.py harvesters   # Run only harvester tests
"""

import sys
import shutil
from pathlib import Path
from datetime import datetime

# Add scripts to path
scripts_path = Path(__file__).parent.parent.parent / "skills" / "nomo" / "scripts"
sys.path.insert(0, str(scripts_path))

# Import test modules
from test_init import TestInit
from test_core import TestCore
from test_harvesters import TestHarvesters


def create_test_run_folder() -> Path:
    """
    Create a timestamped folder in testrun/nomo/ for this test execution.
    
    Returns:
        Path to the created test run folder
    """
    # Path: tests/nomo/test_runner.py -> testrun/nomo
    project_root = Path(__file__).parent.parent.parent
    testrun_dir = project_root / "testrun" / "nomo"
    testrun_dir.mkdir(parents=True, exist_ok=True)
    
    # Create timestamped folder: YYYYMMDD_HHMMSS
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    test_run_folder = testrun_dir / f"testrun_{timestamp}"
    test_run_folder.mkdir(exist_ok=True)
    
    return test_run_folder


def run_all_tests(test_run_folder: Path) -> dict:
    """
    Run all test suites and return results.
    
    Args:
        test_run_folder: Folder for this test run's data
        
    Returns:
        Dictionary with test results
    """
    results = {
        "init": {"passed": 0, "failed": 0},
        "core": {"passed": 0, "failed": 0},
        "harvesters": {"passed": 0, "failed": 0},
    }
    
    # Create subfolders for each test suite
    init_workspace = test_run_folder / "init_tests"
    core_workspace = test_run_folder / "core_tests"
    
    print("=" * 60)
    print("NoMo Skill Test Suite")
    print("=" * 60)
    print(f"Test run folder: {test_run_folder}")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    # Run initialization tests
    print("\n" + "-" * 60)
    print("RUNNING: Initialization Tests")
    print("-" * 60)
    init_tester = TestInit(init_workspace)
    init_passed, init_failed = init_tester.run_all()
    results["init"]["passed"] = init_passed
    results["init"]["failed"] = init_failed
    
    # Run core tests
    print("\n" + "-" * 60)
    print("RUNNING: Core Tests")
    print("-" * 60)
    core_tester = TestCore(core_workspace)
    core_passed, core_failed = core_tester.run_all()
    results["core"]["passed"] = core_passed
    results["core"]["failed"] = core_failed
    
    # Run harvester tests (no workspace needed)
    print("\n" + "-" * 60)
    print("RUNNING: Harvester Tests")
    print("-" * 60)
    harvester_tester = TestHarvesters()
    harvester_passed, harvester_failed = harvester_tester.run_all()
    results["harvesters"]["passed"] = harvester_passed
    results["harvesters"]["failed"] = harvester_failed
    
    return results


def print_summary(results: dict, test_run_folder: Path):
    """
    Print test execution summary.
    
    Args:
        results: Dictionary with test results
        test_run_folder: Folder for this test run
    """
    total_passed = sum(r["passed"] for r in results.values())
    total_failed = sum(r["failed"] for r in results.values())
    total_tests = total_passed + total_failed
    
    print("\n" + "=" * 60)
    print("TEST EXECUTION SUMMARY")
    print("=" * 60)
    print(f"\nTest Run Folder: {test_run_folder}")
    print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    print("Results by Suite:")
    print("-" * 40)
    for suite_name, suite_results in results.items():
        passed = suite_results["passed"]
        failed = suite_results["failed"]
        total = passed + failed
        status = "✓ PASSED" if failed == 0 else "✗ FAILED"
        print(f"  {suite_name:15} {passed:3}/{total:3} passed  {status}")
    
    print("-" * 40)
    print(f"  {'TOTAL':15} {total_passed:3}/{total_tests:3} passed")
    print()
    
    if total_failed == 0:
        print("🎉 All tests passed!")
    else:
        print(f"⚠️  {total_failed} test(s) failed. Check output above for details.")
    
    print("=" * 60)
    
    # Write summary to file
    summary_file = test_run_folder / "test_summary.txt"
    with open(summary_file, "w") as f:
        f.write("NoMo Skill Test Summary\n")
        f.write("=" * 60 + "\n")
        f.write(f"Test Run Folder: {test_run_folder}\n")
        f.write(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write("Results by Suite:\n")
        f.write("-" * 40 + "\n")
        for suite_name, suite_results in results.items():
            passed = suite_results["passed"]
            failed = suite_results["failed"]
            total = passed + failed
            f.write(f"{suite_name:15} {passed:3}/{total:3} passed\n")
        f.write("-" * 40 + "\n")
        f.write(f"{'TOTAL':15} {total_passed:3}/{total_tests:3} passed\n")
    
    print(f"\nSummary saved to: {summary_file}")


def run_specific_test(test_name: str, test_run_folder: Path) -> dict:
    """
    Run a specific test suite.
    
    Args:
        test_name: Name of the test suite to run
        test_run_folder: Folder for this test run's data
        
    Returns:
        Dictionary with test results
    """
    results = {}
    
    if test_name == "init":
        print("=" * 60)
        print("NoMo Skill Test Suite - Initialization Tests Only")
        print("=" * 60)
        init_workspace = test_run_folder / "init_tests"
        init_tester = TestInit(init_workspace)
        passed, failed = init_tester.run_all()
        results["init"] = {"passed": passed, "failed": failed}
        
    elif test_name == "core":
        print("=" * 60)
        print("NoMo Skill Test Suite - Core Tests Only")
        print("=" * 60)
        core_workspace = test_run_folder / "core_tests"
        core_tester = TestCore(core_workspace)
        passed, failed = core_tester.run_all()
        results["core"] = {"passed": passed, "failed": failed}
        
    elif test_name == "harvesters":
        print("=" * 60)
        print("NoMo Skill Test Suite - Harvester Tests Only")
        print("=" * 60)
        harvester_tester = TestHarvesters()
        passed, failed = harvester_tester.run_all()
        results["harvesters"] = {"passed": passed, "failed": failed}
        
    else:
        print(f"Unknown test suite: {test_name}")
        print("Available options: init, core, harvesters")
        sys.exit(1)
    
    return results


def main():
    """Main entry point for test runner."""
    # Create timestamped test run folder
    test_run_folder = create_test_run_folder()
    
    # Check for specific test argument
    if len(sys.argv) > 1:
        test_name = sys.argv[1].lower()
        results = run_specific_test(test_name, test_run_folder)
    else:
        # Run all tests
        results = run_all_tests(test_run_folder)
    
    # Print summary
    print_summary(results, test_run_folder)
    
    # Exit with appropriate code
    total_failed = sum(r["failed"] for r in results.values())
    sys.exit(0 if total_failed == 0 else 1)


if __name__ == "__main__":
    main()

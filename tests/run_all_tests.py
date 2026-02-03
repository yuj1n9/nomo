"""
NoMo Skill - Complete Test Suite Entrypoint

This is the main entrypoint for running all tests for the NoMo skill.
It runs:
1. Unit tests (init, core, harvesters)
2. Skill file validation tests (SKILL.md, requirements.txt, structure)

Usage:
    # Run all tests
    uvx python run_all_tests.py
    
    # Run specific test categories
    uvx python run_all_tests.py unit          # Unit tests only
    uvx python run_all_tests.py files         # Skill file tests only
    uvx python run_all_tests.py init          # Init tests only
    uvx python run_all_tests.py core          # Core tests only
    uvx python run_all_tests.py harvesters    # Harvester tests only

The script creates timestamped folders in testrun/nomo/ for test data.
"""

import sys
import shutil
from pathlib import Path
from datetime import datetime

# Add scripts to path
scripts_path = Path(__file__).parent.parent / "skills" / "nomo" / "scripts"
sys.path.insert(0, str(scripts_path))

# Add tests/nomo to path for importing test modules
tests_path = Path(__file__).parent / "nomo"
sys.path.insert(0, str(tests_path))

# Import test modules
from test_init import TestInit
from test_core import TestCore
from test_harvesters import TestHarvesters
from test_skill_files import TestSkillFiles


def create_test_run_folder() -> Path:
    """
    Create a timestamped folder in testrun/nomo/ for this test execution.
    
    Returns:
        Path to the created test run folder
    """
    project_root = Path(__file__).parent.parent
    testrun_dir = project_root / "testrun" / "nomo"
    testrun_dir.mkdir(parents=True, exist_ok=True)
    
    # Create timestamped folder: YYYYMMDD_HHMMSS
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    test_run_folder = testrun_dir / f"testrun_{timestamp}"
    test_run_folder.mkdir(exist_ok=True)
    
    return test_run_folder


def run_unit_tests(test_run_folder: Path) -> dict:
    """
    Run all unit tests.
    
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
    
    print("\n" + "=" * 70)
    print("UNIT TESTS")
    print("=" * 70)
    
    # Run initialization tests
    print("\n" + "-" * 70)
    print("Running: Initialization Tests")
    print("-" * 70)
    init_tester = TestInit(init_workspace)
    init_passed, init_failed = init_tester.run_all()
    results["init"]["passed"] = init_passed
    results["init"]["failed"] = init_failed
    
    # Run core tests
    print("\n" + "-" * 70)
    print("Running: Core Tests")
    print("-" * 70)
    core_tester = TestCore(core_workspace)
    core_passed, core_failed = core_tester.run_all()
    results["core"]["passed"] = core_passed
    results["core"]["failed"] = core_failed
    
    # Run harvester tests
    print("\n" + "-" * 70)
    print("Running: Harvester Tests")
    print("-" * 70)
    harvester_tester = TestHarvesters()
    harvester_passed, harvester_failed = harvester_tester.run_all()
    results["harvesters"]["passed"] = harvester_passed
    results["harvesters"]["failed"] = harvester_failed
    
    return results


def run_skill_file_tests() -> dict:
    """
    Run skill file validation tests.
    
    Returns:
        Dictionary with test results
    """
    print("\n" + "=" * 70)
    print("SKILL FILE VALIDATION TESTS")
    print("=" * 70)
    
    skill_file_tester = TestSkillFiles()
    passed, failed = skill_file_tester.run_all()
    
    return {
        "skill_files": {"passed": passed, "failed": failed}
    }


def run_specific_unit_test(test_name: str, test_run_folder: Path) -> dict:
    """
    Run a specific unit test suite.
    
    Args:
        test_name: Name of the test suite
        test_run_folder: Folder for test data
        
    Returns:
        Dictionary with test results
    """
    results = {}
    
    if test_name == "init":
        print("\n" + "=" * 70)
        print("INITIALIZATION TESTS")
        print("=" * 70)
        init_workspace = test_run_folder / "init_tests"
        init_tester = TestInit(init_workspace)
        passed, failed = init_tester.run_all()
        results["init"] = {"passed": passed, "failed": failed}
        
    elif test_name == "core":
        print("\n" + "=" * 70)
        print("CORE TESTS")
        print("=" * 70)
        core_workspace = test_run_folder / "core_tests"
        core_tester = TestCore(core_workspace)
        passed, failed = core_tester.run_all()
        results["core"] = {"passed": passed, "failed": failed}
        
    elif test_name == "harvesters":
        print("\n" + "=" * 70)
        print("HARVESTER TESTS")
        print("=" * 70)
        harvester_tester = TestHarvesters()
        passed, failed = harvester_tester.run_all()
        results["harvesters"] = {"passed": passed, "failed": failed}
    
    return results


def print_summary(all_results: dict, test_run_folder: Path, test_mode: str = "all"):
    """
    Print comprehensive test execution summary.
    
    Args:
        all_results: Dictionary with all test results
        test_run_folder: Folder for this test run
        test_mode: Type of tests run ("all", "unit", "files", or specific)
    """
    total_passed = sum(
        r["passed"] for category in all_results.values() for r in category.values()
    )
    total_failed = sum(
        r["failed"] for category in all_results.values() for r in category.values()
    )
    total_tests = total_passed + total_failed
    
    print("\n" + "=" * 70)
    print("COMPLETE TEST EXECUTION SUMMARY")
    print("=" * 70)
    print(f"\nTest Run Folder: {test_run_folder}")
    print(f"Test Mode: {test_mode}")
    print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Print results by category
    for category_name, category_results in all_results.items():
        if category_results:
            print(f"{category_name.upper().replace('_', ' ')}:")
            print("-" * 40)
            for suite_name, suite_results in category_results.items():
                passed = suite_results["passed"]
                failed = suite_results["failed"]
                total = passed + failed
                status = "✓ PASSED" if failed == 0 else "✗ FAILED"
                print(f"  {suite_name:20} {passed:3}/{total:3} passed  {status}")
            print()
    
    print("-" * 40)
    print(f"  {'TOTAL':20} {total_passed:3}/{total_tests:3} passed")
    print()
    
    if total_failed == 0:
        print("🎉 All tests passed!")
    else:
        print(f"⚠️  {total_failed} test(s) failed. Check output above for details.")
    
    print("=" * 70)
    
    # Write summary to file
    summary_file = test_run_folder / "complete_test_summary.txt"
    with open(summary_file, "w") as f:
        f.write("NoMo Skill - Complete Test Summary\n")
        f.write("=" * 70 + "\n")
        f.write(f"Test Run Folder: {test_run_folder}\n")
        f.write(f"Test Mode: {test_mode}\n")
        f.write(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        for category_name, category_results in all_results.items():
            if category_results:
                f.write(f"{category_name.upper().replace('_', ' ')}:\n")
                f.write("-" * 40 + "\n")
                for suite_name, suite_results in category_results.items():
                    passed = suite_results["passed"]
                    failed = suite_results["failed"]
                    total = passed + failed
                    f.write(f"{suite_name:20} {passed:3}/{total:3} passed\n")
                f.write("\n")
        
        f.write("-" * 40 + "\n")
        f.write(f"{'TOTAL':20} {total_passed:3}/{total_tests:3} passed\n")
    
    print(f"\nSummary saved to: {summary_file}")


def main():
    """Main entry point for complete test suite."""
    print("=" * 70)
    print("NoMo Skill - Complete Test Suite")
    print("=" * 70)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Create timestamped test run folder
    test_run_folder = create_test_run_folder()
    print(f"Test Run Folder: {test_run_folder}")
    
    all_results = {
        "unit_tests": {},
        "skill_file_tests": {},
    }
    
    # Check for specific test argument
    if len(sys.argv) > 1:
        test_mode = sys.argv[1].lower()
        
        if test_mode == "unit":
            all_results["unit_tests"] = run_unit_tests(test_run_folder)
            
        elif test_mode == "files":
            all_results["skill_file_tests"] = run_skill_file_tests()
            
        elif test_mode in ["init", "core", "harvesters"]:
            all_results["unit_tests"] = run_specific_unit_test(test_mode, test_run_folder)
            
        else:
            print(f"Unknown test mode: {test_mode}")
            print("Available options:")
            print("  (no args)  - Run all tests")
            print("  unit       - Run unit tests only")
            print("  files      - Run skill file validation tests only")
            print("  init       - Run initialization tests only")
            print("  core       - Run core tests only")
            print("  harvesters - Run harvester tests only")
            sys.exit(1)
    else:
        # Run all tests
        test_mode = "all"
        all_results["unit_tests"] = run_unit_tests(test_run_folder)
        all_results["skill_file_tests"] = run_skill_file_tests()
    
    # Print summary
    print_summary(all_results, test_run_folder, test_mode)
    
    # Exit with appropriate code
    total_failed = sum(
        r["failed"] for category in all_results.values() for r in category.values()
    )
    sys.exit(0 if total_failed == 0 else 1)


if __name__ == "__main__":
    main()

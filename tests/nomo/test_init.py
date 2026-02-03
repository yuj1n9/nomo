"""
Test cases for NoMo initialization functionality.

Tests the init.py standalone tool and initialization via the NoMo class.
"""

import sys
import shutil
from pathlib import Path
from datetime import datetime

# Add scripts to path
scripts_path = Path(__file__).parent.parent.parent / "skills" / "nomo" / "scripts"
sys.path.insert(0, str(scripts_path))

from init import initialize_nomo, USER_PROFILE_TEMPLATE, SOURCES_OPML_TEMPLATE


class TestInit:
    """Test cases for initialization."""
    
    def __init__(self, test_workspace: Path):
        self.test_workspace = test_workspace
        self.config_dir = test_workspace / "nomo_config"
        self.results_dir = test_workspace / "nomo_results"
        self.profile_file = self.config_dir / "user_profile.md"
        self.sources_file = self.config_dir / "sources.opml"
    
    def setup(self):
        """Clean up test workspace before test."""
        if self.test_workspace.exists():
            shutil.rmtree(self.test_workspace)
        self.test_workspace.mkdir(parents=True, exist_ok=True)
    
    def teardown(self):
        """Clean up test workspace after test."""
        if self.test_workspace.exists():
            shutil.rmtree(self.test_workspace)
    
    def test_init_creates_directories(self):
        """Test that initialization creates config and results directories."""
        self.setup()
        try:
            result = initialize_nomo(str(self.test_workspace))
            
            assert self.config_dir.exists(), "Config directory should be created"
            assert self.results_dir.exists(), "Results directory should be created"
            print("✓ test_init_creates_directories PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_init_creates_directories FAILED: {e}")
            return False
        finally:
            self.teardown()
    
    def test_init_creates_profile_template(self):
        """Test that initialization creates user_profile.md template."""
        self.setup()
        try:
            initialize_nomo(str(self.test_workspace))
            
            assert self.profile_file.exists(), "Profile file should be created"
            content = self.profile_file.read_text(encoding="utf-8")
            assert "# NoMo User Profile" in content, "Profile should have correct header"
            assert "## Identity" in content, "Profile should have Identity section"
            assert "## Knowledge Baseline" in content, "Profile should have Knowledge Baseline section"
            print("✓ test_init_creates_profile_template PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_init_creates_profile_template FAILED: {e}")
            return False
        finally:
            self.teardown()
    
    def test_init_creates_sources_template(self):
        """Test that initialization creates sources.opml template."""
        self.setup()
        try:
            initialize_nomo(str(self.test_workspace))
            
            assert self.sources_file.exists(), "Sources file should be created"
            content = self.sources_file.read_text(encoding="utf-8")
            assert "<?xml version=" in content, "Sources should be XML format"
            assert "<opml" in content, "Sources should be OPML format"
            assert "xmlUrl=" in content, "Sources should contain RSS URLs"
            print("✓ test_init_creates_sources_template PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_init_creates_sources_template FAILED: {e}")
            return False
        finally:
            self.teardown()
    
    def test_init_respects_existing_files(self):
        """Test that initialization doesn't overwrite existing files."""
        self.setup()
        try:
            # First initialization
            initialize_nomo(str(self.test_workspace))
            
            # Modify the profile
            custom_content = "# Custom Profile\n\nThis is custom content."
            self.profile_file.write_text(custom_content, encoding="utf-8")
            
            # Second initialization
            result = initialize_nomo(str(self.test_workspace))
            
            content = self.profile_file.read_text(encoding="utf-8")
            assert content == custom_content, "Existing profile should not be overwritten"
            assert "already exist" in result or "Files created:" in result, "Should indicate files exist"
            print("✓ test_init_respects_existing_files PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_init_respects_existing_files FAILED: {e}")
            return False
        finally:
            self.teardown()
    
    def test_init_invalid_path(self):
        """Test that initialization handles invalid paths gracefully."""
        # Use a path that definitely doesn't exist
        invalid_path = "C:\\nonexistent_path_12345_abcdef"
        
        try:
            result = initialize_nomo(invalid_path)
            # Check for error indicator (✗) or "Error" in message
            has_error = "✗" in result or "Error" in result or "error" in result.lower()
            assert has_error, f"Should return error message for invalid path. Got: {result[:100]}"
            print("✓ test_init_invalid_path PASSED")
            return True
        except Exception as e:
            print(f"✗ test_init_invalid_path FAILED: {e}")
            return False
    
    def test_init_default_workspace(self):
        """Test that initialization works with default workspace (current directory)."""
        temp_cwd = self.test_workspace / "cwd_test"
        temp_cwd.mkdir(parents=True, exist_ok=True)
        
        import os
        original_cwd = os.getcwd()
        
        try:
            os.chdir(str(temp_cwd))
            result = initialize_nomo()
            
            assert (temp_cwd / "nomo_config").exists(), "Should create config in current directory"
            assert (temp_cwd / "nomo_results").exists(), "Should create results in current directory"
            print("✓ test_init_default_workspace PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_init_default_workspace FAILED: {e}")
            return False
        finally:
            os.chdir(original_cwd)
            if temp_cwd.exists():
                shutil.rmtree(temp_cwd)
    
    def run_all(self):
        """Run all initialization tests."""
        print("\n=== Running Initialization Tests ===\n")
        
        tests = [
            self.test_init_creates_directories,
            self.test_init_creates_profile_template,
            self.test_init_creates_sources_template,
            self.test_init_respects_existing_files,
            self.test_init_invalid_path,
            self.test_init_default_workspace,
        ]
        
        passed = 0
        failed = 0
        
        for test in tests:
            try:
                if test():
                    passed += 1
                else:
                    failed += 1
            except Exception as e:
                print(f"✗ {test.__name__} FAILED with exception: {e}")
                failed += 1
        
        print(f"\n=== Initialization Tests Complete ===")
        print(f"Passed: {passed}, Failed: {failed}")
        
        return passed, failed


if __name__ == "__main__":
    # Run tests with a temporary workspace
    test_workspace = Path(__file__).parent.parent.parent / "testrun" / "nomo" / "test_init_workspace"
    tester = TestInit(test_workspace)
    tester.run_all()

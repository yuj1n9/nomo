"""
Test cases for NoMo core functionality.

Tests profile loading, filtering, and history management.
"""

import sys
import shutil
from pathlib import Path
from datetime import datetime

# Add scripts to path
scripts_path = Path(__file__).parent.parent.parent / "skills" / "nomo" / "scripts"
sys.path.insert(0, str(scripts_path))

from core import NoMoCore


class TestCore:
    """Test cases for core functionality."""
    
    def __init__(self, test_workspace: Path):
        self.test_workspace = test_workspace
    
    def setup(self):
        """Clean up test workspace before test."""
        if self.test_workspace.exists():
            shutil.rmtree(self.test_workspace)
        self.test_workspace.mkdir(parents=True, exist_ok=True)
    
    def teardown(self):
        """Clean up test workspace after test."""
        if self.test_workspace.exists():
            shutil.rmtree(self.test_workspace)
    
    def test_load_profile_empty(self):
        """Test loading profile when no profile exists."""
        self.setup()
        try:
            core = NoMoCore(self.test_workspace)
            profile = core.load_profile()
            
            assert isinstance(profile, dict), "Profile should be a dictionary"
            assert "role" in profile, "Profile should have role field"
            assert "expert" in profile, "Profile should have expert field"
            assert profile["role"] == "", "Role should be empty for new profile"
            assert profile["expert"] == [], "Expert should be empty list for new profile"
            print("✓ test_load_profile_empty PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_load_profile_empty FAILED: {e}")
            return False
        finally:
            self.teardown()
    
    def test_load_profile_with_data(self):
        """Test loading profile with existing data."""
        self.setup()
        try:
            core = NoMoCore(self.test_workspace)
            
            core.config_dir.mkdir(parents=True, exist_ok=True)
            profile_content = """# NoMo User Profile

## Identity
- **Role:** Test Engineer
- **Goal:** Learning
- **Time Budget:** 30 mins per day

## Knowledge Baseline
- **Expert:** Python, Testing
- **Intermediate:** Docker
- **Novice:** Kubernetes

## Ignore List
- Crypto
- NFT

## Historical Log
- 2024-01-01: Test entry
"""
            core.profile_file.write_text(profile_content, encoding="utf-8")
            
            profile = core.load_profile()
            
            assert profile["role"] == "Test Engineer", "Role should be parsed correctly"
            assert profile["goal"] == "Learning", "Goal should be parsed correctly"
            assert "Python" in profile["expert"], "Expert skills should be parsed"
            assert "Crypto" in profile["ignore_list"], "Ignore list should be parsed"
            print("✓ test_load_profile_with_data PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_load_profile_with_data FAILED: {e}")
            return False
        finally:
            self.teardown()
    
    def test_should_ignore(self):
        """Test the should_ignore filtering logic."""
        self.setup()
        try:
            core = NoMoCore(self.test_workspace)
            
            profile = {
                "ignore_list": ["crypto", "nft", "blockchain"]
            }
            
            assert core.should_ignore("Crypto News", profile) == True, "Should ignore crypto"
            assert core.should_ignore("NFT Marketplace", profile) == True, "Should ignore NFT"
            assert core.should_ignore("Blockchain Technology", profile) == True, "Should ignore blockchain"
            assert core.should_ignore("Python Programming", profile) == False, "Should not ignore Python"
            assert core.should_ignore("Machine Learning", profile) == False, "Should not ignore ML"
            
            print("✓ test_should_ignore PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_should_ignore FAILED: {e}")
            return False
        finally:
            self.teardown()
    
    def test_should_ignore_empty_list(self):
        """Test should_ignore with empty ignore list."""
        self.setup()
        try:
            core = NoMoCore(self.test_workspace)
            
            profile = {"ignore_list": []}
            
            assert core.should_ignore("Anything", profile) == False, "Should not ignore when list is empty"
            
            print("✓ test_should_ignore_empty_list PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_should_ignore_empty_list FAILED: {e}")
            return False
        finally:
            self.teardown()
    
    def test_check_relevance(self):
        """Test the check_relevance function."""
        self.setup()
        try:
            core = NoMoCore(self.test_workspace)
            
            profile = {
                "expert": ["Python", "Docker"],
                "intermediate": ["Kubernetes"],
                "novice": ["Rust"]
            }
            
            trend_python = {"name": "Python Framework", "description": "A new Python library"}
            assert core.check_relevance(trend_python, profile) == True, "Should be relevant for expert skill"
            
            trend_rust = {"name": "Rust Tutorial", "description": "Learn Rust programming"}
            assert core.check_relevance(trend_rust, profile) == True, "Should be relevant for novice skill"
            
            trend_java = {"name": "Java Framework", "description": "Enterprise Java development"}
            assert core.check_relevance(trend_java, profile) == False, "Should not be relevant for unrelated skill"
            
            print("✓ test_check_relevance PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_check_relevance FAILED: {e}")
            return False
        finally:
            self.teardown()
    
    def test_check_relevance_no_skills(self):
        """Test check_relevance when user has no skills defined."""
        self.setup()
        try:
            core = NoMoCore(self.test_workspace)
            
            profile = {
                "expert": [],
                "intermediate": [],
                "novice": []
            }
            
            trend = {"name": "Anything", "description": "Some technology"}
            assert core.check_relevance(trend, profile) == True, "Should assume relevant when no skills defined"
            
            print("✓ test_check_relevance_no_skills PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_check_relevance_no_skills FAILED: {e}")
            return False
        finally:
            self.teardown()
    
    def test_update_history(self):
        """Test updating the historical log."""
        self.setup()
        try:
            core = NoMoCore(self.test_workspace)
            
            core.initialize()
            core.update_history("Test Topic")
            
            content = core.profile_file.read_text(encoding="utf-8")
            assert "Test Topic" in content, "History should contain the topic"
            assert datetime.now().strftime("%Y-%m-%d") in content, "History should contain today's date"
            
            print("✓ test_update_history PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_update_history FAILED: {e}")
            return False
        finally:
            self.teardown()
    
    def test_load_sources(self):
        """Test loading RSS sources from OPML file."""
        self.setup()
        try:
            core = NoMoCore(self.test_workspace)
            
            core.initialize()
            
            sources = core._load_sources()
            
            assert isinstance(sources, list), "Sources should be a list"
            assert len(sources) > 0, "Should load default sources"
            assert all(url.startswith("http") for url in sources), "All sources should be URLs"
            
            print("✓ test_load_sources PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_load_sources FAILED: {e}")
            return False
        finally:
            self.teardown()
    
    def run_all(self):
        """Run all core tests."""
        print("\n=== Running Core Tests ===\n")
        
        tests = [
            self.test_load_profile_empty,
            self.test_load_profile_with_data,
            self.test_should_ignore,
            self.test_should_ignore_empty_list,
            self.test_check_relevance,
            self.test_check_relevance_no_skills,
            self.test_update_history,
            self.test_load_sources,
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
        
        print(f"\n=== Core Tests Complete ===")
        print(f"Passed: {passed}, Failed: {failed}")
        
        return passed, failed


if __name__ == "__main__":
    test_workspace = Path(__file__).parent.parent.parent / "testrun" / "nomo" / "test_core_workspace"
    tester = TestCore(test_workspace)
    tester.run_all()

"""
NoMo E2E Skill Test - Tests the complete User Journey

User Journey:
1. Installation: User installs NoMo skill
2. Initialization: User runs "init" → creates nomo_config/ with user_profile.md and sources.opml
3. Fetch Loop: User runs "check <topic>" → harvests GitHub, RSS, filters against profile
4. Output: Report written to nomo_results/YYYY-MM-DD-Topic_Summary.md

Usage:
    uv run python test_e2e.py
"""

import sys
import shutil
from pathlib import Path
from datetime import datetime

# Add scripts to path for imports
scripts_path = Path(__file__).parent.parent.parent / "skills" / "nomo" / "scripts"
sys.path.insert(0, str(scripts_path))

from nomo import NoMo


class NoMoE2ETest:
    """End-to-End test suite for NoMo skill following the User Journey."""

    def __init__(self, test_workspace: Path):
        self.test_workspace = test_workspace
        self.nomo = None
        self.results = {
            "passed": 0,
            "failed": 0,
            "errors": []
        }

    def setup(self):
        """Clean up test workspace before test."""
        if self.test_workspace.exists():
            shutil.rmtree(self.test_workspace)
        self.test_workspace.mkdir(parents=True, exist_ok=True)
        self.nomo = NoMo(str(self.test_workspace))

    def teardown(self):
        """Clean up test workspace after test."""
        if self.test_workspace.exists():
            shutil.rmtree(self.test_workspace)

    def assert_true(self, condition: bool, message: str) -> bool:
        """Assert condition is true, track result."""
        if condition:
            self.results["passed"] += 1
            return True
        else:
            self.results["failed"] += 1
            self.results["errors"].append(message)
            return False

    def assert_file_exists(self, file_path: Path, description: str) -> bool:
        """Assert file exists, track result."""
        exists = file_path.exists()
        if exists:
            self.results["passed"] += 1
            return True
        else:
            self.results["failed"] += 1
            self.results["errors"].append(f"{description} not found: {file_path}")
            return False

    def assert_contains(self, content: str, expected: str, description: str) -> bool:
        """Assert content contains expected string."""
        contains = expected in content
        if contains:
            self.results["passed"] += 1
            return True
        else:
            self.results["failed"] += 1
            self.results["errors"].append(f"{description}: expected '{expected}' not found")
            return False

    # ==========================================================================
    # STEP 1: INITIALIZATION (User Journey Step 2)
    # ==========================================================================

    def test_step_1_initialization(self):
        """
        Test: User invokes "init" → NoMo creates nomo_config/ directory
        Expected:
        - nomo_config/ directory exists
        - user_profile.md exists with template content
        - sources.opml exists with RSS feeds
        """
        print("\n" + "=" * 60)
        print("STEP 1: INITIALIZATION")
        print("=" * 60)

        self.setup()
        try:
            # User invokes init
            result = self.nomo.init()

            print(f"Init result: {result[:80]}...")

            # Verify nomo_config/ directory exists
            config_dir = self.test_workspace / "nomo_config"
            self.assert_file_exists(config_dir, "Config directory")

            # Verify user_profile.md exists
            profile_file = config_dir / "user_profile.md"
            self.assert_file_exists(profile_file, "User profile file")

            # Verify sources.opml exists
            sources_file = config_dir / "sources.opml"
            self.assert_file_exists(sources_file, "Sources OPML file")

            # Verify nomo_results/ directory exists
            results_dir = self.test_workspace / "nomo_results"
            self.assert_file_exists(results_dir, "Results directory")

            # Verify profile template content
            profile_content = profile_file.read_text(encoding="utf-8")
            self.assert_contains(profile_content, "## Identity", "Profile Identity section")
            self.assert_contains(profile_content, "## Knowledge Baseline", "Profile Knowledge section")
            self.assert_contains(profile_content, "## Ignore List", "Profile Ignore List section")
            self.assert_contains(profile_content, "## Historical Log", "Profile Historical Log section")

            # Verify OPML content
            opml_content = sources_file.read_text(encoding="utf-8")
            self.assert_contains(opml_content, "<?xml version=\"1.0\"?>", "OPML XML declaration")
            self.assert_contains(opml_content, "<opml", "OPML root element")
            self.assert_contains(opml_content, "xmlUrl=\"", "OPML feed URLs")

            print("✓ Initialization test completed")
            return True

        except Exception as e:
            self.results["failed"] += 1
            self.results["errors"].append(f"Initialization test failed with exception: {e}")
            print(f"✗ Initialization test failed: {e}")
            return False
        finally:
            self.teardown()

    # ==========================================================================
    # STEP 2: FETCH LOOP - GitHub Harvesting (User Journey Step 3)
    # ==========================================================================

    def test_step_2_github_harvesting(self):
        """
        Test: User runs "check Python" → GitHub harvester fetches repositories
        Expected:
        - GitHub API returns repository data
        - Data includes stars, forks, language, velocity score
        """
        print("\n" + "=" * 60)
        print("STEP 2: GITHUB HARVESTING")
        print("=" * 60)

        self.setup()
        try:
            # Initialize first
            self.nomo.init()

            # Test GitHub harvesting directly
            github_data = self.nomo.github.fetch_velocity("Python")

            print(f"Fetched {len(github_data)} GitHub results")

            # Verify we got results (could be real data or mock data)
            self.assert_true(len(github_data) > 0, "GitHub data should not be empty")

            # Check structure of first result
            if github_data:
                first_result = github_data[0]
                if "error" not in first_result:
                    self.assert_true("name" in first_result, "GitHub result should have 'name'")
                    self.assert_true("stars" in first_result, "GitHub result should have 'stars'")
                    self.assert_true("velocity_score" in first_result, "GitHub result should have 'velocity_score'")
                    print(f"✓ First repo: {first_result.get('name', 'N/A')} "
                          f"({first_result.get('stars', 0)} stars, "
                          f"{first_result.get('velocity_score', 'N/A')} velocity)")

            print("✓ GitHub harvesting test completed")
            return True

        except Exception as e:
            self.results["failed"] += 1
            self.results["errors"].append(f"GitHub harvesting test failed with exception: {e}")
            print(f"✗ GitHub harvesting test failed: {e}")
            return False
        finally:
            self.teardown()

    # ==========================================================================
    # STEP 3: FETCH LOOP - RSS Harvesting (User Journey Step 3)
    # ==========================================================================

    def test_step_3_rss_harvesting(self):
        """
        Test: User runs "check Python" → RSS harvester fetches from OPML sources
        Expected:
        - OPML file is parsed
        - RSS feeds are fetched (or mock data used on failure)
        - Articles are filtered by keyword
        """
        print("\n" + "=" * 60)
        print("STEP 3: RSS HARVESTING")
        print("=" * 60)

        self.setup()
        try:
            # Initialize first
            self.nomo.init()

            # Test RSS harvesting directly
            sources_file = self.test_workspace / "nomo_config" / "sources.opml"
            rss_data = self.nomo.rss.fetch_narrative("Python", sources_file)

            print(f"Fetched {len(rss_data)} RSS results")

            # Verify we got results
            self.assert_true(len(rss_data) > 0, "RSS data should not be empty")

            # Check structure of results
            for article in rss_data:
                if "error" not in article:
                    self.assert_true("title" in article, "RSS article should have 'title'")
                    self.assert_true("relevance" in article, "RSS article should have 'relevance'")
                    break

            print("✓ RSS harvesting test completed")
            return True

        except Exception as e:
            self.results["failed"] += 1
            self.results["errors"].append(f"RSS harvesting test failed with exception: {e}")
            print(f"✗ RSS harvesting test failed: {e}")
            return False
        finally:
            self.teardown()

    # ==========================================================================
    # STEP 4: PROFILE FILTERING (User Journey Step 3)
    # ==========================================================================

    def test_step_4_profile_filtering(self):
        """
        Test: User has ignore list → Topics in ignore list are skipped
        Expected:
        - check_trends("Crypto") returns skip message when Crypto is in ignore list
        """
        print("\n" + "=" * 60)
        print("STEP 4: PROFILE FILTERING")
        print("=" * 60)

        self.setup()
        try:
            # Initialize first
            self.nomo.init()

            # Modify profile to add "Crypto" to ignore list
            profile_file = self.test_workspace / "nomo_config" / "user_profile.md"
            profile_content = profile_file.read_text(encoding="utf-8")
            profile_content = profile_content.replace(
                "## Ignore List\n- Crypto",
                "## Ignore List\n- Crypto\n- NFT"
            )
            profile_file.write_text(profile_content, encoding="utf-8")

            # Test that ignored topic is skipped
            result = self.nomo.check_trends("Crypto News")

            print(f"Filter result: {result}")

            self.assert_contains(result, "ignore list", "Should mention ignore list")
            self.assert_contains(result, "Skipping", "Should indicate skipping")

            print("✓ Profile filtering test completed")
            return True

        except Exception as e:
            self.results["failed"] += 1
            self.results["errors"].append(f"Profile filtering test failed with exception: {e}")
            print(f"✗ Profile filtering test failed: {e}")
            return False
        finally:
            self.teardown()

    # ==========================================================================
    # STEP 5: OUTPUT GENERATION (User Journey Step 4)
    # ==========================================================================

    def test_step_5_output_generation(self):
        """
        Test: User runs "check Python" → Report written to nomo_results/
        Expected:
        - Markdown report is created
        - Report contains Executive Summary, GitHub Trends, Narrative Trends
        - Report filename follows format: YYYY-MM-DD-Topic_Summary.md
        """
        print("\n" + "=" * 60)
        print("STEP 5: OUTPUT GENERATION")
        print("=" * 60)

        self.setup()
        try:
            # Initialize first
            self.nomo.init()

            # Run check_trends
            report_path = self.nomo.check_trends("Python")

            print(f"Report path: {report_path}")

            # Verify report file exists
            report_file = Path(report_path)
            self.assert_file_exists(report_file, "Report file")

            # Verify filename format
            expected_pattern = datetime.now().strftime("%Y-%m-%d") + "-Python_Summary.md"
            self.assert_true(expected_pattern in report_path, f"Filename should contain '{expected_pattern}'")

            # Verify report content
            report_content = report_file.read_text(encoding="utf-8")
            self.assert_contains(report_content, "# NoMo Report: Python", "Report title")
            self.assert_contains(report_content, "## Executive Summary", "Executive Summary section")
            self.assert_contains(report_content, "## GitHub Trends", "GitHub Trends section")
            self.assert_contains(report_content, "## Narrative Trends", "Narrative Trends section")
            self.assert_contains(report_content, "## Action Items", "Action Items section")
            self.assert_contains(report_content, "## Risk Assessment", "Risk Assessment section")

            # Verify summary can be extracted
            summary = self.nomo.get_summary(report_path)
            print(f"Extracted summary: {summary[:80]}...")
            self.assert_true(len(summary) > 0, "Summary should not be empty")

            print("✓ Output generation test completed")
            return True

        except Exception as e:
            self.results["failed"] += 1
            self.results["errors"].append(f"Output generation test failed with exception: {e}")
            print(f"✗ Output generation test failed: {e}")
            return False
        finally:
            self.teardown()

    # ==========================================================================
    # STEP 6: HISTORICAL LOG (User Journey Step 3 & 4)
    # ==========================================================================

    def test_step_6_historical_log(self):
        """
        Test: After check_trends, profile is updated with historical log
        Expected:
        - user_profile.md contains entry for the topic
        """
        print("\n" + "=" * 60)
        print("STEP 6: HISTORICAL LOG")
        print("=" * 60)

        self.setup()
        try:
            # Initialize first
            self.nomo.init()

            # Run check_trends
            topic = "Rust Programming"
            self.nomo.check_trends(topic)

            # Verify historical log was updated
            profile_file = self.test_workspace / "nomo_config" / "user_profile.md"
            profile_content = profile_file.read_text(encoding="utf-8")

            today = datetime.now().strftime("%Y-%m-%d")
            self.assert_contains(profile_content, today, "Historical log should contain today's date")
            self.assert_contains(profile_content, topic, "Historical log should contain the topic")
            self.assert_contains(profile_content, "Generated report on", "Historical log entry format")

            print("✓ Historical log test completed")
            return True

        except Exception as e:
            self.results["failed"] += 1
            self.results["errors"].append(f"Historical log test failed with exception: {e}")
            print(f"✗ Historical log test failed: {e}")
            return False
        finally:
            self.teardown()

    # ==========================================================================
    # RUN ALL TESTS
    # ==========================================================================

    def run_all(self):
        """Run all E2E tests following the User Journey."""
        print("\n" + "=" * 70)
        print(" NoMo E2E Skill Test Suite - User Journey Validation ")
        print("=" * 70)
        print(f"Test workspace: {self.test_workspace}")
        print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 70)

        tests = [
            ("Step 1: Initialization", self.test_step_1_initialization),
            ("Step 2: GitHub Harvesting", self.test_step_2_github_harvesting),
            ("Step 3: RSS Harvesting", self.test_step_3_rss_harvesting),
            ("Step 4: Profile Filtering", self.test_step_4_profile_filtering),
            ("Step 5: Output Generation", self.test_step_5_output_generation),
            ("Step 6: Historical Log", self.test_step_6_historical_log),
        ]

        for test_name, test_func in tests:
            try:
                test_func()
            except Exception as e:
                self.results["failed"] += 1
                self.results["errors"].append(f"{test_name} crashed: {e}")
                print(f"✗ {test_name} crashed: {e}")

        # Print summary
        print("\n" + "=" * 70)
        print(" E2E TEST SUMMARY ")
        print("=" * 70)
        print(f"Total assertions: {self.results['passed'] + self.results['failed']}")
        print(f"Passed: {self.results['passed']}")
        print(f"Failed: {self.results['failed']}")

        if self.results['errors']:
            print("\nErrors:")
            for error in self.results['errors']:
                print(f"  - {error}")

        if self.results['failed'] == 0:
            print("\n🎉 All E2E tests passed! User Journey is working correctly.")
        else:
            print(f"\n⚠️  {self.results['failed']} assertion(s) failed.")

        print("=" * 70)

        return self.results['failed'] == 0


if __name__ == "__main__":
    # Create test workspace
    project_root = Path(__file__).parent.parent.parent
    test_workspace = project_root / "testrun" / "nomo" / "e2e_test_workspace"

    # Run tests
    tester = NoMoE2ETest(test_workspace)
    success = tester.run_all()

    # Exit with appropriate code
    sys.exit(0 if success else 1)

"""
Test cases for NoMo harvesters.

Tests GitHub and RSS harvesting functionality.
"""

import sys
from pathlib import Path
from datetime import datetime

# Add scripts to path
scripts_path = Path(__file__).parent.parent.parent / "skills" / "nomo" / "scripts"
sys.path.insert(0, str(scripts_path))

from harvesters import GitHubHarvester, RSSHarvester, LLMSynthesizer


class TestHarvesters:
    """Test cases for harvesters."""
    
    def test_github_harvester_mock_data(self):
        """Test that GitHub harvester returns mock data when API fails."""
        try:
            harvester = GitHubHarvester()
            
            results = harvester.fetch_velocity("test-keyword-xyz")
            
            assert isinstance(results, list), "Results should be a list"
            assert len(results) > 0, "Should return at least one result"
            
            first = results[0]
            assert "name" in first, "Result should have name"
            assert "url" in first, "Result should have url"
            assert "velocity_score" in first, "Result should have velocity_score"
            
            print("✓ test_github_harvester_mock_data PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_github_harvester_mock_data FAILED: {e}")
            return False
        except Exception as e:
            print(f"✗ test_github_harvester_mock_data FAILED with exception: {e}")
            return False
    
    def test_github_harvester_velocity_calculation(self):
        """Test the velocity score calculation."""
        try:
            harvester = GitHubHarvester()
            
            high_item = {"stargazers_count": 15000}
            assert harvester._calculate_velocity(high_item) == "High", "Should be High for >10000 stars"
            
            med_item = {"stargazers_count": 5000}
            assert harvester._calculate_velocity(med_item) == "Medium", "Should be Medium for >1000 stars"
            
            low_item = {"stargazers_count": 500}
            assert harvester._calculate_velocity(low_item) == "Low", "Should be Low for <1000 stars"
            
            print("✓ test_github_harvester_velocity_calculation PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_github_harvester_velocity_calculation FAILED: {e}")
            return False
    
    def test_rss_harvester_mock_data(self):
        """Test that RSS harvester returns mock data when feeds fail."""
        try:
            harvester = RSSHarvester()
            
            results = harvester.fetch_narrative("test", ["http://invalid-url-that-does-not-exist.com/rss"])
            
            assert isinstance(results, list), "Results should be a list"
            assert len(results) > 0, "Should return at least one result"
            
            first = results[0]
            assert "title" in first, "Result should have title"
            assert "url" in first, "Result should have url"
            assert "relevance" in first, "Result should have relevance"
            
            print("✓ test_rss_harvester_mock_data PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_rss_harvester_mock_data FAILED: {e}")
            return False
        except Exception as e:
            print(f"✗ test_rss_harvester_mock_data FAILED with exception: {e}")
            return False
    
    def test_rss_harvester_relevance_calculation(self):
        """Test the relevance score calculation."""
        try:
            harvester = RSSHarvester()
            
            title_high = "Python Tutorial"
            desc_high = "Learn programming"
            assert harvester._calculate_relevance(title_high, desc_high, "python") == "High", "Should be High when keyword in title"
            
            title_med = "Programming Guide"
            desc_many = "Python is great. Python is easy. Python is popular."
            assert harvester._calculate_relevance(title_med, desc_many, "python") == "High", "Should be High when keyword appears 3+ times"
            
            title_none = "Programming Guide"
            desc_once = "Python is a language"
            assert harvester._calculate_relevance(title_none, desc_once, "python") == "Medium", "Should be Medium when keyword appears once"
            
            print("✓ test_rss_harvester_relevance_calculation PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_rss_harvester_relevance_calculation FAILED: {e}")
            return False
    
    def test_rss_harvester_xml_cleaning(self):
        """Test XML content cleaning."""
        try:
            harvester = RSSHarvester()
            
            cdata_text = "<![CDATA[Some content]]>"
            assert harvester._clean_xml(cdata_text) == "Some content", "Should remove CDATA"
            
            html_text = "<p>Some <b>bold</b> text</p>"
            assert harvester._clean_xml(html_text) == "Some bold text", "Should remove HTML tags"
            
            entity_text = "Text with &lt;tags&gt; and &quot;quotes&quot;"
            assert "<tags>" in harvester._clean_xml(entity_text), "Should decode &lt; and &gt;"
            assert '"' in harvester._clean_xml(entity_text), "Should decode &quot;"
            
            print("✓ test_rss_harvester_xml_cleaning PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_rss_harvester_xml_cleaning FAILED: {e}")
            return False
    
    def test_llm_synthesizer_summary(self):
        """Test the synthesizer summary generation."""
        try:
            synthesizer = LLMSynthesizer()
            
            github_repos = [{"name": "test/repo"}]
            rss_articles = [{"title": "Test Article"}]
            
            summary = synthesizer._generate_summary("Test Topic", github_repos, rss_articles)
            
            assert "Test Topic" in summary, "Summary should mention the topic"
            assert "1" in summary or "repository" in summary, "Summary should mention repositories"
            assert "1" in summary or "article" in summary, "Summary should mention articles"
            
            print("✓ test_llm_synthesizer_summary PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_llm_synthesizer_summary FAILED: {e}")
            return False
    
    def test_llm_synthesizer_action_items(self):
        """Test action item generation based on skill level."""
        try:
            synthesizer = LLMSynthesizer()
            
            expert_profile = {"expert": ["python"], "novice": []}
            expert_actions = synthesizer._generate_action_items("python", [], expert_profile)
            assert any("contributing" in action.lower() for action in expert_actions), "Expert should see contributing actions"
            
            novice_profile = {"expert": [], "novice": ["rust"]}
            novice_actions = synthesizer._generate_action_items("rust", [], novice_profile)
            assert any("getting started" in action.lower() or "explore" in action.lower() for action in novice_actions), "Novice should see learning actions"
            
            print("✓ test_llm_synthesizer_action_items PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_llm_synthesizer_action_items FAILED: {e}")
            return False
    
    def test_llm_synthesizer_risk_assessment(self):
        """Test risk assessment generation."""
        try:
            synthesizer = LLMSynthesizer()
            
            safe_articles = [{"title": "Great New Feature"}, {"title": "Awesome Update"}]
            safe_risks = synthesizer._generate_risk_assessment("Topic", safe_articles)
            assert any("No significant concerns" in risk for risk in safe_risks), "Should indicate no concerns"
            
            concern_articles = [{"title": "Deprecated Feature"}, {"title": "Issues Found"}]
            concern_risks = synthesizer._generate_risk_assessment("Topic", concern_articles)
            assert any("concerns" in risk.lower() for risk in concern_risks), "Should mention concerns"
            
            print("✓ test_llm_synthesizer_risk_assessment PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_llm_synthesizer_risk_assessment FAILED: {e}")
            return False
    
    def run_all(self):
        """Run all harvester tests."""
        print("\n=== Running Harvester Tests ===\n")
        
        tests = [
            self.test_github_harvester_mock_data,
            self.test_github_harvester_velocity_calculation,
            self.test_rss_harvester_mock_data,
            self.test_rss_harvester_relevance_calculation,
            self.test_rss_harvester_xml_cleaning,
            self.test_llm_synthesizer_summary,
            self.test_llm_synthesizer_action_items,
            self.test_llm_synthesizer_risk_assessment,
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
        
        print(f"\n=== Harvester Tests Complete ===")
        print(f"Passed: {passed}, Failed: {failed}")
        
        return passed, failed


if __name__ == "__main__":
    tester = TestHarvesters()
    tester.run_all()

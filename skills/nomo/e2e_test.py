"""
Quick E2E test for NoMo skill
"""
import sys
import shutil
from pathlib import Path
from datetime import datetime

# Add scripts to path
sys.path.insert(0, str(Path(__file__).parent / 'scripts'))

from nomo import NoMo

def run_e2e_test():
    test_workspace = Path(__file__).parent / 'testrun' / 'e2e_quick_test'
    
    # Clean up
    if test_workspace.exists():
        shutil.rmtree(test_workspace)
    test_workspace.mkdir(parents=True, exist_ok=True)
    
    print("=" * 60)
    print("NoMo E2E Quick Test")
    print("=" * 60)
    print(f"Test workspace: {test_workspace}")
    
    # Create NoMo instance
    nomo = NoMo(str(test_workspace))
    
    # Step 1: Initialization
    print("\n[Step 1] Initialization...")
    result = nomo.init()
    print(f"Init result: {result[:60]}...")
    
    # Check files created
    config_dir = test_workspace / 'nomo_config'
    profile_file = config_dir / 'user_profile.md'
    sources_file = config_dir / 'sources.opml'
    results_dir = test_workspace / 'nomo_results'
    
    assert config_dir.exists(), "Config dir not created"
    assert profile_file.exists(), "Profile file not created"
    assert sources_file.exists(), "Sources file not created"
    assert results_dir.exists(), "Results dir not created"
    print("✓ Initialization passed")
    
    # Step 2: Check trends
    print("\n[Step 2] Checking trends for 'Python'...")
    report_path = nomo.check_trends('Python')
    print(f"Report generated: {report_path}")
    
    report_file = Path(report_path)
    assert report_file.exists(), "Report file not created"
    
    content = report_file.read_text(encoding='utf-8')
    assert '# NoMo Report: Python' in content, "Report title missing"
    assert '## Executive Summary' in content, "Executive Summary missing"
    assert '## GitHub Trends' in content, "GitHub Trends missing"
    print("✓ Report generation passed")
    
    # Step 3: Summary extraction
    print("\n[Step 3] Extracting summary...")
    summary = nomo.get_summary(report_path)
    print(f"Summary: {summary[:80]}...")
    assert len(summary) > 0, "Summary is empty"
    print("✓ Summary extraction passed")
    
    # Cleanup
    shutil.rmtree(test_workspace)
    
    print("\n" + "=" * 60)
    print("✅ All E2E tests passed!")
    print("=" * 60)
    return True

if __name__ == '__main__':
    try:
        run_e2e_test()
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

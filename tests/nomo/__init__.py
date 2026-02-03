"""
NoMo Skill Test Suite

This package contains tests for the NoMo skill.
Run tests using: python test_runner.py

Structure:
    nomo/                      # Project root
    ├── skills/
    │   └── nomo/              # The skill
    ├── tests/nomo/            # Tests for the skill
    └── testrun/nomo/          # Test execution data
"""

import sys
from pathlib import Path

# Add scripts directory to path for imports
# Path: tests/nomo/__init__.py -> skills/nomo/scripts
scripts_path = Path(__file__).parent.parent.parent / "skills" / "nomo" / "scripts"
if str(scripts_path) not in sys.path:
    sys.path.insert(0, str(scripts_path))

"""
Skill File Validation Tests

Tests that validate the structure and content of skill files:
- SKILL.md (YAML frontmatter, required sections)
- requirements.txt (format, content)
- Directory structure (required files and folders)

These tests ensure the skill package is valid and complete.
"""

import sys
import re
from pathlib import Path
from datetime import datetime

# Add scripts to path
scripts_path = Path(__file__).parent.parent.parent / "skills" / "nomo" / "scripts"
sys.path.insert(0, str(scripts_path))


class TestSkillFiles:
    """Test cases for skill file validation."""
    
    def __init__(self):
        # Path: tests/nomo/test_skill_files.py -> skills/nomo
        self.skill_root = Path(__file__).parent.parent.parent / "skills" / "nomo"
        self.skill_md = self.skill_root / "SKILL.md"
        self.requirements_txt = self.skill_root / "requirements.txt"
        self.scripts_dir = self.skill_root / "scripts"
        self.references_dir = self.skill_root / "references"
    
    def _parse_yaml_simple(self, yaml_text: str) -> dict:
        """
        Simple YAML parser for basic key-value pairs.
        Handles:
        - key: value
        - key: "value"
        - key: 'value'
        """
        result = {}
        for line in yaml_text.strip().split('\n'):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            # Match key: value patterns
            match = re.match(r'^(\w+):\s*(.*)$', line)
            if match:
                key = match.group(1)
                value = match.group(2).strip()
                
                # Remove quotes if present
                if (value.startswith('"') and value.endswith('"')) or \
                   (value.startswith("'") and value.endswith("'")):
                    value = value[1:-1]
                
                result[key] = value
        
        return result
    
    def test_skill_md_exists(self):
        """Test that SKILL.md exists."""
        try:
            assert self.skill_md.exists(), f"SKILL.md should exist at {self.skill_md}"
            print("✓ test_skill_md_exists PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_skill_md_exists FAILED: {e}")
            return False
    
    def test_skill_md_yaml_frontmatter(self):
        """Test that SKILL.md has valid YAML frontmatter."""
        try:
            assert self.skill_md.exists(), "SKILL.md must exist"
            
            content = self.skill_md.read_text(encoding="utf-8")
            
            # Check for YAML frontmatter delimiters
            assert content.startswith("---"), "SKILL.md should start with YAML frontmatter delimiter"
            
            # Extract frontmatter
            match = re.search(r'^---\s*\n(.*?)\n---\s*\n', content, re.DOTALL)
            assert match, "SKILL.md should have YAML frontmatter between --- delimiters"
            
            frontmatter_text = match.group(1)
            
            # Parse YAML using simple parser
            frontmatter = self._parse_yaml_simple(frontmatter_text)
            
            # Check required fields
            assert "name" in frontmatter, "YAML frontmatter should have 'name' field"
            assert "description" in frontmatter, "YAML frontmatter should have 'description' field"
            
            # Validate field values
            assert frontmatter["name"] == "nomo", f"Name should be 'nomo', got '{frontmatter['name']}'"
            assert len(frontmatter["description"]) > 50, "Description should be comprehensive (>50 chars)"
            
            print("✓ test_skill_md_yaml_frontmatter PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_skill_md_yaml_frontmatter FAILED: {e}")
            return False
    
    def test_skill_md_required_sections(self):
        """Test that SKILL.md has all required sections."""
        try:
            assert self.skill_md.exists(), "SKILL.md must exist"
            
            content = self.skill_md.read_text(encoding="utf-8")
            
            required_sections = [
                "## Project Structure",
                "## Available Commands",
                "## Testing",
                "## Dependencies",
            ]
            
            for section in required_sections:
                assert section in content, f"SKILL.md should have section: {section}"
            
            print("✓ test_skill_md_required_sections PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_skill_md_required_sections FAILED: {e}")
            return False
    
    def test_skill_md_code_examples(self):
        """Test that SKILL.md has code examples."""
        try:
            assert self.skill_md.exists(), "SKILL.md must exist"
            
            content = self.skill_md.read_text(encoding="utf-8")
            
            # Check for code blocks
            assert "```bash" in content, "SKILL.md should have bash code examples"
            assert "```python" in content, "SKILL.md should have Python code examples"
            
            print("✓ test_skill_md_code_examples PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_skill_md_code_examples FAILED: {e}")
            return False
    
    def test_skill_md_links(self):
        """Test that SKILL.md links are valid (internal links only)."""
        try:
            assert self.skill_md.exists(), "SKILL.md must exist"
            
            content = self.skill_md.read_text(encoding="utf-8")
            
            # Find all markdown links [text](path)
            links = re.findall(r'\[([^\]]+)\]\(([^)]+)\)', content)
            
            for text, path in links:
                # Skip external links (http/https)
                if path.startswith("http://") or path.startswith("https://"):
                    continue
                
                # Skip anchor links
                if path.startswith("#"):
                    continue
                
                # Check internal file links
                if path.startswith("scripts/") or path.startswith("references/"):
                    linked_file = self.skill_root / path
                    assert linked_file.exists(), f"Linked file should exist: {path}"
            
            print("✓ test_skill_md_links PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_skill_md_links FAILED: {e}")
            return False
    
    def test_requirements_txt_exists(self):
        """Test that requirements.txt exists."""
        try:
            assert self.requirements_txt.exists(), f"requirements.txt should exist at {self.requirements_txt}"
            print("✓ test_requirements_txt_exists PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_requirements_txt_exists FAILED: {e}")
            return False
    
    def test_requirements_txt_content(self):
        """Test that requirements.txt has appropriate content."""
        try:
            assert self.requirements_txt.exists(), "requirements.txt must exist"
            
            content = self.requirements_txt.read_text(encoding="utf-8")
            
            # Check for comments explaining stdlib-only nature
            assert "stdlib" in content.lower() or "standard library" in content.lower(), \
                "requirements.txt should mention stdlib-only nature"
            
            # Should not have actual package dependencies (this is a stdlib-only project)
            lines = content.strip().split("\n")
            for line in lines:
                line = line.strip()
                # Skip comments and empty lines
                if not line or line.startswith("#"):
                    continue
                # Check that there are no package==version lines
                if "==" in line or ">=" in line or "<=" in line:
                    assert False, f"requirements.txt should not have package dependencies: {line}"
            
            print("✓ test_requirements_txt_content PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_requirements_txt_content FAILED: {e}")
            return False
    
    def test_scripts_directory_structure(self):
        """Test that scripts/ directory has required files."""
        try:
            required_files = [
                "__init__.py",
                "__main__.py",
                "init.py",
                "nomo.py",
                "core.py",
                "harvesters.py",
                "output.py",
            ]
            
            for file_name in required_files:
                file_path = self.scripts_dir / file_name
                assert file_path.exists(), f"Required script file should exist: {file_name}"
            
            print("✓ test_scripts_directory_structure PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_scripts_directory_structure FAILED: {e}")
            return False
    
    def test_references_directory_exists(self):
        """Test that references/ directory exists."""
        try:
            assert self.references_dir.exists(), f"references/ directory should exist at {self.references_dir}"
            print("✓ test_references_directory_exists PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_references_directory_exists FAILED: {e}")
            return False
    
    def test_skill_md_has_usage_examples(self):
        """Test that SKILL.md has usage examples for all commands."""
        try:
            assert self.skill_md.exists(), "SKILL.md must exist"
            
            content = self.skill_md.read_text(encoding="utf-8")
            
            # Check for init examples
            assert "init.py" in content or "python -m scripts init" in content, \
                "SKILL.md should have init usage examples"
            
            # Check for check examples
            assert 'check "' in content or "check '" in content, \
                "SKILL.md should have check usage examples"
            
            print("✓ test_skill_md_has_usage_examples PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_skill_md_has_usage_examples FAILED: {e}")
            return False
    
    def test_skill_md_documentation_completeness(self):
        """Test that SKILL.md documentation is comprehensive."""
        try:
            assert self.skill_md.exists(), "SKILL.md must exist"
            
            content = self.skill_md.read_text(encoding="utf-8")
            
            # Check minimum length
            assert len(content) > 2000, "SKILL.md should be comprehensive (>2000 chars)"
            
            # Check for key concepts
            key_concepts = [
                "Subtractive Curation",
                "GitHub",
                "RSS",
                "profile",
                "report",
            ]
            
            for concept in key_concepts:
                assert concept.lower() in content.lower(), f"SKILL.md should mention: {concept}"
            
            print("✓ test_skill_md_documentation_completeness PASSED")
            return True
        except AssertionError as e:
            print(f"✗ test_skill_md_documentation_completeness FAILED: {e}")
            return False
    
    def run_all(self):
        """Run all skill file validation tests."""
        print("\n=== Running Skill File Validation Tests ===\n")
        
        tests = [
            self.test_skill_md_exists,
            self.test_skill_md_yaml_frontmatter,
            self.test_skill_md_required_sections,
            self.test_skill_md_code_examples,
            self.test_skill_md_links,
            self.test_requirements_txt_exists,
            self.test_requirements_txt_content,
            self.test_scripts_directory_structure,
            self.test_references_directory_exists,
            self.test_skill_md_has_usage_examples,
            self.test_skill_md_documentation_completeness,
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
        
        print(f"\n=== Skill File Validation Tests Complete ===")
        print(f"Passed: {passed}, Failed: {failed}")
        
        return passed, failed


if __name__ == "__main__":
    tester = TestSkillFiles()
    tester.run_all()

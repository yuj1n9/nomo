"""
NoMo True E2E Test - Simulates an AI Agent using the skill

This test simulates how an end user would interact with NoMo through an AI agent:
1. Agent reads SKILL.md to understand available commands
2. User asks agent to "initialize NoMo here"
3. User asks agent to "check trends for Python"
4. Agent uses the skill and returns results to user

Usage:
    cd skills/nomo
    uv run python ../../tests/nomo/test_e2e_agent.py
"""

import sys
import shutil
import subprocess
from pathlib import Path
from datetime import datetime


class AgentSimulator:
    """
    Simulates an AI Agent that uses the NoMo skill.
    
    The agent:
    1. Reads SKILL.md to understand available commands
    2. Executes commands on behalf of the user
    3. Returns results in natural language
    """
    
    def __init__(self, skill_path: Path, workspace: Path):
        self.skill_path = skill_path
        self.workspace = workspace
        self.skill_md = skill_path / "SKILL.md"
        self.scripts_path = skill_path / "scripts"
        
    def read_skill_documentation(self) -> str:
        """Agent reads SKILL.md to understand the skill."""
        if not self.skill_md.exists():
            raise FileNotFoundError(f"SKILL.md not found at {self.skill_md}")
        return self.skill_md.read_text(encoding="utf-8")
    
    def parse_available_commands(self, skill_content: str) -> dict:
        """Agent parses SKILL.md to find available commands."""
        commands = {}
        
        # Parse init command
        if "Initialize NoMo" in skill_content or "init" in skill_content:
            commands["init"] = {
                "description": "Initialize NoMo in workspace",
                "triggers": ["initialize NoMo", "init NoMo", "set up NoMo"],
                "script": self.scripts_path / "init.py"
            }
        
        # Parse check command
        if "Check Trends" in skill_content or "check" in skill_content:
            commands["check"] = {
                "description": "Check trends for a topic",
                "triggers": ["check trends", "what's happening", "show me trends"],
                "script": self.scripts_path / "__main__.py"
            }
            
        return commands
    
    def execute_skill_command(self, command: str, *args) -> tuple:
        """
        Agent executes a skill command using subprocess.
        
        Args:
            command: The command to execute (init, check)
            *args: Additional arguments
            
        Returns:
            (stdout, stderr, return_code)
        """
        if command == "init":
            # Use init.py standalone tool
            cmd = [
                sys.executable,
                str(self.scripts_path / "init.py"),
                str(self.workspace)
            ]
        elif command == "check":
            # Use module interface: python -m scripts check <topic>
            topic = args[0] if args else "Python"
            cmd = [
                sys.executable, "-m", "scripts",
                "check", topic
            ]
        else:
            raise ValueError(f"Unknown command: {command}")
        
        # Execute command in skill directory
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=str(self.skill_path)
        )
        
        return result.stdout, result.stderr, result.returncode
    
    def process_user_request(self, user_input: str) -> str:
        """
        Agent processes user request and uses appropriate skill command.
        
        Args:
            user_input: Natural language input from user
            
        Returns:
            Agent response to user
        """
        user_lower = user_input.lower()
        
        # Check for init triggers
        init_triggers = ["initialize", "init", "set up"]
        if any(trigger in user_lower for trigger in init_triggers) and "nomo" in user_lower:
            return self.handle_initialize_request()
        
        # Check for check triggers
        check_triggers = ["check", "trends", "what's happening", "show me"]
        if any(trigger in user_lower for trigger in check_triggers):
            # Extract topic
            topic = self._extract_topic(user_input)
            return self.handle_check_request(topic)
        
        return "I'm not sure how to help with that. You can ask me to initialize NoMo or check trends for a topic."
    
    def _extract_topic(self, user_input: str) -> str:
        """Extract topic from user input."""
        # Simple extraction - look for quoted text or last few words
        if '"' in user_input:
            parts = user_input.split('"')
            if len(parts) >= 2:
                return parts[1]
        
        # Common patterns
        patterns = [
            "check trends for",
            "what's happening in",
            "show me trends about",
            "check"
        ]
        
        user_lower = user_input.lower()
        for pattern in patterns:
            if pattern in user_lower:
                topic = user_input.lower().split(pattern)[-1].strip()
                # Remove punctuation
                topic = topic.rstrip(".!?")
                if topic:
                    return topic
        
        return "Python"  # Default topic
    
    def handle_initialize_request(self) -> str:
        """Handle 'initialize NoMo' request."""
        stdout, stderr, returncode = self.execute_skill_command("init")
        
        if returncode == 0:
            # Verify initialization worked
            config_dir = self.workspace / "nomo_config"
            if config_dir.exists():
                return f"✅ NoMo initialized successfully!\n\nI've created:\n- {self.workspace / 'nomo_config'}\n- {self.workspace / 'nomo_results'}\n\nNext, edit your user_profile.md to customize your preferences."
            else:
                return "⚠️ Initialization may have failed. Config directory not found."
        else:
            return f"❌ Initialization failed:\n{stderr}"
    
    def handle_check_request(self, topic: str) -> str:
        """Handle 'check trends' request."""
        # First check if NoMo is initialized
        config_dir = self.workspace / "nomo_config"
        if not config_dir.exists():
            return "NoMo hasn't been initialized yet. Let me do that first.\n\n" + self.handle_initialize_request()
        
        stdout, stderr, returncode = self.execute_skill_command("check", topic)
        
        if returncode == 0:
            # Extract report path from output
            report_path = None
            for line in stdout.split('\n'):
                if 'Report generated:' in line or 'Report saved to:' in line:
                    report_path = line.split(':', 1)[-1].strip()
                    break
            
            if report_path and Path(report_path).exists():
                # Read summary
                summary = self._extract_summary_from_report(report_path)
                return f"📊 I've generated a report on **{topic}**!\n\n**Summary:** {summary}\n\nFull report saved to:\n`{report_path}`"
            else:
                return f"📊 Analysis complete for **{topic}**!\n\n{stdout}"
        else:
            return f"❌ Failed to check trends:\n{stderr}"
    
    def _extract_summary_from_report(self, report_path: str) -> str:
        """Extract executive summary from report."""
        try:
            content = Path(report_path).read_text(encoding="utf-8")
            # Find Executive Summary section
            lines = content.split('\n')
            in_summary = False
            summary_lines = []
            
            for line in lines:
                if '## Executive Summary' in line:
                    in_summary = True
                    continue
                if in_summary:
                    if line.startswith('##') or line.startswith('# '):
                        break
                    if line.strip():
                        summary_lines.append(line.strip())
            
            return ' '.join(summary_lines)[:200] + "..." if summary_lines else "Report generated successfully."
        except Exception:
            return "Report generated successfully."


class NoMoE2EAgentTest:
    """E2E test that simulates an AI agent using the NoMo skill."""
    
    def __init__(self, test_workspace: Path):
        self.test_workspace = test_workspace
        self.skill_path = Path(__file__).parent.parent.parent / "skills" / "nomo"
        self.agent = None
        self.results = {
            "tests": [],
            "passed": 0,
            "failed": 0
        }
    
    def setup(self):
        """Set up test environment."""
        if self.test_workspace.exists():
            shutil.rmtree(self.test_workspace)
        self.test_workspace.mkdir(parents=True, exist_ok=True)
        self.agent = AgentSimulator(self.skill_path, self.test_workspace)
    
    def teardown(self):
        """Clean up test environment."""
        if self.test_workspace.exists():
            shutil.rmtree(self.test_workspace)
    
    def record_result(self, test_name: str, passed: bool, details: str = ""):
        """Record test result."""
        self.results["tests"].append({
            "name": test_name,
            "passed": passed,
            "details": details
        })
        if passed:
            self.results["passed"] += 1
        else:
            self.results["failed"] += 1
    
    # ==================================================================
    # E2E TEST CASES
    # ==================================================================
    
    def test_skill_documentation_exists(self):
        """Test: SKILL.md exists and is readable by agent."""
        print("\n" + "=" * 60)
        print("TEST 1: Skill Documentation")
        print("=" * 60)
        
        try:
            content = self.agent.read_skill_documentation()
            passed = len(content) > 0 and "NoMo" in content
            self.record_result("SKILL.md readable", passed, f"Content length: {len(content)}")
            print(f"✓ SKILL.md found ({len(content)} chars)")
            return passed
        except Exception as e:
            self.record_result("SKILL.md readable", False, str(e))
            print(f"✗ Failed: {e}")
            return False
    
    def test_agent_parses_commands(self):
        """Test: Agent can parse available commands from SKILL.md."""
        print("\n" + "=" * 60)
        print("TEST 2: Command Parsing")
        print("=" * 60)
        
        try:
            content = self.agent.read_skill_documentation()
            commands = self.agent.parse_available_commands(content)
            
            has_init = "init" in commands
            has_check = "check" in commands
            
            self.record_result("Parse init command", has_init)
            self.record_result("Parse check command", has_check)
            
            print(f"✓ Found commands: {list(commands.keys())}")
            return has_init and has_check
        except Exception as e:
            self.record_result("Command parsing", False, str(e))
            print(f"✗ Failed: {e}")
            return False
    
    def test_user_journey_initialize(self):
        """
        Test: User asks agent to "initialize NoMo here"
        Expected: Agent initializes NoMo, creates config files
        """
        print("\n" + "=" * 60)
        print("TEST 3: User Journey - Initialize NoMo")
        print("=" * 60)
        
        try:
            # Simulate user request
            user_input = "Hey, initialize NoMo here."
            response = self.agent.process_user_request(user_input)
            
            print(f"User: {user_input}")
            print(f"Agent: {response[:100]}...")
            
            # Verify initialization
            config_dir = self.test_workspace / "nomo_config"
            profile_file = config_dir / "user_profile.md"
            sources_file = config_dir / "sources.opml"
            results_dir = self.test_workspace / "nomo_results"
            
            checks = [
                (config_dir.exists(), "Config directory created"),
                (profile_file.exists(), "Profile file created"),
                (sources_file.exists(), "Sources file created"),
                (results_dir.exists(), "Results directory created"),
                ("initialized successfully" in response.lower(), "Success message shown")
            ]
            
            all_passed = True
            for check, desc in checks:
                self.record_result(f"Init: {desc}", check)
                if not check:
                    all_passed = False
            
            return all_passed
        except Exception as e:
            self.record_result("Initialize NoMo", False, str(e))
            print(f"✗ Failed: {e}")
            return False
    
    def test_user_journey_check_trends(self):
        """
        Test: User asks agent to "check trends for Python"
        Expected: Agent generates report, returns summary
        """
        print("\n" + "=" * 60)
        print("TEST 4: User Journey - Check Trends")
        print("=" * 60)
        
        try:
            # First initialize
            self.agent.process_user_request("initialize NoMo")
            
            # Then check trends
            user_input = "Check trends for Python"
            response = self.agent.process_user_request(user_input)
            
            print(f"User: {user_input}")
            print(f"Agent: {response[:150]}...")
            
            # Verify report was created
            results_dir = self.test_workspace / "nomo_results"
            reports = list(results_dir.glob("*_Summary.md"))
            
            has_report = len(reports) > 0
            has_summary = "Summary:" in response or "report" in response.lower()
            
            self.record_result("Report generated", has_report, f"Found {len(reports)} reports")
            self.record_result("Summary provided", has_summary)
            
            if reports:
                print(f"✓ Report created: {reports[0].name}")
            
            return has_report and has_summary
        except Exception as e:
            self.record_result("Check trends", False, str(e))
            print(f"✗ Failed: {e}")
            return False
    
    def test_user_journey_complete_workflow(self):
        """
        Test: Complete workflow - init, check, verify output format
        """
        print("\n" + "=" * 60)
        print("TEST 5: Complete User Journey")
        print("=" * 60)
        
        try:
            # Step 1: Initialize
            print("\n[Step 1] Initializing...")
            init_response = self.agent.process_user_request("initialize NoMo")
            print(f"Agent: {init_response[:80]}...")
            
            # Step 2: Check trends
            print("\n[Step 2] Checking trends...")
            check_response = self.agent.process_user_request("What's happening in AI?")
            print(f"Agent: {check_response[:80]}...")
            
            # Step 3: Verify report format
            print("\n[Step 3] Verifying report...")
            results_dir = self.test_workspace / "nomo_results"
            reports = list(results_dir.glob("*_Summary.md"))
            
            if not reports:
                self.record_result("Complete workflow", False, "No report generated")
                return False
            
            report = reports[0]
            content = report.read_text(encoding="utf-8")
            
            required_sections = [
                "# NoMo Report:",
                "## Executive Summary",
                "## GitHub Trends",
                "## Narrative Trends",
                "## Action Items",
                "## Risk Assessment"
            ]
            
            all_sections_present = True
            for section in required_sections:
                has_section = section in content
                self.record_result(f"Report has {section}", has_section)
                if not has_section:
                    all_sections_present = False
            
            if all_sections_present:
                print(f"✓ All required sections present in report")
            
            return all_sections_present
        except Exception as e:
            self.record_result("Complete workflow", False, str(e))
            print(f"✗ Failed: {e}")
            return False
    
    def run_all(self):
        """Run all E2E tests."""
        print("\n" + "=" * 70)
        print(" NoMo True E2E Test - Agent Simulation ")
        print("=" * 70)
        print(f"Skill path: {self.skill_path}")
        print(f"Test workspace: {self.test_workspace}")
        print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 70)
        
        tests = [
            ("Skill Documentation", self.test_skill_documentation_exists),
            ("Command Parsing", self.test_agent_parses_commands),
            ("Initialize NoMo", self.test_user_journey_initialize),
            ("Check Trends", self.test_user_journey_check_trends),
            ("Complete Workflow", self.test_user_journey_complete_workflow),
        ]
        
        for test_name, test_func in tests:
            self.setup()
            try:
                test_func()
            except Exception as e:
                self.record_result(test_name, False, f"Crashed: {e}")
                print(f"✗ {test_name} crashed: {e}")
            finally:
                self.teardown()
        
        # Print summary
        print("\n" + "=" * 70)
        print(" E2E TEST SUMMARY ")
        print("=" * 70)
        print(f"Total checks: {len(self.results['tests'])}")
        print(f"Passed: {self.results['passed']}")
        print(f"Failed: {self.results['failed']}")
        
        if self.results['failed'] > 0:
            print("\nFailed checks:")
            for test in self.results['tests']:
                if not test['passed']:
                    print(f"  - {test['name']}: {test['details']}")
        
        if self.results['failed'] == 0:
            print("\n🎉 All E2E tests passed! Skill works as documented.")
        else:
            print(f"\n⚠️  {self.results['failed']} check(s) failed.")
        
        print("=" * 70)
        
        return self.results['failed'] == 0


if __name__ == "__main__":
    # Create test workspace
    project_root = Path(__file__).parent.parent.parent
    test_workspace = project_root / "testrun" / "nomo" / "e2e_agent_test"
    
    # Run tests
    tester = NoMoE2EAgentTest(test_workspace)
    success = tester.run_all()
    
    sys.exit(0 if success else 1)

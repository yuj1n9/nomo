"""
NoMo (No More FOMO) - A Sanity Filter for Engineers
Main entry point for the NoMo skill.
"""

import os
import sys
from datetime import datetime
from typing import Optional
from pathlib import Path

from .core import NoMoCore
from .harvesters import GitHubHarvester, RSSHarvester
from .output import OutputEngine


class NoMo:
    """Main NoMo skill class."""
    
    def __init__(self, workspace_path: str = "."):
        self.workspace = Path(workspace_path).resolve()
        self.config_dir = self.workspace / "nomo_config"
        self.results_dir = self.workspace / "nomo_results"
        self.core = NoMoCore(self.workspace)
        self.github = GitHubHarvester()
        self.rss = RSSHarvester()
        self.output = OutputEngine(self.results_dir)
    
    def init(self) -> str:
        """
        Initialize NoMo in the workspace.
        Creates config directory and templates.
        """
        return self.core.initialize()
    
    def check_trends(self, topic: str) -> str:
        """
        Check trends for a specific topic.

        Args:
            topic: The topic to search for (e.g., "AI Coding", "RAG")

        Returns:
            Path to the generated report file
        """
        # Load user profile
        profile = self.core.load_profile()

        # Check if topic should be ignored
        if self.core.should_ignore(topic, profile):
            return f"Topic '{topic}' is in your ignore list. Skipping."

        # Harvest data from GitHub
        github_data = self.github.fetch_velocity(topic)

        # Harvest data from RSS feeds (using OPML file)
        rss_data = self.rss.fetch_narrative(topic, self.core.sources_file)
        
        # Synthesize findings
        findings = {
            "topic": topic,
            "github": github_data,
            "rss": rss_data,
            "timestamp": datetime.now().isoformat()
        }
        
        # Generate report
        report_path = self.output.generate_report(findings, profile)
        
        # Update historical log
        self.core.update_history(topic)
        
        return report_path
    
    def get_summary(self, report_path: str) -> str:
        """Get a one-sentence summary of a report."""
        return self.output.get_summary(report_path)


def main():
    """CLI entry point."""
    if len(sys.argv) < 2:
        print("Usage: python -m nomo <command> [args]")
        print("Commands:")
        print("  init              - Initialize NoMo in current directory")
        print("  check <topic>     - Check trends for a topic")
        return
    
    command = sys.argv[1]
    nomo = NoMo()
    
    if command == "init":
        result = nomo.init()
        print(result)
    elif command == "check" and len(sys.argv) >= 3:
        topic = " ".join(sys.argv[2:])
        result = nomo.check_trends(topic)
        print(f"Report generated: {result}")
    else:
        print("Unknown command or missing arguments")


if __name__ == "__main__":
    main()

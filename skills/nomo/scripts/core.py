"""
NoMo Core Module - Handles initialization, profile management, and filtering.
"""

import os
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional

import structlog

from .opml_parser import OPMLParser

logger = structlog.get_logger(__name__)


USER_PROFILE_TEMPLATE = """# NoMo User Profile

## Identity
- **Role:** Senior Backend Engineer
- **Goal:** Employment
- **Time Budget:** 15 mins per day

## Knowledge Baseline
- **Expert:** Python, PostgreSQL, Docker
- **Intermediate:** Kubernetes, AWS
- **Novice:** Rust, WebAssembly

## Ignore List
- Crypto
- Frontend frameworks
- NFT
- Blockchain

## Historical Log
<!-- NoMo will automatically add entries here -->
"""

SOURCES_OPML_TEMPLATE = """<?xml version="1.0" encoding="UTF-8"?>
<opml version="2.0">
  <head>
    <title>NoMo RSS Sources</title>
  </head>
  <body>
    <outline text="AI &amp; ML">
      <outline type="rss" text="OpenAI Blog" xmlUrl="https://openai.com/blog/rss.xml"/>
      <outline type="rss" text="Google AI Blog" xmlUrl="https://ai.googleblog.com/feeds/posts/default"/>
    </outline>
    <outline text="Programming">
      <outline type="rss" text="Hacker News" xmlUrl="https://news.ycombinator.com/rss"/>
      <outline type="rss" text="Dev.to" xmlUrl="https://dev.to/feed"/>
    </outline>
  </body>
</opml>
"""


class NoMoCore:
    """Core functionality for NoMo skill."""
    
    def __init__(self, workspace: Path):
        self.workspace = workspace
        self.config_dir = workspace / "nomo_config"
        self.results_dir = workspace / "nomo_results"
        self.profile_file = self.config_dir / "user_profile.md"
        self.sources_file = self.config_dir / "sources.opml"
        self.opml_parser = OPMLParser()
    
    def initialize(self) -> str:
        """
        Initialize NoMo workspace with config directories and templates.
        
        Returns:
            Status message
        """
        try:
            # Create directories
            self.config_dir.mkdir(parents=True, exist_ok=True)
            self.results_dir.mkdir(parents=True, exist_ok=True)
            
            # Create user profile template
            if not self.profile_file.exists():
                self.profile_file.write_text(USER_PROFILE_TEMPLATE, encoding="utf-8")
            
            # Create sources template
            if not self.sources_file.exists():
                self.sources_file.write_text(SOURCES_OPML_TEMPLATE, encoding="utf-8")
            
            return f"NoMo initialized successfully!\nConfig: {self.config_dir}\nResults: {self.results_dir}\n\nPlease edit {self.profile_file} to customize your preferences."
        except Exception as e:
            return f"Error initializing NoMo: {e}"
    
    def load_profile(self) -> Dict[str, Any]:
        """
        Parse user_profile.md into a structured dictionary.
        
        Returns:
            Dictionary containing profile data
        """
        profile = {
            "role": "",
            "goal": "",
            "time_budget": "",
            "expert": [],
            "intermediate": [],
            "novice": [],
            "ignore_list": [],
            "history": [],
            "sources": []
        }
        
        if not self.profile_file.exists():
            return profile
        
        content = self.profile_file.read_text(encoding="utf-8")
        
        # Parse Identity section
        identity_match = re.search(r'## Identity(.*?)##', content, re.DOTALL)
        if identity_match:
            identity_section = identity_match.group(1)
            role_match = re.search(r'\*\*Role:\*\*\s*(.+)', identity_section)
            goal_match = re.search(r'\*\*Goal:\*\*\s*(.+)', identity_section)
            budget_match = re.search(r'\*\*Time Budget:\*\*\s*(.+)', identity_section)
            
            if role_match:
                profile["role"] = role_match.group(1).strip()
            if goal_match:
                profile["goal"] = goal_match.group(1).strip()
            if budget_match:
                profile["time_budget"] = budget_match.group(1).strip()
        
        # Parse Knowledge Baseline
        knowledge_match = re.search(r'## Knowledge Baseline(.*?)##', content, re.DOTALL)
        if knowledge_match:
            knowledge_section = knowledge_match.group(1)
            
            expert_match = re.search(r'\*\*Expert:\*\*\s*(.+)', knowledge_section)
            if expert_match:
                profile["expert"] = [s.strip() for s in expert_match.group(1).split(",")]
            
            intermediate_match = re.search(r'\*\*Intermediate:\*\*\s*(.+)', knowledge_section)
            if intermediate_match:
                profile["intermediate"] = [s.strip() for s in intermediate_match.group(1).split(",")]
            
            novice_match = re.search(r'\*\*Novice:\*\*\s*(.+)', knowledge_section)
            if novice_match:
                profile["novice"] = [s.strip() for s in novice_match.group(1).split(",")]
        
        # Parse Ignore List
        ignore_match = re.search(r'## Ignore List(.*?)(?:##|$)', content, re.DOTALL)
        if ignore_match:
            ignore_section = ignore_match.group(1)
            profile["ignore_list"] = [
                line.strip("- ").strip()
                for line in ignore_section.strip().split("\n")
                if line.strip().startswith("-")
            ]
        
        # Parse Historical Log
        history_match = re.search(r'## Historical Log(.*?)$', content, re.DOTALL)
        if history_match:
            history_section = history_match.group(1)
            profile["history"] = [
                line.strip("- ").strip()
                for line in history_section.strip().split("\n")
                if line.strip().startswith("-")
            ]
        
        # Load sources from OPML
        profile["sources"] = self._load_sources()
        
        return profile
    
    def _load_sources(self) -> List[str]:
        """Load RSS sources from OPML file."""
        return self.opml_parser.get_feed_urls(self.sources_file)
    
    def should_ignore(self, topic: str, profile: Dict[str, Any]) -> bool:
        """
        Check if a topic should be ignored based on user profile.
        
        Args:
            topic: The topic to check
            profile: User profile dictionary
            
        Returns:
            True if topic should be ignored
        """
        topic_lower = topic.lower()
        ignore_list = [item.lower() for item in profile.get("ignore_list", [])]
        
        for ignore_item in ignore_list:
            if ignore_item in topic_lower:
                return True
        
        return False
    
    def update_history(self, topic: str) -> None:
        """
        Add an entry to the historical log in user_profile.md.
        
        Args:
            topic: The topic that was searched
        """
        if not self.profile_file.exists():
            return
        
        content = self.profile_file.read_text(encoding="utf-8")
        timestamp = datetime.now().strftime("%Y-%m-%d")
        new_entry = f"- {timestamp}: Generated report on \"{topic}\""
        
        # Append to Historical Log section
        if "## Historical Log" in content:
            content = content + f"\n{new_entry}"
            self.profile_file.write_text(content, encoding="utf-8")
    
    def check_relevance(self, trend: Dict[str, Any], profile: Dict[str, Any]) -> bool:
        """
        Check if a trend is relevant to the user based on their profile.
        
        Args:
            trend: Trend data dictionary
            profile: User profile dictionary
            
        Returns:
            True if trend is relevant
        """
        trend_text = str(trend).lower()
        
        # Check against expert skills (high relevance)
        expert_skills = [s.lower() for s in profile.get("expert", [])]
        for skill in expert_skills:
            if skill in trend_text:
                return True
        
        # Check against intermediate skills (medium relevance)
        intermediate_skills = [s.lower() for s in profile.get("intermediate", [])]
        for skill in intermediate_skills:
            if skill in trend_text:
                return True
        
        # Check against novice skills (learning interest)
        novice_skills = [s.lower() for s in profile.get("novice", [])]
        for skill in novice_skills:
            if skill in trend_text:
                return True
        
        # If user has no skills defined, assume relevant
        if not expert_skills and not intermediate_skills and not novice_skills:
            return True
        
        return False

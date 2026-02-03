"""
LLM Synthesizer - Synthesizes harvested data into structured insights.
"""

from datetime import datetime
from typing import Dict, List, Any

import structlog

logger = structlog.get_logger(__name__)


class LLMSynthesizer:
    """Synthesizes harvested data into structured insights."""

    def synthesize(self, findings: Dict[str, Any], profile: Dict[str, Any]) -> Dict[str, Any]:
        """
        Synthesize findings into a structured report.

        Args:
            findings: Raw data from harvesters
            profile: User profile

        Returns:
            Structured report data
        """
        topic = findings.get("topic", "Unknown Topic")
        github_data = findings.get("github", [])
        rss_data = findings.get("rss", [])

        logger.info("Synthesizing findings", topic=topic, github_count=len(github_data), rss_count=len(rss_data))

        # Filter out error entries
        github_repos = [r for r in github_data if "error" not in r]
        rss_articles = [a for a in rss_data if "error" not in a]

        # Generate insights
        insights = {
            "topic": topic,
            "executive_summary": self._generate_summary(topic, github_repos, rss_articles),
            "github_trends": self._analyze_github_trends(github_repos),
            "narrative_trends": self._analyze_narrative_trends(rss_articles),
            "action_items": self._generate_action_items(topic, github_repos, profile),
            "risk_assessment": self._generate_risk_assessment(topic, rss_articles),
            "timestamp": findings.get("timestamp", datetime.now().isoformat())
        }

        logger.info("Synthesis complete", topic=topic)
        return insights

    def _generate_summary(self, topic: str, github_repos: List[Dict], rss_articles: List[Dict]) -> str:
        """Generate a one-sentence executive summary."""
        repo_count = len(github_repos)
        article_count = len(rss_articles)

        if repo_count > 0 and article_count > 0:
            top_repo = github_repos[0].get("name", "a trending repository")
            return f"{topic} shows strong momentum with {repo_count} active repositories and {article_count} recent articles, led by {top_repo}."
        elif repo_count > 0:
            return f"{topic} has {repo_count} repositories gaining traction on GitHub."
        elif article_count > 0:
            return f"{topic} is generating discussion with {article_count} recent articles."
        else:
            return f"Limited data available for {topic} at this time."

    def _analyze_github_trends(self, repos: List[Dict]) -> List[Dict]:
        """Analyze GitHub repository trends."""
        trends = []
        for repo in repos[:3]:  # Top 3
            trends.append({
                "name": repo.get("name"),
                "description": repo.get("description", "No description"),
                "stars": repo.get("stars", 0),
                "language": repo.get("language", "Unknown"),
                "velocity": repo.get("velocity_score", "Unknown"),
                "url": repo.get("url")
            })
        return trends

    def _analyze_narrative_trends(self, articles: List[Dict]) -> List[Dict]:
        """Analyze narrative trends from articles."""
        trends = []
        for article in articles[:3]:  # Top 3
            trends.append({
                "title": article.get("title"),
                "source": article.get("source", "Unknown"),
                "relevance": article.get("relevance", "Medium"),
                "url": article.get("url")
            })
        return trends

    def _generate_action_items(self, topic: str, repos: List[Dict], profile: Dict) -> List[str]:
        """Generate actionable items based on findings."""
        actions = []

        # Check user's skill level
        expert_skills = [s.lower() for s in profile.get("expert", [])]
        novice_skills = [s.lower() for s in profile.get("novice", [])]

        topic_lower = topic.lower()

        if any(topic_lower in skill for skill in expert_skills):
            actions.append(f"Consider contributing to a {topic} open-source project")
            actions.append(f"Mentor others learning {topic}")
        elif any(topic_lower in skill for skill in novice_skills):
            actions.append(f"Clone and explore the top {topic} repository")
            actions.append(f"Read the getting started guide for {topic}")
        else:
            actions.append(f"Bookmark {topic} for future reference")
            actions.append(f"Follow the top {topic} repositories on GitHub")

        if repos:
            top_repo = repos[0]
            actions.append(f"Check out {top_repo.get('name')} ({top_repo.get('url')})")

        return actions

    def _generate_risk_assessment(self, topic: str, articles: List[Dict]) -> List[str]:
        """Generate risk assessment based on available data."""
        risks = []

        # Analyze article sentiment/titles for concerns
        concern_keywords = ["deprecated", "issues", "problems", "concerns", "criticism", "alternatives"]

        concern_count = 0
        for article in articles:
            title = article.get("title", "").lower()
            if any(kw in title for kw in concern_keywords):
                concern_count += 1

        if concern_count == 0:
            risks.append("No significant concerns found in recent coverage")
        else:
            risks.append(f"{concern_count} articles mention potential concerns - worth investigating")

        # Add general risk assessment
        if len(articles) < 2:
            risks.append("Limited community discussion - early adoption risk")
        else:
            risks.append("Active community discussion indicates stability")

        return risks

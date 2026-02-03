"""
RSS Harvester - Fetches and parses RSS/Atom feeds using feedparser.

This module depends on OPMLParser to get the list of RSS feed sources.
"""

from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional

import feedparser
import structlog
from dateutil import parser as date_parser

from .opml_parser import OPMLParser

logger = structlog.get_logger(__name__)


class RSSHarvester:
    """Harvests articles from RSS feeds using feedparser."""

    def __init__(self, opml_parser: Optional[OPMLParser] = None):
        self.headers = {
            "User-Agent": "NoMo-Skill/1.0 (RSS Reader; https://github.com/nomo)"
        }
        self.opml_parser = opml_parser or OPMLParser()

    def fetch_narrative(
        self,
        keyword: str,
        opml_path: Path,
        max_sources: int = 3,
        max_articles: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Fetch and filter RSS articles by keyword from feeds defined in OPML file.

        Args:
            keyword: Search keyword
            opml_path: Path to the OPML file containing RSS sources
            max_sources: Maximum number of sources to check
            max_articles: Maximum number of articles to return

        Returns:
            List of article summaries
        """
        results = []
        keyword_lower = keyword.lower()

        # Get feed URLs from OPML file
        source_list = self.opml_parser.get_feed_urls(opml_path)

        if not source_list:
            logger.warning("No RSS sources found in OPML file", path=str(opml_path))
            return self._get_mock_rss_data(keyword)

        logger.info("Fetching RSS articles", keyword=keyword, sources=len(source_list))

        for source_url in source_list[:max_sources]:
            try:
                articles = self._parse_feed(source_url, keyword_lower)
                results.extend(articles)
            except Exception as e:
                logger.error("Failed to parse RSS feed", url=source_url, error=str(e))
                results.append({
                    "source": source_url,
                    "error": str(e),
                    "message": "Failed to parse RSS feed"
                })

        # If no results or all errors, add mock data
        if not results or all("error" in r for r in results):
            logger.warning("No RSS results found, using mock data", keyword=keyword)
            results.extend(self._get_mock_rss_data(keyword))

        # Sort by relevance and return top articles
        sorted_results = self._sort_by_relevance(results)
        return sorted_results[:max_articles]

    def _parse_feed(self, feed_url: str, keyword: str) -> List[Dict[str, Any]]:
        """
        Parse an RSS feed and filter by keyword using feedparser.

        Args:
            feed_url: URL of the RSS feed
            keyword: Keyword to filter articles

        Returns:
            List of matching articles
        """
        articles = []

        logger.debug("Parsing RSS feed", url=feed_url)

        # Use feedparser to parse the feed
        parsed = feedparser.parse(feed_url, request_headers=self.headers)

        if parsed.bozo:
            logger.warning("Feed may be malformed", url=feed_url, error=parsed.get('bozo_exception'))

        # Get feed title for source attribution
        feed_title = parsed.feed.get('title', 'Unknown Source')

        for entry in parsed.entries:
            title = entry.get('title', 'No Title')
            link = entry.get('link', '')
            description = self._extract_description(entry)
            published = self._extract_date(entry)

            # Check if keyword matches
            content_text = f"{title} {description}".lower()
            if keyword in content_text:
                articles.append({
                    "title": title,
                    "url": link,
                    "description": description[:200] + "..." if len(description) > 200 else description,
                    "published": published,
                    "source": feed_title,
                    "relevance": self._calculate_relevance(title, description, keyword)
                })

        logger.info("Parsed RSS feed", url=feed_url, articles_found=len(articles))
        return articles

    def _extract_description(self, entry: Any) -> str:
        """Extract description/summary from feed entry."""
        # Try common fields for description
        for field in ['summary', 'description', 'content', 'value']:
            if hasattr(entry, field):
                value = getattr(entry, field)
                if isinstance(value, list) and value:
                    # Handle content array
                    return str(value[0].get('value', ''))
                elif value:
                    return str(value)
        return ""

    def _extract_date(self, entry: Any) -> str:
        """Extract and format publication date from feed entry."""
        # Try common date fields
        for field in ['published', 'updated', 'created', 'pubDate']:
            if hasattr(entry, field):
                date_str = getattr(entry, field)
                if date_str:
                    try:
                        parsed_date = date_parser.parse(date_str)
                        return parsed_date.strftime("%Y-%m-%d")
                    except Exception:
                        return date_str
        return datetime.now().strftime("%Y-%m-%d")

    def _calculate_relevance(self, title: str, description: str, keyword: str) -> str:
        """Calculate relevance score based on keyword frequency."""
        content = f"{title} {description}".lower()
        keyword_count = content.count(keyword)

        if keyword_count >= 3 or keyword in title.lower():
            return "High"
        elif keyword_count >= 1:
            return "Medium"
        else:
            return "Low"

    def _sort_by_relevance(self, articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Sort articles by relevance score."""
        relevance_order = {"High": 0, "Medium": 1, "Low": 2}

        # Separate errors from valid articles
        errors = [a for a in articles if "error" in a]
        valid = [a for a in articles if "error" not in a]

        # Sort valid articles by relevance
        sorted_valid = sorted(
            valid,
            key=lambda x: relevance_order.get(x.get("relevance", "Low"), 2)
        )

        return sorted_valid + errors

    def _get_mock_rss_data(self, keyword: str) -> List[Dict[str, Any]]:
        """Generate mock RSS data for demonstration."""
        return [
            {
                "title": f"The Future of {keyword}: 2024 Trends",
                "url": f"https://example.com/blog/{keyword.lower().replace(' ', '-')}-trends",
                "description": f"An in-depth analysis of how {keyword} is evolving and what developers need to know.",
                "published": datetime.now().strftime("%Y-%m-%d"),
                "source": "Tech Blog",
                "relevance": "High"
            },
            {
                "title": f"Getting Started with {keyword}",
                "url": f"https://example.com/guides/{keyword.lower().replace(' ', '-')}-intro",
                "description": f"A beginner-friendly guide to understanding {keyword} and its applications.",
                "published": (datetime.now() - timedelta(days=2)).strftime("%Y-%m-%d"),
                "source": "Developer Guide",
                "relevance": "Medium"
            },
            {
                "title": f"{keyword} vs Traditional Approaches",
                "url": f"https://example.com/comparisons/{keyword.lower().replace(' ', '-')}-comparison",
                "description": f"Comparing {keyword} with existing solutions and when to use each.",
                "published": (datetime.now() - timedelta(days=5)).strftime("%Y-%m-%d"),
                "source": "Engineering Blog",
                "relevance": "High"
            }
        ]

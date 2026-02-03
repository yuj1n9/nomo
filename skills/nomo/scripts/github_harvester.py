"""
GitHub Harvester - Fetches trending repositories from GitHub API.
"""

from datetime import datetime
from typing import Dict, List, Any, Optional

import requests
import structlog

logger = structlog.get_logger(__name__)


class GitHubHarvester:
    """Harvests trending repositories from GitHub."""

    GITHUB_API_URL = "https://api.github.com"

    def __init__(self, token: Optional[str] = None):
        self.headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "NoMo-Skill/1.0"
        }
        if token:
            self.headers["Authorization"] = f"token {token}"
        self.session = requests.Session()
        self.session.headers.update(self.headers)

    def fetch_velocity(self, keyword: str) -> List[Dict[str, Any]]:
        """
        Search for repositories related to keyword and return velocity metrics.

        Args:
            keyword: Search keyword

        Returns:
            List of repository data with star/fork counts
        """
        results = []

        try:
            query = keyword.replace(" ", "+")
            url = f"{self.GITHUB_API_URL}/search/repositories"
            params = {
                "q": query,
                "sort": "stars",
                "order": "desc",
                "per_page": 10
            }

            logger.info("Fetching GitHub repositories", keyword=keyword, url=url)

            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            for item in data.get("items", [])[:5]:
                repo_data = {
                    "name": item.get("full_name"),
                    "description": item.get("description", ""),
                    "url": item.get("html_url"),
                    "stars": item.get("stargazers_count", 0),
                    "forks": item.get("forks_count", 0),
                    "language": item.get("language", "Unknown"),
                    "created_at": item.get("created_at"),
                    "updated_at": item.get("updated_at"),
                    "velocity_score": self._calculate_velocity(item)
                }
                results.append(repo_data)

            logger.info("GitHub fetch successful", count=len(results))

        except requests.exceptions.HTTPError as e:
            logger.error("GitHub API HTTP error", error=str(e), status_code=e.response.status_code if e.response else None)
            results.append({
                "error": f"GitHub API error: {e.response.status_code if e.response else 'unknown'}",
                "message": "Rate limited or API unavailable. Using mock data."
            })
            results.extend(self._get_mock_github_data(keyword))
        except requests.exceptions.RequestException as e:
            logger.error("GitHub API request error", error=str(e))
            results.append({
                "error": str(e),
                "message": "Failed to fetch GitHub data. Using mock data."
            })
            results.extend(self._get_mock_github_data(keyword))

        return results

    def _calculate_velocity(self, item: Dict) -> str:
        """Calculate a velocity score based on stars and recency."""
        stars = item.get("stargazers_count", 0)

        if stars > 10000:
            return "High"
        elif stars > 1000:
            return "Medium"
        else:
            return "Low"

    def _get_mock_github_data(self, keyword: str) -> List[Dict[str, Any]]:
        """Generate mock GitHub data for demonstration."""
        logger.info("Using mock GitHub data", keyword=keyword)
        return [
            {
                "name": f"awesome-{keyword.lower().replace(' ', '-')}",
                "description": f"A curated list of awesome {keyword} resources",
                "url": f"https://github.com/example/awesome-{keyword.lower().replace(' ', '-')}",
                "stars": 5420,
                "forks": 320,
                "language": "Python",
                "velocity_score": "High"
            },
            {
                "name": f"{keyword.lower().replace(' ', '-')}-toolkit",
                "description": f"Production-ready toolkit for {keyword}",
                "url": f"https://github.com/example/{keyword.lower().replace(' ', '-')}-toolkit",
                "stars": 1234,
                "forks": 89,
                "language": "TypeScript",
                "velocity_score": "Medium"
            }
        ]

"""
OPML Parser - Parses OPML files to extract RSS feed URLs.
"""

from pathlib import Path
from typing import List, Dict, Any, Optional
from xml.etree import ElementTree as ET

import structlog

logger = structlog.get_logger(__name__)


class OPMLParser:
    """Parses OPML files to extract RSS feed sources."""

    def __init__(self):
        self.namespaces = {
            'opml': 'http://opml.org/spec2'
        }

    def parse_file(self, opml_path: Path) -> List[Dict[str, Any]]:
        """
        Parse an OPML file and extract all RSS feed sources.

        Args:
            opml_path: Path to the OPML file

        Returns:
            List of feed dictionaries with 'title', 'url', and 'category' keys
        """
        feeds = []

        if not opml_path.exists():
            logger.warning("OPML file not found", path=str(opml_path))
            return feeds

        try:
            logger.info("Parsing OPML file", path=str(opml_path))
            tree = ET.parse(opml_path)
            root = tree.getroot()

            # OPML structure: <opml><body><outline>...</outline></body></opml>
            body = root.find('body')
            if body is not None:
                feeds = self._parse_outlines(body)

            logger.info("OPML parsing complete", count=len(feeds))

        except ET.ParseError as e:
            logger.error("Failed to parse OPML file", error=str(e), path=str(opml_path))
        except Exception as e:
            logger.error("Error reading OPML file", error=str(e), path=str(opml_path))

        return feeds

    def _parse_outlines(self, element: ET.Element, category: str = "") -> List[Dict[str, Any]]:
        """
        Recursively parse outline elements to extract feeds.

        Args:
            element: Current XML element
            category: Current category name (from parent outline)

        Returns:
            List of feed dictionaries
        """
        feeds = []

        for outline in element.findall('outline'):
            text = outline.get('text', '')
            xml_url = outline.get('xmlUrl')
            outline_type = outline.get('type', '')

            # If this outline has an xmlUrl, it's a feed
            if xml_url and outline_type == 'rss':
                feeds.append({
                    'title': text,
                    'url': xml_url,
                    'category': category or 'Uncategorized',
                    'type': 'rss'
                })
                logger.debug("Found RSS feed", title=text, url=xml_url, category=category)
            # If it has children but no xmlUrl, it's a category
            elif len(outline) > 0:
                # Use text as category for children
                child_feeds = self._parse_outlines(outline, category=text if text else category)
                feeds.extend(child_feeds)

        return feeds

    def get_feed_urls(self, opml_path: Path) -> List[str]:
        """
        Get a simple list of feed URLs from an OPML file.

        Args:
            opml_path: Path to the OPML file

        Returns:
            List of RSS feed URLs
        """
        feeds = self.parse_file(opml_path)
        return [feed['url'] for feed in feeds]

    def get_feeds_by_category(self, opml_path: Path) -> Dict[str, List[Dict[str, str]]]:
        """
        Get feeds organized by category.

        Args:
            opml_path: Path to the OPML file

        Returns:
            Dictionary mapping category names to lists of feeds
        """
        feeds = self.parse_file(opml_path)
        categories: Dict[str, List[Dict[str, str]]] = {}

        for feed in feeds:
            category = feed['category']
            if category not in categories:
                categories[category] = []
            categories[category].append({
                'title': feed['title'],
                'url': feed['url']
            })

        return categories

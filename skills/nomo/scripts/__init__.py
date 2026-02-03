"""
NoMo (No More FOMO) - A Sanity Filter for Engineers

A skill that curates technical trends and protects engineers from information overload
by converting global technical noise into a calm, prioritized, and personalized learning stream.
"""

from .nomo import NoMo, main
from .core import NoMoCore
from .github_harvester import GitHubHarvester
from .rss_harvester import RSSHarvester
from .opml_parser import OPMLParser
from .synthesizer import LLMSynthesizer
from .output import OutputEngine

# Backwards compatibility - also available from harvesters module
from .harvesters import (
    GitHubHarvester as GitHubHarvesterCompat,
    RSSHarvester as RSSHarvesterCompat,
    LLMSynthesizer as LLMSynthesizerCompat,
)

__version__ = "1.0.0"
__all__ = [
    "NoMo",
    "NoMoCore",
    "GitHubHarvester",
    "RSSHarvester",
    "OPMLParser",
    "LLMSynthesizer",
    "OutputEngine",
    "main",
]

"""
NoMo Initialization Tool - Standalone script for initializing NoMo workspace.

This script can be run independently to set up the NoMo configuration
without importing the full nomo package.

Usage:
    python init.py [workspace_path]
    
Examples:
    python init.py                    # Initialize in current directory
    python init.py /path/to/workspace # Initialize in specific directory
"""

import os
import sys
from pathlib import Path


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


def initialize_nomo(workspace_path: str = ".") -> str:
    """
    Initialize NoMo workspace with config directories and templates.
    
    Args:
        workspace_path: Path to the workspace directory (default: current directory)
        
    Returns:
        Status message indicating success or failure
    """
    workspace = Path(workspace_path).resolve()
    
    # Validate path exists
    if not workspace.exists():
        return f"✗ Error: Directory does not exist: {workspace.absolute()}"
    
    # Validate path is a directory
    if not workspace.is_dir():
        return f"✗ Error: Path is not a directory: {workspace.absolute()}"
    
    config_dir = workspace / "nomo_config"
    results_dir = workspace / "nomo_results"
    profile_file = config_dir / "user_profile.md"
    sources_file = config_dir / "sources.opml"
    
    try:
        # Create directories
        config_dir.mkdir(parents=True, exist_ok=True)
        results_dir.mkdir(parents=True, exist_ok=True)
        
        files_created = []
        
        # Create user profile template
        if not profile_file.exists():
            profile_file.write_text(USER_PROFILE_TEMPLATE, encoding="utf-8")
            files_created.append(f"  - {profile_file}")
        
        # Create sources template
        if not sources_file.exists():
            sources_file.write_text(SOURCES_OPML_TEMPLATE, encoding="utf-8")
            files_created.append(f"  - {sources_file}")
        
        # Build success message
        message_lines = [
            "✓ NoMo initialized successfully!",
            "",
            f"Config directory: {config_dir}",
            f"Results directory: {results_dir}",
        ]
        
        if files_created:
            message_lines.extend(["", "Files created:"] + files_created)
        else:
            message_lines.append("\n(Profile and sources files already exist)")
        
        message_lines.extend([
            "",
            "Next steps:",
            f"  1. Edit {profile_file} to customize your preferences",
            f"  2. Edit {sources_file} to add RSS sources",
            "  3. Run 'python -m nomo check <topic>' to check trends"
        ])
        
        return "\n".join(message_lines)
        
    except PermissionError as e:
        return f"✗ Error: Permission denied - {e}\n\nTry running with appropriate permissions or choose a different directory."
    except Exception as e:
        return f"✗ Error initializing NoMo: {e}"


def main():
    """CLI entry point for initialization."""
    # Get workspace path from command line or use current directory
    if len(sys.argv) > 1:
        workspace_path = sys.argv[1]
    else:
        workspace_path = "."
    
    # Validate path
    workspace = Path(workspace_path)
    if not workspace.exists():
        print(f"✗ Error: Directory does not exist: {workspace.absolute()}")
        sys.exit(1)
    
    if not workspace.is_dir():
        print(f"✗ Error: Path is not a directory: {workspace.absolute()}")
        sys.exit(1)
    
    # Initialize
    result = initialize_nomo(workspace_path)
    print(result)


if __name__ == "__main__":
    main()

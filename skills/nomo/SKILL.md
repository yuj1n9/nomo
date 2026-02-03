---
name: "nomo"
description: "No More FOMO - A Sanity Filter skill that curates technical trends for engineers. Invoke when user wants to initialize NoMo, check tech trends, or generate personalized learning reports. Use when working with GitHub trending repositories, RSS feed aggregation, or creating personalized tech trend reports."
---

# NoMo (No More FOMO)

NoMo is an AI Agent Skill designed to act as a "Sanity Filter" for engineers. It protects users from information overload by converting global technical noise into a calm, prioritized, and highly personalized learning stream.

## Core Philosophy
Subtractive Curation: If NoMo doesn't report it, you don't need to worry about it today.

## Project Structure

```
nomo/                          # Project root
├── skills/
│   └── nomo/                  # The skill
│       ├── SKILL.md          # This documentation file (required)
│       ├── requirements.txt  # Dependencies (stdlib only)
│       ├── scripts/          # Python modules (executable code)
│       │   ├── __init__.py  # Package initialization and exports
│       │   ├── __main__.py  # Entry point for `python -m scripts`
│       │   ├── init.py      # Standalone initialization tool
│       │   ├── nomo.py      # Main skill class and CLI logic
│       │   ├── core.py      # Core functionality (init, profile management)
│       │   ├── harvesters.py # Data harvesting (GitHub, RSS)
│       │   └── output.py    # Report generation and file output
│       └── references/      # Documentation and reference materials
├── tests/nomo/                # Test suite (same level as skills/)
│   ├── __init__.py         # Test package initialization
│   ├── test_init.py        # Initialization tests
│   ├── test_core.py        # Core functionality tests
│   ├── test_harvesters.py  # Harvester tests
│   └── test_runner.py      # Automated test runner
└── testrun/nomo/              # Test execution data (timestamped folders)
```

## Available Commands

### 1. Initialize NoMo
Creates the configuration directory and templates in the workspace.

**Usage:**
```bash
# Using the standalone init tool (recommended)
cd skills/nomo/scripts
uvx python init.py
uvx python init.py /path/to/workspace

# Or via the module
uvx python -m scripts init

# Or invoke via agent:
Hey, initialize NoMo here.
```

**What it does:**
- Creates `nomo_config/` directory
- Creates `user_profile.md` template
- Creates `sources.opml` template
- Creates `nomo_results/` directory for outputs

**See also:** [init.py](scripts/init.py) - Standalone initialization tool with full implementation details.

### 2. Check Trends
Fetches and analyzes trends for a specific topic.

**Usage:**
```bash
# As a module
cd skills/nomo/scripts
uvx python -m scripts check "AI Coding"
uvx python -m scripts check "RAG"
uvx python -m scripts check "Python async"

# Or invoke via agent:
What's happening in AI Coding?
Check trends for RAG
Show me trends about Python async
```

**What it does:**
- Scans GitHub for trending repositories
- Reads RSS feeds for relevant articles
- Filters results against user profile
- Generates a markdown report in `nomo_results/`

## Testing

The skill includes a comprehensive test suite in the `tests/nomo/` directory (at the same level as `skills/`).

### Running Tests

```bash
cd tests/nomo

# Run all tests
uvx python test_runner.py

# Run specific test suites
uvx python test_runner.py init         # Initialization tests only
uvx python test_runner.py core         # Core functionality tests only
uvx python test_runner.py harvesters   # Harvester tests only

# Run individual test files
uvx python test_init.py
uvx python test_core.py
uvx python test_harvesters.py
```

### Test Structure

- **test_init.py** - Tests for initialization functionality
  - Directory creation
  - Template generation
  - Existing file handling
  - Error handling

- **test_core.py** - Tests for core functionality
  - Profile loading/parsing
  - Ignore list filtering
  - Relevance checking
  - History management

- **test_harvesters.py** - Tests for data harvesting
  - GitHub API integration (with mock data fallback)
  - RSS feed parsing
  - Relevance calculation
  - Report synthesis

### Test Output

Each test run creates a timestamped folder in `testrun/nomo/` (e.g., `testrun_20250203_181430/`):
- Contains isolated workspaces for each test suite
- Prevents test data pollution
- Includes `test_summary.txt` with results
- Facilitates debugging and comparison between runs

## User Profile Format (`nomo_config/user_profile.md`)

```markdown
# NoMo User Profile

## Identity
- **Role:** Senior Backend Engineer
- **Goal:** Employment / Learning / Hobby
- **Time Budget:** 15 mins per day

## Knowledge Baseline
- **Expert:** Python, PostgreSQL, Docker
- **Intermediate:** Kubernetes, AWS
- **Novice:** Rust, WebAssembly

## Ignore List
- Crypto
- Frontend frameworks
- Kubernetes (for now)

## Historical Log
- 2024-01-15: Generated report on "AI Coding Tools"
- 2024-01-16: Generated report on "Vector Databases"
```

## Output Format

Reports are saved to `nomo_results/YYYY-MM-DD-Topic_Summary.md` with:
- Executive Summary (1 sentence)
- Top Trends (filtered by relevance)
- Action Items (commands to try)
- Risk Assessment (counter-arguments)

## Module Reference

### Main Classes (in scripts/)

- `NoMo` - Main skill class that orchestrates all functionality
- `NoMoCore` - Handles initialization, profile management, and filtering
- `GitHubHarvester` - Fetches trending repositories from GitHub
- `RSSHarvester` - Harvests articles from RSS feeds
- `LLMSynthesizer` - Synthesizes data into structured insights
- `OutputEngine` - Generates markdown reports and handles file output

### Standalone Tools (in scripts/)

- `init.py` - Standalone initialization tool for setting up NoMo workspace

### Test Suite (in tests/nomo/)

- `test_runner.py` - Automated test runner with timestamped folders
- `test_init.py` - Initialization tests
- `test_core.py` - Core functionality tests
- `test_harvesters.py` - Harvester tests

### Usage as Python Module

```python
from scripts import NoMo

# Initialize
nomo = NoMo("/path/to/workspace")
result = nomo.init()

# Check trends
report_path = nomo.check_trends("AI Coding")
print(f"Report saved to: {report_path}")

# Get summary
summary = nomo.get_summary(report_path)
print(summary)
```

## Dependencies

- Python 3.8+
- Standard library only (no external dependencies)
  - `urllib` - For HTTP requests
  - `json` - For API response parsing
  - `re` - For text processing
  - `datetime` - For timestamps
  - `pathlib` - For file operations

# NoMo - Project Knowledge Base

**Generated:** 2026-02-03  
**Project:** NoMo (No More FOMO) - AI Agent Skill  
**Language:** Python 3.8+  

## OVERVIEW

NoMo is an AI Agent Skill acting as a "Sanity Filter" for engineers. It curates technical trends by harvesting GitHub repositories and RSS feeds, filtering against user preferences, and generating personalized markdown reports.

**Core Philosophy:** Subtractive Curation - If NoMo doesn't report it, you don't need to worry about it today.

## STRUCTURE

```
nomo/                          # Project root
├── skills/
│   └── nomo/                  # The skill
│       ├── SKILL.md          # Skill interface documentation
│       ├── requirements.txt  # Dependencies (external libraries)
│       ├── scripts/          # Python implementation
│       │   ├── __init__.py  # Package initialization
│       │   ├── __main__.py  # Entry point
│       │   ├── init.py      # Standalone init tool
│       │   ├── nomo.py      # Main NoMo class
│       │   ├── core.py      # NoMoCore class
│       │   ├── github_harvester.py  # GitHubHarvester class
│       │   ├── rss_harvester.py     # RSSHarvester with feedparser
│       │   ├── opml_parser.py       # OPMLParser for RSS sources
│       │   ├── synthesizer.py       # LLMSynthesizer class
│       │   ├── harvesters.py        # Backwards compatibility shim
│       │   └── output.py    # OutputEngine class
│       └── references/      # Documentation
├── tests/nomo/                # Test suite (same level as skills/)
│   ├── __init__.py         # Test package init
│   ├── test_init.py        # Initialization tests
│   ├── test_core.py        # Core functionality tests
│   ├── test_harvesters.py  # Harvester tests
│   └── test_runner.py      # Automated test runner
└── testrun/nomo/              # Test execution data (timestamped folders)
```

## WHERE TO LOOK

| Task | Location | Notes |
|------|----------|-------|
| Understand skill interface | `skills/nomo/SKILL.md` | Usage examples, commands |
| Main orchestration logic | `skills/nomo/scripts/nomo.py` | NoMo class, main() |
| Profile management | `skills/nomo/scripts/core.py` | NoMoCore class |
| Data harvesting | `skills/nomo/scripts/harvesters.py` | GitHubHarvester, RSSHarvester |
| Report generation | `skills/nomo/scripts/output.py` | OutputEngine class |
| Standalone init tool | `skills/nomo/scripts/init.py` | CLI initialization |
| Package exports | `skills/nomo/scripts/__init__.py` | Public API |
| Test suite | `tests/nomo/test_runner.py` | Automated testing |
| Requirements | `skills/nomo/requirements.txt` | Dependencies (stdlib only) |

## CODE MAP

| Symbol | Type | File | Role |
|--------|------|------|------|
| `NoMo` | Class | nomo.py | Main skill orchestrator |
| `NoMoCore` | Class | core.py | Config, profiles, filtering |
| `GitHubHarvester` | Class | github_harvester.py | GitHub API data fetch (requests) |
| `RSSHarvester` | Class | rss_harvester.py | RSS feed parsing (feedparser) |
| `OPMLParser` | Class | opml_parser.py | OPML file parsing |
| `LLMSynthesizer` | Class | synthesizer.py | Data synthesis |
| `OutputEngine` | Class | output.py | Markdown report generation |
| `main()` | Function | nomo.py | CLI entry point |

## CONVENTIONS

**Module Pattern:**
- Each module has a dedicated responsibility (core, harvesters, output)
- Classes map to functional domains (harvesting → GitHubHarvester, RSSHarvester)
- Templates defined as module-level constants (USER_PROFILE_TEMPLATE, SOURCES_OPML_TEMPLATE)

**Error Handling:**
- API failures fall back to mock data for demonstration
- Graceful degradation on network issues
- Try/except around all external calls

**File I/O:**
- Uses `pathlib.Path` exclusively
- UTF-8 encoding explicitly specified
- Directories created with `mkdir(parents=True, exist_ok=True)`

**Type Hints:**
- Used throughout for function signatures
- `Dict[str, Any]`, `List[Dict[str, Any]]`, `Optional[str]`

**Parallel Structure:**
- `skills/nomo/` - The skill implementation
- `tests/nomo/` - Tests for the skill (at same level as skills/)
- `testrun/nomo/` - Test execution data (at same level as skills/)

## ANTI-PATTERNS (DO NOT)

- **DO NOT change mock data fallback behavior** - Required for offline use
- **DO NOT hardcode paths** - Always use `pathlib.Path`

## UNIQUE STYLES

**Template-First Configuration:**
User profiles and RSS sources are markdown/XML templates written at init time. Edit the generated files, not the code.

**Feedparser RSS Parsing:**
Uses the industry-standard feedparser library for robust RSS/Atom feed parsing. See `rss_harvester.py`.

**Velocity Scoring:**
GitHub repos scored by star count: >10k=High, >1k=Medium, else Low.

**Three-Root Structure:**
Tests and testrun are at the same level as skills, not nested inside:
```
nomo/
├── skills/nomo/   # Skill
├── tests/nomo/    # Tests
└── testrun/nomo/  # Test data
```

## COMMANDS

### Using `uv` (Recommended)

**Setup:**
```bash
cd skills/nomo

# Create virtual environment with uv
uv venv .venv

# Activate (Windows PowerShell)
.venv\Scripts\activate

# Activate (Unix/Mac)
source .venv/bin/activate
```

**Run Scripts:**
```bash
# Using uvx (no venv activation needed)
cd skills/nomo/scripts
uvx python init.py
uvx python -m scripts check "AI Coding"

# Or with activated venv
python init.py
python -m scripts check "RAG"
```

**Run Tests:**
```bash
cd tests/nomo

# Run all tests
uvx python test_runner.py

# Run specific test suites
uvx python test_runner.py init
uvx python test_runner.py core
uvx python test_runner.py harvesters

# Run individual test files
uvx python test_init.py
uvx python test_core.py
uvx python test_harvesters.py
```

### Legacy: Direct Python

```bash
cd skills/nomo/scripts
python init.py
python -m scripts check "AI Coding"
```

## TESTING

The skill includes a comprehensive test suite in `tests/nomo/`.

**Test Structure:**
- `test_init.py` - Initialization tests (6 tests)
- `test_core.py` - Core functionality tests (8 tests)
- `test_harvesters.py` - Harvester tests (8 tests)
- `test_runner.py` - Automated test runner with timestamped folders

**Test Output:**
Each test run creates a timestamped folder in `testrun/nomo/` (e.g., `testrun_20250203_181430/`):
- Isolated workspaces for each test suite
- Prevents test data pollution
- Includes `test_summary.txt` with results

**Run Tests with uv:**
```bash
cd tests/nomo
uvx python test_runner.py
```

## REQUIREMENTS

See `skills/nomo/requirements.txt`:
- Python 3.8+
- Uses best-in-class external libraries
- Compatible with uv/pip workflows

**Key Libraries:**
- `requests` - HTTP requests (replaces urllib)
- `feedparser` - RSS/Atom feed parsing
- `pydantic` - Data validation and settings
- `click` - CLI framework
- `structlog` - Structured logging
- `python-dateutil` - Date/time parsing

**Standard Library:**
- `pathlib` - File operations
- `sys` - CLI arguments
- `shutil` - File operations in tests

## NOTES

- **Modern libraries:** requests, feedparser, pydantic, click, structlog
- **Mock data:** Falls back to synthetic data when APIs fail
- **Profile-driven:** All filtering happens against user_profile.md
- **Output format:** `nomo_results/YYYY-MM-DD-Topic_Summary.md`
- **Test isolation:** Each test run gets its own timestamped folder in `testrun/nomo/`
- **Three-root structure:** skills/, tests/, and testrun/ are all at project root level

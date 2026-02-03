# Project Memory: NoMo

## 1. Vision & Goal
**NoMo** (No More FOMO) is an AI Agent Skill designed to act as a "Sanity Filter" for engineers. In an era of hyper-acceleration, it protects users from information overload by converting global technical noise into a calm, prioritized, and highly personalized learning stream.

* **Core Philosophy:** Subtractive Curation. If NoMo doesn't report it, you don't need to worry about it today.
* **Deployment Model:** A "Skill" or "Tool" installed into a primary AI Agent (e.g., Claude Code, OpenCode).

## 2. The User Journey
1.  **Installation:** User installs the NoMo skill/tool definition into their preferred AI coding agent.
2.  **Initialization:**
    * User opens a project folder (the workspace) and invokes the agent: *"Hey, initialize NoMo here."*
    * NoMo creates a `nomo_config/` directory containing the `user_profile.md` (Memory) and `sources.opml`.
    * User edits the `user_profile.md` to set their Persona, Goals, and "Ignore List."
3.  **The Fetch Loop:**
    * User invokes the skill: *"What's happening in AI Coding?"* or *"Check trends for RAG."*
    * **Agent Action:** The NoMo skill triggers its "Harvester" tools to scan GitHub, RSS, and Social sources.
    * **Synthesis:** The skill filters findings against the `user_profile.md` to remove noise.
4.  **The Output:**
    * NoMo writes a structured markdown file to `nomo_results/YYYY-MM-DD-Topic_Summary.md`.
    * The Agent presents a one-sentence summary and asks if the user wants to read the full file.

## 3. The Memory System (`nomo_config/user_profile.md`)
The "Brain" that governs the filter.
* **Identity:** Role (e.g., Senior Backend), Goal (Employment vs. Hobby), Time Budget (e.g., "15 mins").
* **Knowledge Baseline:** A rated list of skills (Expert, Intermediate, Novice).
* **The "Ignore" List:** Explicit topics to purely discard (e.g., "Crypto," "Frontend," "Kubernetes").
* **Historical Log:** Tracks what reports have already been generated to prevent repetition.

## 4. Technical Architecture (The Skill)

* **Interface:** A set of function definitions (MCP or OpenAI Tools format) exposed to the Host Agent.
* **Tools:**
    * `fetch_github_velocity(keyword)`: Returns star/fork metrics.
    * `fetch_rss_narrative(keyword, source_list)`: Returns blog summaries.
    * `check_memory_relevance(trend, profile)`: Returns a boolean "Keep/Discard" decision.
* **Storage:** Local file system access (Read/Write) within the user's workspace.

## 5. Innovation Sandbox (Uncurated Ideas)
* **The "Auto-Sandbox" Dockerizer:** Instead of just a code snippet, NoMo spins up a temporary Docker container, runs the trend's "Hello World," and captures the success/failure logs to prove it's production-ready before showing it to you.
* **The "VC vs. Dev" Divergence Graph:** A tool that calculates a "Hype Ratio" by contrasting the volume of VC tweets (High Hype) against the number of Senior Engineer commits (Real Work)—warning the user if a tool is "Vaporware."
* **The "Dependency Time-Traveler":** NoMo scans your current project's `package.json`, compares it to the trend, and calculates the exact "Technical Debt Cost" (in hours) of migrating to this new trend, helping you decide if it's worth it.
* **The "Shadow Learner":** An optional background daemon that watches your CLI command failures; if you struggle with `git rebase` three times, NoMo silently generates a "Git Best Practices" report for your next morning read.
* **The "Anti-RAG" Devil's Advocate:** For every trend found, NoMo explicitly searches HackerNews and Reddit for "Why [Trend] sucks" or "Alternatives to [Trend]" to provide a balanced "Risk Assessment" section.

## 6. Implementation Details

### Phase 1: The Skill Core
- [ ] Define the Tool/Function Schemas (JSON/Python).
- [ ] Implement the `init` function to generate the `nomo_config` template.
- [ ] Create the "User Journey" prompt templates for the Host Agent.

### Phase 2: The Harvesters (Tools)
- [ ] **GitHub Tool:** Implement velocity checks (Stars last 7 days).
- [ ] **RSS Tool:** Implement `feedparser` with keyword filtering.
- [ ] **LLM Synthesizer:** Create the prompt chain that takes Raw Data + User Profile and outputs the Markdown Report.

### Phase 3: The Output Engine
- [ ] Implement the file writer for `nomo_results/`.
- [ ] Add "Action Item" generation (e.g., "Run this command to try it").

## 7. Reference Stack
* **Host Environment:** Claude Code / OpenCode / Custom LangChain Agent.
* **Protocol:** Model Context Protocol (MCP) or OpenAI Function Calling.
* **Libraries:** `feedparser`, `PyGithub`, `rich` (for CLI formatting).
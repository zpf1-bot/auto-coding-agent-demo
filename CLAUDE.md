# Long-Running Agent Harness

This is a framework for building AI coding agents that can work across multiple context windows, based on Anthropic's research.

## Project Structure

```
.
├── harness.py           # Main orchestration script
├── prompts/
│   ├── initializer.md   # System prompt for first-time setup
│   └── coding.md       # System prompt for incremental work
├── scripts/
│   └── init.sh         # Development server startup script
├── feature_list.json   # Feature requirements tracking
├── claude-progress.txt # Session progress logging
└── CLAUDE.md          # This file
```

## Key Concepts

### Two-Agent Architecture

1. **Initializer Agent** (Session 1): Sets up the project scaffold
   - Creates detailed feature list (feature_list.json)
   - Writes init.sh for development server
   - Creates claude-progress.txt
   - Makes initial git commit

2. **Coding Agent** (Sessions 2+): Makes incremental progress
   - Works on one feature at a time
   - Tests end-to-end before marking complete
   - Commits changes with descriptive messages
   - Updates progress file

### Feature List (feature_list.json)

JSON file tracking all features with structure:
- `id`: Unique identifier
- `category`: functional|ui|performance|security
- `description`: Clear feature description
- `steps`: Testable verification steps
- `passes`: Boolean - true only after real testing

### Progress Tracking

- `claude-progress.txt`: Human-readable session logs
- Git history: Full change tracking
- Always leave code in clean, mergeable state

## Usage

### Running the Harness

```bash
# Initialize and run (full workflow)
python harness.py "Build a clone of claude.ai"

# Initialize only
python harness.py "Build a web app" --init-only

# Custom project directory
python harness.py "Task description" --project-dir /path/to/project
```

### Manual Agent Workflow

If running agents manually:

1. **First Session**: Use `prompts/initializer.md` as system prompt
2. **Subsequent Sessions**: Use `prompts/coding.md` as system prompt
3. Always start by reading:
   - `claude-progress.txt`
   - `feature_list.json`
   - Git history (`git log --oneline -10`)
4. Before ending: commit changes, update progress

## Development Server

```bash
# Start server
./scripts/init.sh start

# Stop server
./scripts/init.sh stop

# Restart server
./scripts/init.sh restart
```

## Testing

For web applications:
1. Start development server
2. Use Playwright/Puppeteer for browser automation
3. Test as a real user would
4. Verify every feature in feature_list.json

## Best Practices

- Never try to "one-shot" the entire application
- Work on ONE feature at a time
- Always leave code in clean, working state
- Mark features as passing only after REAL testing
- Commit frequently with meaningful messages

## Based On

- Anthropic Engineering: https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
- Claude Agent SDK: https://docs.anthropic.com/en/docs/claude-code/overview

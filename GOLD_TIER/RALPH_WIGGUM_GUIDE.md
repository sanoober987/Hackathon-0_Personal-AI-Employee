# Ralph Wiggum Loop - Autonomous Task Completion

**Purpose:** Enable Qwen Code to work autonomously on multi-step tasks until completion.

---

## What is the Ralph Wiggum Pattern?

The Ralph Wiggum pattern is a **Stop hook** that intercepts Qwen's exit and keeps it working until a task is complete. Instead of Qwen exiting after one response, it loops back and continues working.

---

## How It Works

```
┌─────────────────────────────────────────────────────────────┐
│  1. User starts Ralph Loop with task                       │
│     ↓                                                       │
│  2. Qwen works on task                                      │
│     ↓                                                       │
│  3. Qwen tries to exit (/exit or natural completion)       │
│     ↓                                                       │
│  4. Stop hook checks: Is task complete?                    │
│     ↓ YES ↓                      ↓ NO ↓                     │
│  5a. Allow exit                 5b. Block exit              │
│     Done                        5c. Re-inject prompt        │
│                                 5d. Loop continues          │
└─────────────────────────────────────────────────────────────┘
```

---

## Usage

### Basic Ralph Loop

```bash
# Start a Ralph loop with completion promise
/ralph-loop "Process all files in /Needs_Action, move to /Done when complete" \
  --completion-promise "TASK_COMPLETE" \
  --max-iterations 10
```

### Completion Strategies

#### 1. Promise-Based (Simple)

Qwen outputs a special marker when done:

```
<promise>TASK_COMPLETE</promise>
```

The Stop hook looks for this marker to determine completion.

#### 2. File Movement (Advanced - Gold Tier)

Stop hook detects when task file moves to `/Done`:

```bash
# Orchestrator creates state file
echo "Process EMAIL_123.md" > .qwen/ralph_state.md

# Qwen processes and moves file to /Done

# Stop hook checks: Is file in /Done?
# YES → Complete
# NO → Continue loop
```

---

## Configuration

### Create Ralph Loop Config

Create `.qwen/plugins/ralph-wiggum/config.json`:

```json
{
  "enabled": true,
  "max_iterations": 10,
  "completion_markers": [
    "TASK_COMPLETE",
    "DONE",
    "FINISHED"
  ],
  "check_file_movement": true,
  "done_folder": "AI_Employee_Vault/Done",
  "log_iterations": true
}
```

---

## Example Workflows

### Workflow 1: Email Processing

```bash
# Start Ralph loop for email processing
/ralph-loop "Process all pending emails in Needs_Action folder.
For each email:
1. Read and categorize
2. Draft reply according to Company_Handbook
3. If payment > $500, move to Pending_Approval
4. Otherwise, move to Done
5. Update Dashboard.md

Output TASK_COMPLETE when all emails processed." \
  --completion-promise "TASK_COMPLETE" \
  --max-iterations 15
```

### Workflow 2: Social Media Posting

```bash
# Start Ralph loop for social media
/ralph-loop "Create and post business updates to:
1. LinkedIn - Post about Silver Tier completion
2. Facebook - Share business update
3. Instagram - Post behind-the-scenes

For each platform:
1. Create engaging content
2. Post via MCP server
3. Log in Done folder

Output TASK_COMPLETE when all posts created." \
  --completion-promise "TASK_COMPLETE" \
  --max-iterations 10
```

### Workflow 3: Weekly Audit

```bash
# Start Ralph loop for weekly briefing
/ralph-loop "Generate Weekly CEO Briefing:
1. Analyze revenue from Accounting/
2. Review completed tasks from Done/
3. Identify bottlenecks in Needs_Action/
4. Audit subscriptions
5. Check social media performance
6. Generate briefing in Briefings/

Output TASK_COMPLETE when briefing generated." \
  --completion-promise "TASK_COMPLETE" \
  --max-iterations 5
```

---

## State File Format

For complex workflows, create a state file:

```markdown
---
type: ralph_state
task: Process all pending items
created: 2026-03-11T10:00:00Z
max_iterations: 10
current_iteration: 0
status: in_progress
---

# Task Queue

## Pending
- EMAIL_001.md
- EMAIL_002.md
- LINKEDIN_001.md

## In Progress
- (current item)

## Completed
- FILE_001.md
```

---

## Best Practices

### 1. Set Clear Completion Criteria

```bash
# Good - Clear criteria
"Process all files in Needs_Action and move to Done"

# Bad - Unclear
"Work on some tasks"
```

### 2. Use Appropriate Max Iterations

| Task Complexity | Max Iterations |
|-----------------|----------------|
| Simple (1-2 steps) | 3-5 |
| Medium (3-5 steps) | 5-10 |
| Complex (5+ steps) | 10-20 |

### 3. Log Progress

Add progress updates to state file:

```markdown
## Iteration Log
- Iteration 1: Started processing EMAIL_001.md
- Iteration 2: Drafted reply for EMAIL_001.md
- Iteration 3: Moved EMAIL_001.md to Done
```

### 4. Handle Errors Gracefully

```bash
# In your prompt
"If you encounter an error, log it and continue with next item.
After 3 consecutive errors, output TASK_COMPLETE with error summary."
```

---

## Troubleshooting

### Loop Won't Stop

**Problem:** Qwen keeps looping without completing

**Solution:**
1. Check completion marker is being output
2. Reduce max_iterations
3. Make completion criteria clearer

### Loop Stops Too Early

**Problem:** Qwen exits before task is done

**Solution:**
1. Ensure task requires multiple steps
2. Check Stop hook is configured correctly
3. Verify completion marker isn't triggered prematurely

### Qwen Gets Stuck

**Problem:** Same iteration repeats

**Solution:**
1. Add variety to prompts
2. Include "try different approaches" in instructions
3. Set lower max_iterations and restart with refined prompt

---

## Integration with Gold Tier

The Ralph Wiggum loop is essential for Gold Tier autonomy:

- ✅ Processes multiple emails autonomously
- ✅ Generates weekly briefings end-to-end
- ✅ Handles multi-step social media campaigns
- ✅ Manages Odoo invoice creation workflow

---

## Resources

- [Ralph Wiggum Reference](https://github.com/qwen-code/qwen-code/tree/main/.qwen/plugins/ralph-wiggum)
- [Stop Hook Pattern](https://qwen.com/docs/agents-and-tools/hooks)

---

*Last Updated: 2026-03-11*

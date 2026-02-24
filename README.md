# Personal AI Employee - Bronze Tier

> **Tagline:** Your life and business on autopilot. Local-first, agent-driven, human-in-the-loop.

A **Digital FTE** (Full-Time Equivalent) — an autonomous AI employee that manages personal and business affairs 24/7 using **Claude Code** as the reasoning engine and **Obsidian** as the management dashboard.

---

## 🥉 Bronze Tier Deliverables

This implementation completes the **Bronze Tier** (Foundation) requirements:

- ✅ Obsidian vault with `Dashboard.md` and `Company_Handbook.md`
- ✅ One working Watcher script (File System monitoring)
- ✅ Claude Code ready to read/write to the vault
- ✅ Basic folder structure: `/Inbox`, `/Needs_Action`, `/Done`
- ✅ Orchestrator for dashboard updates and workflow management

---

## 📁 Project Structure

```
personal-Ai-Employee/
├── AI_Employee_Vault/          # Obsidian vault
│   ├── Dashboard.md            # Real-time status dashboard
│   ├── Company_Handbook.md     # Rules of engagement
│   ├── Business_Goals.md       # Q1 2026 objectives
│   ├── Inbox/                  # Raw incoming files
│   ├── Needs_Action/           # Items requiring processing
│   ├── Plans/                  # Multi-step task plans
│   ├── Pending_Approval/       # Awaiting human approval
│   ├── Approved/               # Approved actions ready to execute
│   ├── Rejected/               # Rejected items
│   ├── Done/                   # Completed tasks
│   ├── Logs/                   # System logs
│   ├── Accounting/             # Financial records
│   └── Briefings/              # CEO briefings
├── watchers/
│   ├── base_watcher.py         # Abstract base class for all watchers
│   └── filesystem_watcher.py   # File drop folder monitor
├── orchestrator.py             # Master process
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

---

## 🚀 Quick Start

### Prerequisites

| Component | Version | Purpose |
|-----------|---------|---------|
| [Python](https://python.org) | 3.13+ | Watcher scripts & orchestration |
| [Obsidian](https://obsidian.md) | v1.10.6+ | Knowledge base & dashboard |
| [Claude Code](https://claude.com) | Active subscription | Reasoning engine |

### Installation

1. **Clone or download this repository**

2. **Install Python dependencies** (optional - Bronze tier uses standard library only):
   ```bash
   pip install -r requirements.txt
   ```

3. **Open the vault in Obsidian**:
   - Launch Obsidian
   - Click "Open folder as vault"
   - Select the `AI_Employee_Vault` folder

---

## 📖 Usage

### 1. Start the File System Watcher

The File System Watcher monitors a drop folder for new files. When you drop a file, it:
- Copies it to the vault's `/Inbox`
- Creates an action file in `/Needs_Action`
- Logs the action

```bash
# Start the watcher
python watchers/filesystem_watcher.py --vault ./AI_Employee_Vault --watch ./drop_folder

# Or with custom interval
python watchers/filesystem_watcher.py -v ./AI_Employee_Vault -w ./drop_folder -i 5
```

**Drop files in `./drop_folder`** to create action items automatically!

### 2. Start the Orchestrator

The Orchestrator updates the Dashboard and manages the workflow:

```bash
# Start the orchestrator
python orchestrator.py --vault ./AI_Employee_Vault

# With Claude integration enabled
python orchestrator.py --vault ./AI_Employee_Vault --claude
```

### 3. Process with Claude Code (Optional)

To process pending items with Claude Code:

```bash
# Navigate to vault directory
cd AI_Employee_Vault

# Run Claude Code
claude "Check the Needs_Action folder and process any pending items. Create Plan.md files for multi-step tasks."
```

---

## 🔄 Workflow

### File Drop Workflow

```
1. User drops file in ./drop_folder
        ↓
2. FileSystemWatcher detects new file
        ↓
3. File copied to /Inbox/FILE_<name>
        ↓
4. Action file created in /Needs_Action/
        ↓
5. Orchestrator updates Dashboard.md
        ↓
6. Claude Code processes action file (if enabled)
        ↓
7. Human approves if needed (move to /Approved)
        ↓
8. Action executed, file moved to /Done/
```

### Folder Status Reference

| Folder | Purpose |
|--------|---------|
| `/Inbox` | Raw incoming files (copies) |
| `/Needs_Action` | Items requiring processing |
| `/Plans` | Multi-step task plans with checkboxes |
| `/Pending_Approval` | Actions awaiting human approval |
| `/Approved` | Approved actions ready to execute |
| `/Rejected` | Rejected items |
| `/Done` | Completed tasks |
| `/Logs` | System logs (JSON + text) |

---

## 📊 Dashboard

The `Dashboard.md` provides real-time visibility:

- **Quick Status**: Pending tasks, approvals, completions
- **Needs Action**: List of items requiring attention
- **Pending Approvals**: Items waiting for human review
- **Financial Snapshot**: Revenue/expenses (placeholder)
- **Recent Completed Tasks**: Activity log
- **System Status**: Watcher/orchestrator health

---

## 🔧 Configuration

### FileSystemWatcher Options

| Option | Default | Description |
|--------|---------|-------------|
| `--vault` | (required) | Path to Obsidian vault |
| `--watch` | `./drop_folder` | Folder to monitor |
| `--interval` | `5` | Check interval (seconds) |

### Orchestrator Options

| Option | Default | Description |
|--------|---------|-------------|
| `--vault` | (required) | Path to Obsidian vault |
| `--interval` | `30` | Dashboard update interval (seconds) |
| `--claude` | `false` | Enable Claude Code integration |

---

## 📝 Company Handbook

The `Company_Handbook.md` defines operating principles:

### Key Rules

- **Privacy First**: Never expose sensitive data outside the vault
- **Human-in-the-Loop**: Always require approval for sensitive actions
- **Audit Everything**: Log all actions with timestamps
- **Graceful Degradation**: When in doubt, ask for human input

### Priority Classification

| Priority | Keywords | Response Time |
|----------|----------|---------------|
| 🔴 Critical | emergency, urgent, asap | < 1 hour |
| 🟠 High | invoice, payment, deadline | < 4 hours |
| 🟢 Normal | (default) | < 24 hours |

---

## 🛠️ Development

### Adding a New Watcher

1. Create a new file in `watchers/`
2. Subclass `BaseWatcher`
3. Implement `check_for_updates()` and `create_action_file()`
4. Run with: `python watchers/your_watcher.py --vault ./AI_Employee_Vault`

Example structure:

```python
from base_watcher import BaseWatcher

class MyWatcher(BaseWatcher):
    def check_for_updates(self) -> list:
        # Return list of new items
        pass
    
    def create_action_file(self, item):
        # Create .md file in Needs_Action
        pass
```

---

## 📈 Next Tiers

### Silver Tier (20-30 hours)

- [ ] Gmail Watcher integration
- [ ] WhatsApp Watcher (Playwright-based)
- [ ] MCP server for external actions (email sending)
- [ ] Human-in-the-loop approval workflow
- [ ] Basic scheduling via cron/Task Scheduler

### Gold Tier (40+ hours)

- [ ] Full cross-domain integration
- [ ] Odoo accounting integration
- [ ] Social media posting (Facebook, Instagram, Twitter)
- [ ] Weekly CEO Briefing generation
- [ ] Ralph Wiggum loop for autonomous completion

### Platinum Tier (60+ hours)

- [ ] Cloud deployment (24/7 always-on)
- [ ] Multi-agent delegation
- [ ] Vault sync between Cloud and Local
- [ ] Production-grade error recovery

---

## 🔒 Security Notes

- **Never commit credentials**: Use environment variables
- **Local-first**: All data stays in your vault
- **Audit logging**: All actions logged to `/Logs`
- **Human approval**: Sensitive actions require manual approval

---

## 📚 Resources

- [Hackathon Blueprint](./Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md)
- [Obsidian Download](https://obsidian.md/download)
- [Claude Code Documentation](https://claude.com/product/claude-code)
- [Agent Skills Overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)

---

## 🤝 Contributing

This is a hackathon project. Feel free to:
- Fork and extend for your use case
- Add new watchers
- Improve the orchestrator
- Share your Silver/Gold tier implementations!

---

*Personal AI Employee v0.1 (Bronze Tier) - Built for the Personal AI Employee Hackathon 0*

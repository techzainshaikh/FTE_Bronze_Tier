# 🤖 FTE Bronze Tier - Personal AI Employee

> **Your life and business on autopilot. Local-first, agent-driven, human-in-the-loop.**

A Bronze Tier implementation of a "Digital FTE" (Full-Time Equivalent) - an autonomous AI employee system that proactively manages personal and business affairs 24/7 using **Qwen Code (Brain)** and **Obsidian** as the knowledge dashboard.

![Bronze Tier](https://img.shields.io/badge/Tier-Bronze-green)
![Status](https://img.shields.io/badge/Status-Complete-brightgreen)
![Python](https://img.shields.io/badge/Python-3.13+-blue)
![License](https://img.shields.io/badge/License-MIT-blue)

---

## 🎯 What This Does

```
📥 Drop a file in Inbox
   ↓
🔍 Watcher detects & creates action item
   ↓
🤖 AI processes with Smart Routing
   ↓
✅ Auto-approve (< $500) → Done
⏳ Human review (>= $500) → Pending_Approval
   ↓
📊 Dashboard auto-updated
```

---

## ✨ Key Features

| Feature | Description |
|---------|-------------|
| **📁 File System Watcher** | Monitors Inbox folder, auto-creates action items |
| **🧠 Smart Routing** | Auto-approves routine tasks (< $500), flags large payments for review |
| **📋 Company Handbook** | Rule-based decision making (payments, subscriptions, approvals) |
| **📊 Dashboard** | Real-time status updates in Obsidian |
| **📝 Audit Trail** | Automatic Plans & Logs for every action |
| **👤 Human-in-the-Loop** | Pending approval workflow for sensitive actions |

---

## 🚀 Quick Start

### **Option 1: One-Click Start (Windows)**

```bash
# Double-click or run:
start.bat
```

### **Option 2: Manual Start**

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start the File System Watcher
python filesystem_watcher.py "AI_Employee_Vault" "AI_Employee_Vault\Inbox"

# 3. Drop a file in Inbox folder
echo "Invoice #001 - Amount: $250" > "AI_Employee_Vault\Inbox\test.txt"

# 4. Process the file (in another terminal)
python process_needs_action.py "AI_Employee_Vault"

# 5. Check results
dir AI_Employee_Vault\Done
type AI_Employee_Vault\Dashboard.md
```

---

## 📁 Project Structure

```
FTE_Bronze_Tier/
├── AI_Employee_Vault/          # Obsidian Vault (Knowledge Base)
│   ├── Dashboard.md            # Main status dashboard
│   ├── Company_Handbook.md     # Rules & decision matrix
│   ├── Inbox/                  # Drop files here
│   ├── Needs_Action/           # Action items (auto-created)
│   ├── Pending_Approval/       # Awaiting human review
│   ├── Done/                   # Completed tasks
│   ├── Plans/                  # Processing plans (auto-created)
│   ├── Logs/                   # Activity logs (auto-created)
│   └── Rejected/               # Rejected items
│
├── filesystem_watcher.py       # Monitors Inbox folder
├── process_needs_action.py     # Smart routing processor
├── requirements.txt            # Python dependencies
├── start.bat                   # Quick start script
├── README.md                   # This file
└── QWEN.md                     # AI context file
```

---

## 🔧 Smart Routing Rules

| Condition | Action |
|-----------|--------|
| Amount < $500 | ✅ Auto-approve → Done |
| Amount >= $500 | ⏳ Human review → Pending_Approval |
| Contains "approval required" | ⏳ Human review |
| Contains "needs review" | ⏳ Human review |
| Contains "sensitive" | ⏳ Human review |
| Contains "cancel subscription" | ⏳ Human review |
| Contains "fraud" | ⏳ Human review |

---

## 📖 Usage Examples

### **Example 1: Process Small Invoice (< $500)**

```bash
# Drop invoice
echo "Invoice #101 - Amount: $250 - Client: ABC Corp" > "AI_Employee_Vault\Inbox\invoice.txt"

# Wait 2 seconds (watcher creates action file)
timeout /t 2 /nobreak >nul

# Process (auto-approved to Done)
python process_needs_action.py "AI_Employee_Vault"

# Result: File moved to Done/
```

### **Example 2: Process Large Payment (>= $500)**

```bash
# Drop payment request
echo "Payment Request - Amount: $750 - Vendor: XYZ Ltd" > "AI_Employee_Vault\Inbox\payment.txt"

# Process (goes to Pending_Approval)
python process_needs_action.py "AI_Employee_Vault"

# Review pending
type AI_Employee_Vault\Pending_Approval\APPROVAL_*.md

# Approve manually
move "AI_Employee_Vault\Pending_Approval\APPROVAL_*.md" "AI_Employee_Vault\Done\"
```

### **Example 3: Check Dashboard**

```bash
type AI_Employee_Vault\Dashboard.md
```

---

## 🏗️ Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   File Watcher  │────▶│  Qwen Code       │────▶│   Actions       │
│   (Python)      │     │  (Brain)         │     │   (MCP)         │
│   - Inbox       │     │  - Reads Vault   │     │   - Filesystem  │
│   - Detects     │     │  - Smart Routing │     │   - Dashboard   │
└─────────────────┘     └──────────────────┘     └─────────────────┘
                               │
                               ▼
                        ┌──────────────────┐
                        │  Obsidian Vault  │
                        │  (Memory/GUI)    │
                        │  - Dashboard.md  │
                        │  - Handbook.md   │
                        └──────────────────┘
```

---

## 📋 Bronze Tier Checklist

- [x] Obsidian vault structure
- [x] Dashboard.md with business overview
- [x] Company_Handbook.md with rules
- [x] File System Watcher (working)
- [x] Smart Routing (auto-approve < $500)
- [x] Human-in-the-loop (Pending_Approval)
- [x] Plans & Logs auto-creation
- [x] Dashboard auto-update
- [x] Quick start script (start.bat)

---

## 🔮 Next Steps (Silver Tier)

- [ ] Gmail Watcher integration
- [ ] WhatsApp Watcher integration
- [ ] Email sending MCP server
- [ ] Scheduled tasks (cron/Task Scheduler)
- [ ] Social media posting automation

---

## 🛠️ Development

### **Install Dependencies**

```bash
pip install -r requirements.txt
```

### **Run Tests**

```bash
# Test watcher
echo "Test" > "AI_Employee_Vault\Inbox\test.txt"

# Process
python process_needs_action.py "AI_Employee_Vault"

# Verify
dir AI_Employee_Vault\Done
```

---

## 📄 License

MIT License - Feel free to use and modify.

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

---

## 📞 Support

- **GitHub Issues:** [Report bugs or request features](https://github.com/techzainshaikh/FTE_Bronze_Tier/issues)
- **Documentation:** See `QWEN.md` for AI context and `Company_Handbook.md` for rules

---

## 🎓 Learning Resources

- [Personal AI Employee Hackathon Blueprint](./Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md)
- [Qwen Code Documentation](https://docs.anthropic.com/claude-code)
- [Obsidian Help](https://help.obsidian.md)

---

**Built with ❤️ for the Personal AI Employee Hackathon 2026**

# 🤖 Personal AI Employee (Digital FTE) – Index

## 👤 Owner

**Name:** Zain ul Abideen
**Location:** Karachi, Pakistan
**Hackathon:** Personal AI Employee Hackathon 2026
**Tier:** Bronze (Foundation)

---

## 🧠 System Overview

This is a **Local-First Personal AI Employee (Digital FTE)** built using:

* **Brain:** Qwen Code (Reasoning Engine)
* **Memory & Dashboard:** Obsidian (Markdown Vault)
* **Automation:** Python Watcher Scripts
* **Architecture:** Perception → Reasoning → Action

The system acts as a **proactive assistant** that:

* Monitors incoming tasks
* Processes and plans work
* Tracks progress
* Maintains structured records

---

## 📂 Vault Structure

```
/Inbox               → Raw incoming items
/Needs_Action        → Tasks pending processing
/Plans               → Detailed execution plans
/Pending_Approval    → Sensitive actions requiring approval
/Done                → Completed tasks (never deleted)
/Logs                → Action logs and history

Dashboard.md         → System summary & live status
Company_Handbook.md  → Rules and behavior guidelines
index.md             → System overview (this file)
```

---

## ⚙️ Workflow

```
Inbox → Needs_Action → Plans → Done
                  ↘ Pending_Approval (if required)
```

### 🔄 Execution Steps

1. Detect new input (Watcher)
2. Move to `/Needs_Action`
3. Analyze task (Qwen)
4. Create plan in `/Plans`
5. Execute task
6. Update `Dashboard.md`
7. Move to `/Done`
8. Log activity in `/Logs`

---

## 📌 Core Rules

* Always follow **Company_Handbook.md**
* Never delete files — only move to `/Done`
* Prioritize:

  * urgent
  * asap
  * invoice
  * payment
  * help
* Sensitive actions must go to `/Pending_Approval`
* Keep everything **local-first**

---

## 📊 Current Capabilities (Bronze Tier)

* ✅ File-based task intake system
* ✅ Automated task movement (Watcher)
* ✅ AI-based task understanding
* ✅ Plan generation (Markdown)
* ✅ Dashboard updates
* ✅ Task lifecycle tracking

---

## 🚀 Future Enhancements (Next Steps)

* Add Gmail / WhatsApp Watchers
* Implement Approval Automation System
* Add MCP integrations (email, browser)
* Introduce scheduling (cron / task scheduler)
* Build Weekly CEO Briefing system

---

## 📝 Notes

This system is designed as a **Digital Full-Time Employee (FTE)**
capable of handling personal and business workflows autonomously.

---

## 📍 Status

🟢 System Initialized
🟢 Ready for Task Processing

---

**AI Employee Version:** v0.1 (Bronze Tier)
**Last Updated:** 2026-03-30

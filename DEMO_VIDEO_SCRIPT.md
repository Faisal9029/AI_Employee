# 🎬 AI Employee - Demo Video Script

**Hackathon Submission Demo**  
**Duration:** 4-5 minutes  
**Recording Tool:** OBS Studio / Loom / ScreenPal

---

## 📋 Pre-Recording Checklist

- [ ] Odoo running on localhost:8069
- [ ] Watchers started (`./start_watchers.sh`)
- [ ] Obsidian vault open
- [ ] Browser ready for social media demos
- [ ] Microphone working
- [ ] Screen recording software ready

---

## 🎥 SCENE 1: Introduction (30 seconds)

**Visual:** Dashboard.md in Obsidian

**Narration:**
> "Assalam-o-Alaikum! I'm presenting my AI Employee project for the AI/Spec-Driven Hackathon.
> 
> This is a local-first, privacy-focused AI agent that works as your 24/7 digital employee.
> 
> Let me show you what it can do."

**Actions:**
- Show Dashboard.md with status table
- Highlight: "75% Complete - Gold Tier in Progress"

---

## 🎥 SCENE 2: Project Structure (30 seconds)

**Visual:** File explorer showing folder structure

**Narration:**
> "The project is built in Obsidian with a structured vault system.
> 
> We have folders for Needs_Action, Plans, Done, Pending_Approval, Approved, Rejected, and Briefings.
> 
> All automation scripts live in the scripts folder."

**Actions:**
- Show folder structure
- Highlight scripts folder
- Show logs folder

---

## 🎥 SCENE 3: Gmail Watcher Demo (45 seconds)

**Visual:** Terminal + Obsidian Needs_Action folder

**Narration:**
> "Let me demonstrate the Gmail integration.
> 
> The watcher monitors my Gmail for unread important emails.
> 
> When a new email arrives, it automatically creates an action file in Needs_Action folder."

**Actions:**
1. Show terminal with `tail -f logs/gmail_log.txt`
2. Send test email to faisalsharif0344@gmail.com
3. Show new EMAIL_*.md file appearing in Needs_Action
4. Show the extracted content

**On-screen text:**
```
✅ Gmail Watcher: ACTIVE
📧 Processing: Unread + Important emails
📁 Output: Needs_Action/EMAIL_*.md
```

---

## 🎥 SCENE 4: WhatsApp Watcher Demo (45 seconds)

**Visual:** WhatsApp Web + Terminal

**Narration:**
> "Next is WhatsApp integration.
> 
> The watcher monitors WhatsApp Web for urgent keywords like 'urgent', 'invoice', 'payment'.
> 
> When detected, it creates an action file instantly."

**Actions:**
1. Show WhatsApp Web open
2. Show terminal with whatsapp_watcher running
3. Send test message with keyword "urgent"
4. Show WHATSAPP_*.md file created

**On-screen text:**
```
✅ WhatsApp Watcher: ACTIVE
💬 Keywords: urgent, invoice, payment, asap
📁 Output: Needs_Action/WHATSAPP_*.md
```

---

## 🎥 SCENE 5: Auto-Planning System (30 seconds)

**Visual:** Plans folder

**Narration:**
> "Once files are in Needs_Action, the AI analyzes them and creates action plans.
> 
> Each plan includes specific action items with checkboxes.
> 
> After processing, files move to the Done folder."

**Actions:**
- Show Plans folder with 114+ plan files
- Open one plan file to show structure
- Show Done folder with processed files

**On-screen text:**
```
📋 Plans Generated: 114+
✅ Files Processed: 114+
📁 Archive: Done folder
```

---

## 🎥 SCENE 6: Odoo Invoice Demo (45 seconds)

**Visual:** Odoo Dashboard + Invoice creation

**Narration:**
> "For business operations, I've integrated Odoo ERP.
> 
> The system can create invoices, manage customers, and track payments.
> 
> Let me create a test invoice."

**Actions:**
1. Open Odoo at localhost:8069
2. Run: `python3 create_odoo_invoice.py`
3. Show invoice being created
4. Show invoice in Odoo interface

**On-screen text:**
```
📊 Odoo ERP: CONNECTED
📄 Invoice Created: INV/2026/00001
💰 Amount: $200.00
✅ Status: POSTED
```

---

## 🎥 SCENE 7: Social Media Integration (30 seconds)

**Visual:** LinkedIn/Facebook/X scripts

**Narration:**
> "For marketing automation, I've built integrations for:
> 
> LinkedIn, Facebook, Instagram, and X (Twitter).
> 
> Each script can auto-draft or auto-post updates."

**Actions:**
- Show linkedin_poster.py
- Show facebook_poster.py
- Show x_poster.py
- Brief demo of one poster

**On-screen text:**
```
📱 LinkedIn: ✅
📘 Facebook: ✅
📸 Instagram: ✅
🐦 X (Twitter): ✅
```

---

## 🎥 SCENE 8: CEO Briefings (30 seconds)

**Visual:** Briefings/2026-W09_CEO_Briefing.md

**Narration:**
> "Every Monday, the system generates a CEO Briefing.
> 
> It includes revenue summary, completed tasks, bottlenecks, and priority actions.
> 
> All automated from the week's data."

**Actions:**
- Open CEO Briefing file
- Show revenue table
- Show completed tasks section
- Show priority actions

**On-screen text:**
```
📊 Weekly CEO Briefings
📈 Revenue Tracking
✅ Task Summary
⚠️ Bottleneck Detection
```

---

## 🎥 SCENE 9: Ralph Wiggum Loop (30 seconds)

**Visual:** ralph_loop.py code

**Narration:**
> "The system runs on a Ralph Wiggum loop - continuous autonomous operation.
> 
> It keeps processing until all tasks are complete.
> 
> No human intervention needed for routine tasks."

**Actions:**
- Show ralph_loop.py code
- Explain the loop mechanism
- Show terminal output

**On-screen text:**
```
🔄 Ralph Wiggum Loop
⚙️ Autonomous Operation
✅ Task Completion Detection
```

---

## 🎥 SCENE 10: Privacy & Local-First (20 seconds)

**Visual:** Architecture diagram or folder structure

**Narration:**
> "The key differentiator is privacy.
> 
> Everything runs locally. No cloud dependencies for core features.
> 
> Your data stays on your machine."

**Actions:**
- Show local database (PostgreSQL)
- Show local file storage
- Highlight no external API calls

**On-screen text:**
```
🔒 Privacy-First
💻 Local Execution
🚫 No Cloud Dependencies
```

---

## 🎥 SCENE 11: Tier Progress Summary (20 seconds)

**Visual:** Silver_Complete.md + Gold Tier checklist

**Narration:**
> "Currently, Bronze and Silver tiers are complete.
> 
> Gold tier is 75% done - all scripts are ready, just need final testing.
> 
> The foundation is solid for production deployment."

**Actions:**
- Show Silver_Complete.md
- Show Gold Tier checklist
- Highlight completed items

**On-screen text:**
```
🥉 Bronze: 100% ✅
🥈 Silver: 100% ✅
🥇 Gold: 75% ⏳
```

---

## 🎥 SCENE 12: Closing & Call to Action (30 seconds)

**Visual:** Dashboard.md + GitHub repo (if available)

**Narration:**
> "This AI Employee project demonstrates practical business automation.
> 
> It's built with privacy, modularity, and extensibility in mind.
> 
> Thank you for watching! Check out the GitHub repo for source code.
> 
> Questions? Reach out at faisalsharif0344@gmail.com"

**Actions:**
- Show final dashboard
- Show GitHub repo link (if available)
- Show contact information

**On-screen text:**
```
🤖 AI Employee
📧 faisalsharif0344@gmail.com
🔗 GitHub: [Your Repo Link]
#AI #Automation #Hackathon
```

---

## 📹 Recording Tips

### Audio
- Use a quiet room
- Test microphone levels
- Speak clearly and slowly
- Pause between sections

### Visual
- 1920x1080 resolution
- High contrast theme for code
- Zoom in on important elements
- Clean desktop (hide personal files)

### Editing
- Add transitions between scenes
- Include on-screen text for key points
- Add background music (optional, low volume)
- Keep total duration under 5 minutes

---

## 🚀 Post-Recording Actions

1. **Upload to YouTube/Vimeo**
   - Title: "AI Employee - AI/Spec-Driven Hackathon Entry"
   - Description: Include GitHub link and features list
   - Tags: #AI #Automation #Hackathon

2. **Update README.md**
   - Add video embed
   - Update features list
   - Add installation instructions

3. **Submit to Hackathon**
   - Video link
   - GitHub repository
   - Demo credentials (if needed)

---

## 📝 Script Notes

- Practice narration 2-3 times before recording
- Keep water nearby
- Take breaks between scenes
- Have someone review before final submission

---

*Generated by AI Employee - Hackathon 2026*

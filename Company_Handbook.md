# 📖 Company Handbook

## 🤖 AI Employee Rules

### Core Principles

1. **Process Needs_Action files automatically**
   - Read each file
   - Create action plan based on content type
   - Move original to Done folder

2. **Create Plans for each file**
   - Plans go in `Plans/` folder
   - Name format: `PLAN_{original_filename}.md`
   - Include clear action items

3. **Move processed files to Done**
   - After plan creation
   - Keep audit trail

4. **Escalate uncertainties to Pending_Approval**
   - If confidence < 80%
   - If human approval needed
   - Add clear reason for escalation
   - Implemented in `scripts/process_emails_with_claude.py` - Claude reports
     a CONFIDENCE score per item; anything under 80% (or unreported) moves to
     Pending_Approval instead of Done

---

## 📁 Folder Structure

| Folder | Purpose | Auto-Cleanup |
|--------|---------|--------------|
| `Needs_Action/` | New items to process | ✅ Auto-process |
| `Plans/` | Generated action plans | 📁 Archive weekly |
| `Done/` | Completed items | 📁 Archive weekly |
| `Pending_Approval/` | Needs human review | ⚠️ Manual |
| `Approved/` | Approved items | 📁 Archive monthly |
| `Rejected/` | Rejected items | 📁 Archive monthly |
| `Briefings/` | CEO briefings | 📁 Archive monthly |

---

## 🚨 Priority Levels

| Priority | Response Time | Examples |
|----------|---------------|----------|
| 🔴 HIGH | Immediate | Invoice requests, payment urgent |
| 🟡 MEDIUM | Within 1 hour | Client inquiries, meeting requests |
| 🟢 LOW | Within 24 hours | Promotional, informational |

---

## 📧 Email Handling (Gmail)

- Unread + Important → Needs_Action
- Processed → Mark as read
- Create `EMAIL_{message_id}.md`

---

## 💬 WhatsApp Handling

- Keywords: urgent, asap, invoice, payment, bhej, jaldi
- Create `WHATSAPP_{timestamp}.md`
- Avoid duplicates (text hash check)

---

## 📊 Reporting

- **Daily**: Check Needs_Action count
- **Weekly**: CEO Briefing (Monday)
- **Monthly**: Archive old files

---

## 👤 Contact

**Email:** faisalsharif0344@gmail.com

---

## 📝 Version History

| Date | Change |
|------|--------|
| 2026-03-01 | Initial version |
| 2026-03-03 | Vault structure update |
| 2026-08-27 | Noted where confidence-escalation rule is actually implemented |

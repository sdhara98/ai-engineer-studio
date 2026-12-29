# AI Engineer Roadmap & Instagram Reel Studio

Your self-paced, zero-guilt workspace for transitioning from **Working SDE -> Production AI Engineer** while documenting the journey on Instagram.

## Structure
- [`roadmap/00-VALIDATION-AND-STRATEGY.md`](roadmap/00-VALIDATION-AND-STRATEGY.md) — 2026 validation of the uploaded reel, 4 SDE-specific adjustments, and Zero-Guilt Queue rules.
- [`roadmap/01-FULL-160-CONCEPTS-SYLLABUS.md`](roadmap/01-FULL-160-CONCEPTS-SYLLABUS.md) — All 160 concepts + 8 builds organized into 48 bite-sized sessions with official learning links.
- [`progress/tracker.json`](progress/tracker.json) — Persistent progress state read/updated by your daily check-in reminder.
- [`docs/S01-backend-audit-checklist.md`](docs/S01-backend-audit-checklist.md) — Ready-to-run Day 1 documentation.
- [`instagram-agent-team/ARCHITECTURE.md`](instagram-agent-team/ARCHITECTURE.md) — Showrunner + 7 specialized sub-agents for planning high-retention reels.
- [`instagram-agent-team/templates/reel-blueprint-template.md`](instagram-agent-team/templates/reel-blueprint-template.md) — Standard shoot-ready blueprint template.
- [`instagram-agent-team/sample-ep01-wrong-order.md`](instagram-agent-team/sample-ep01-wrong-order.md) — Complete approved Episode 01 sample blueprint.

## Daily Workflow
1. Daily reminder triggers and reads `progress/tracker.json`.
2. It asks: **"Did you complete `SXX`?"**
   - Reply **`done`** -> logs completion, advances to the next session, generates/serves the next concise doc, and queues an Instagram reel concept.
   - Reply **`continue`** (or ignore it) -> keeps you on the exact same session tomorrow with zero guilt.
3. Anytime you want to make a reel from what you learned, ask: **"Run the Reel Studio team on `SXX`."**

> Recommended: Open `/Users/shashidhara/.gemini/antigravity/scratch/ai-engineer-studio` as your active workspace in Antigravity!

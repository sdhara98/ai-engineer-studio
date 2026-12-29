# Instagram Reel Studio — Multi-Agent Cinema Production System

An orchestrator agent (**`reel-showrunner`**) managing **4 specialized subagents** of its own, engineered to eliminate generic "AI-generated rounded card" templates and produce **cinema-grade, scroll-stopping 9:16 vertical tech reels**.

---

## Org Chart & Quality Gate (`>= 88 / 100`)

```mermaid
flowchart TD
    Brief["Completed Session + Takeaway"] --> Showrunner["reel-showrunner (Orchestrator)"]

    Showrunner --> Hook["1. reel-hook-retention-architect"]
    Showrunner --> Cine["2. reel-cinematographer"]

    Hook --> Sync["Showrunner Spec Lock"]
    Cine --> Sync

    Sync --> Script["3. reel-script-caption-agent"]
    Script --> Draft["Unified Blueprint Draft"]
    Cine --> Draft

    Draft --> Critic["4. reel-qa-critic (Min Score: 88/100)"]
    Critic -->|"Score < 88 (Line-by-Line Defects)"| Showrunner
    Critic -->|"Score >= 88 (Approved)"| Output["Final Cinema Blueprint (.md)"]
```

---

## Team Roster & Active Antigravity Subagents

| Subagent Name | Role | Core Mandate | Spec File |
|---|---|---|---|
| `reel-showrunner` | Executive Producer / Orchestrator | Owns brand voice, invokes & coordinates all 4 subagents, resolves timing/safe-zone conflicts, enforces `>= 88/100` QA gate | [`agents/00-showrunner.md`](agents/00-showrunner.md) |
| `reel-hook-retention-architect` | Retention & Speed-Ramp Strategist | Engineers `0–2.5s` scroll arrest, open loops, fast-smooth-fast tempo contrast, pause-bait concept cascades, and causal replay loops | [`agents/01-hook-retention-architect.md`](agents/01-hook-retention-architect.md) |
| `reel-cinematographer` | 3D Motion & Sound Director | Designs true 3D perspective camera keyframes, speed-ramps, volumetric tungsten/slate lighting, particle morph mechanisms, editorial typography, and `116 BPM` audio cue sheets | [`agents/02-cinematographer.md`](agents/02-cinematographer.md) |
| `reel-script-caption-agent` | Voiceover & Packaging Lead | Locks WPM/syllable timing with zero whip-cut collisions, kinetic subtitle chunks, `3:4` center-safe covers, save-worthy captions, and debate-trigger pinned comments | [`agents/03-script-caption-agent.md`](agents/03-script-caption-agent.md) |
| `reel-qa-critic` | Brutal Retention & Visual Gatekeeper | Rejects any "AI-slop" flat layouts, timeline overlaps, VO cut bleeds, or safe-zone collisions (`>= 88/100` required) | [`agents/04-qa-critic.md`](agents/04-qa-critic.md) |

---

## Core Cinema Principles Enforced by This Team

1. **Zero AI-Template Slop:** Flat centered rounded-rectangle cards and linear fade-ins are banned. Every episode uses true 3D depth, directional studio rim lighting, additive particle swarms, and editorial serif + condensed sans + monospace typography contrast.
2. **Speed-Ramp Rhythm Contrast:** Every reel alternates **fast `150–220ms` whip-cuts / Z-dolly bursts** against **silky `0.4x` orbital drifts** and at least one **hard `0.0x` freeze + `-inf dBFS` silence drop** before the core twist.
3. **Overlap-Free Audio/Visual Lock:** Every spoken clause includes `90–170ms` breathing room before a whip-cut so narration never collides with transitions.
4. **Conflict-Free 6-Zone 9:16 Safe Envelope:** Text stays strictly inside `x: 6%–84%`, `y: 14%–73%` with separate vertical corridors for HUD, Display Headline, 3D Stage, Concept Cascade Rail, and Kinetic Subtitles.
5. **Deterministic Replay Loop:** The final `0.5s` reverses camera pose, particles, and grammar cleanly into `Frame 0` (`Frame N === Frame 0`).

---

## Episodes

- **[EP01-cinema-blueprint.md](episodes/EP01-cinema-blueprint.md)** — *"Agents Are Layer 05, Not Layer 01"* (`35.00s`, `95/100` approved after Round 1 QA rejection at `79/100`).

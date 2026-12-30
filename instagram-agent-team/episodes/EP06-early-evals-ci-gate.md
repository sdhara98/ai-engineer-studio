# EP06 — Changed 1 Prompt Line — Broke 10 Prod Queries

- **Scheduled For:** `2026-01-03` (Day 6 (2026-01-03) — KEYSTONE LAYER 04 @ `7:30 PM IST`)
- **Source Sessions:** `S23 + S25`
- **Format:** `V3` Multi-Scene Motion Retention Architecture (`23.5s`, `1080×1920`, `30fps`, `3:4` center-safe top `@ y>=248px`)
- **Voice & Mix:** Gemini TTS (`alnilam`) + tactile SFX + sidechained 48kHz stereo bed

## Spoken Script
| Beat | Visual Window | Line |
|---|---|---|
| `ep06_01` | `0.00–2.45s` | *"One prompt edit silently broke ten prod queries."* |
| `ep06_02` | `2.45–5.95s` | *"Passing three local demos hides regressions across real edge cases."* |
| `ep06_03` | `5.95–10.60s` | *"Lock twenty real failure cases into your golden eval dataset."* |
| `ep06_04` | `10.60–15.55s` | *"Run faithfulness and recall assertions automatically on every pull request."* |
| `ep06_05` | `15.55–19.95s` | *"Watch out though: LLM judges drift too — calibrate weekly."* |
| `ep06_06` | `19.95–23.50s` | *"Send this to whoever ships prompt tweaks on vibes."* |

## Instagram Caption (In-App Self-Contained)
```text
Every AI team learns this the hard way: editing one "harmless" line in a system prompt silently breaks 10 older use cases.

❌ Bug: "Looks good to me" prompt testing
Testing 3 happy-path prompts in chat tells you nothing about regressions on noisy real queries.

✅ Fix 1: Build a 20-Question Golden Set
Collect 20 real production/bug cases right after RAG (before building complex agents).

✅ Fix 2: Deterministic + Faithfulness CI Gate
Assert schema validity, retrieval recall, and groundedness scores on every PR.

✅ Fix 3: Trace Every Run
Log prompt version + retrieved docs + final score so debugging takes minutes.

⚠️ The Catch:
LLM-as-a-judge prompts can drift across model updates and favor verbose replies — audit 20 scores against your own labels each week.

Send this to a teammate still testing prompts by hand — and save before touching your system prompt.

How big is your golden eval suite right now?

#AIEngineering #LLMOps #Evals #SoftwareEngineering #RAG #CI #ProductionAI
```

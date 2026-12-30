# EP07 — Why AI Agents Double-Book & Burn $4 Loops

- **Scheduled For:** `2026-01-04` (Day 7 (2026-01-04) @ `7:30 PM IST`)
- **Source Sessions:** `S17 + S18`
- **Format:** `V3` Multi-Scene Motion Retention Architecture (`23.5s`, `1080×1920`, `30fps`, `3:4` center-safe top `@ y>=248px`)
- **Voice & Mix:** Gemini TTS (`sadachbia`) + tactile SFX + sidechained 48kHz stereo bed

## Spoken Script
| Beat | Visual Window | Line |
|---|---|---|
| `ep07_01` | `0.00–2.45s` | *"This agent loop just booked one meeting thrice."* |
| `ep07_02` | `2.45–5.95s` | *"Retrying unbounded loops without side-effect guards burns wallets fast."* |
| `ep07_03` | `5.95–10.60s` | *"Enforce a strict step budget and validate typed M-C-P contracts."* |
| `ep07_04` | `10.60–15.55s` | *"Pass an idempotency key and require human approval before mutations."* |
| `ep07_05` | `15.55–19.95s` | *"Watch out though: pausing for approval slows autonomous flows — batch."* |
| `ep07_06` | `19.95–23.50s` | *"Send this to whoever gave agents raw write access."* |

## Instagram Caption (In-App Self-Contained)
```text
Never wire a `while True` agent straight into production write APIs. One slow timeout can trigger triple bookings or triple refunds.

❌ Bug: Unbounded tool loops
If a write tool succeeds server-side before timing out, the LLM sees an error and happily calls it 3 more times.

✅ Fix 1: Hard `max_steps=6` & Token Budget
Give every loop an explicit turn cap and clean fallback reply when exhausted.

✅ Fix 2: Typed MCP Contracts + Idempotency Key
Pass a stable `idempotency_key` on writes so duplicate tool retries become harmless no-ops.

✅ Fix 3: Human-in-the-Loop Gate on Mutations
Let read/search tools run autonomously, and pause right before send/charge/delete actions.

⚠️ The Catch:
Asking approval on 10 tiny actions creates popup fatigue — batch all proposed writes into one clean preview diff first.

Send this to a teammate building autonomous agents — and save for your MCP build.

Should agents ask confirmation once per plan or per write tool?

#AIEngineering #AIAgents #MCP #SystemDesign #SoftwareEngineering #LLM #ProductionAI
```

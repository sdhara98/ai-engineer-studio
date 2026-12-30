# EP02 — Why Your AI `/chat` Endpoint Fails at 50 Users (`504 Timeout`)

- **Scheduled For:** Today (`2026-12-30`, Day 2)
- **Source Sessions:** `S02` + `S03` (`Timeouts`, `Retries & backoff`, `Rate limiting`, `Idempotency`, `SSE Streaming`)
- **Format:** Upgraded Format B × Kinetic System-Design Fusion (`24.0s`, `1080×1920`, `30fps`)
- **Voice:** Gemini TTS (`sadachbia`, crisp high-retention tech creator) + sidechain-ducked 48kHz stereo groove bed

## 1. Curriculum Distiller Brief
- **Single Prod Bug → Fix:** Blocking `await llm.chat()` holds HTTP workers `20–30s`, causing `504 Gateway Timeout` cascades at `~50` concurrent users → fix with **SSE streaming (`TTFT ~180ms`)**, **Token-Bucket rate limits (`Redis`)**, and **Idempotency keys**.
- **Animated Data-Flow Mechanism:** Blue request packets flood an `8/8` blocked worker pool and crash RED (`504`); switched architecture streams green token packets continuously while shedding floods via token bucket.
- **Senior Engineering Trade-Off:** Long-lived SSE connections occupy server file descriptors longer — requires async ASGI/workers, heartbeats, and hard max-duration timeouts.
- **DM-Share Trigger (`Sends Per Reach`):** Every backend dev deploying their first LLM wrapper hits synchronous timeouts (`"Send this to your backend lead"`).

## 2. Beat Map & Spoken Script (`24.0s`)
| Beat | Time | Visual Action | Spoken Line |
|---|---|---|---|
| **01 Hook** | `0.0–2.4s` | Cracked dark `POST /api/chat` card + neon-red `504 TIMEOUT` stamp + `50 users` focus handles | *"Your AI endpoint fails at fifty users."* |
| **02 Bottleneck** | `2.4–5.6s` | Live packet animation jamming `8/8` blocking workers (`30s wait -> RED stack`) | *"Wait thirty seconds on blocking calls, and every worker freezes."* |
| **03 Fix 01: SSE** | `5.6–10.0s` | Line spotlight `+ StreamingResponse(sse_events())` + green token dots streaming (`180ms` TTFT) | *"Fix one: stream Server-Sent Events so tokens start in milliseconds."* |
| **04 Fix 02–03** | `10.0–15.0s` | `10.0s`: Token bucket dropping spikes `429` · `12.5s`: `idempotency_key` blocking duplicate retry charge | *"Fix two: cap bursts with Redis rate limits. Fix three: add idempotency keys."* |
| **05 Trade-Off** | `15.0–19.2s` | `THE CATCH` amber alert + open stream gauge -> `async workers + timeouts` | *"The catch: open streams hold connections longer — use async workers."* |
| **06 Loop CTA** | `19.2–24.0s` | Clean closer bridging back to `POST /api/chat` `504` shock | *"Send this to your backend lead before traffic hits prod."* |

## 3. Instagram Caption (Ready to Post — In-App Only)
```text
Your AI /chat route works for 2 test users — then 50 users trigger 504 timeouts. Here is why and how to fix it:

❌ Bug: Blocking HTTP call
One LLM reply takes 10–30s. Every request pins a backend worker until the whole pool freezes and returns 504.

✅ Fix 1: Stream with SSE (Server-Sent Events)
Send the first token in ~180ms instead of waiting for completion. Keep timeouts per token chunk, not 30s total.

✅ Fix 2: Token-Bucket Rate Limits (Redis)
Protect downstream LLM quotas & memory per user before bursts knock over everyone else.

✅ Fix 3: Idempotency Keys on Writes/Billing
When flaky mobile clients auto-retry a timeout, `idempotency_key` stops duplicate charges or double agent actions.

⚠️ The Catch:
SSE keeps HTTP connections open longer — run async workers (FastAPI/Node/Go) and enforce clean disconnect cleanup.

Send this to a teammate still blocking on `/chat` — and save for your next backend build.

Quick question: SSE or WebSockets for your AI replies?

#AIEngineering #BackendDevelopment #SystemDesign #SoftwareEngineering #FastAPI #LLM #ProductionAI
```

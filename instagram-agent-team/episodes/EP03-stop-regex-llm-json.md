# EP03 — Stop Parsing LLM JSON With Regex (`Strict Schemas`)

- **Scheduled For:** Tomorrow (`2026-12-31`, Day 3)
- **Source Sessions:** `S06` + `S07` (`Structured outputs`, `Function calling`, `KV / Prompt caching`)
- **Format:** `V3` Multi-Scene Motion Retention Architecture (`23.5s`, `1080×1920`, `30fps`, `3:4` center-safe top `@ y>=248px`)
- **Voice & Mix:** Gemini TTS (`alnilam`, conversational senior engineer — zero `"Fix 1/2/3"` cadence) + tactile SFX (crash sub-thud, filtered scene whooshes, line-pop clicks, `200ms` pre-twist silence dip, cache shimmer) + sidechained 48kHz stereo groove bed

## 1. Curriculum Distiller Brief
- **Single Prod Bug → Fix:** Asking an LLM *"return ONLY valid JSON"* fails in prod when it outputs `"Sure! Here is your JSON: ```json..."` and crashes `json.loads()` → solve cleanly with **Strict `response_format` JSON Schema**, **Strict Tool Schemas (`strict=True`)**, and **Frozen Prefix Caching (`-90%` cached input)**.
- **Multi-Scene Progression (Max 2 Focal Zones/Beat, `>= 28px` Mobile Type):**
  - `0.00–2.45s`: Full-Stage `JSONDecodeError` Traceback Crash + spring `CRASHED` stamp (`3:4` center-safe!)
  - `2.45–5.95s`: Zoomed `re.sub` Regex Reality Split (malformed markdown/comma/truncation leaks escaping parser)
  - `5.95–10.60s`: Large `>= 28px` Token Mask Pipeline (`LLM Logits -> JSON Mask` deflecting prose) + progressive `+ client.parse(OrderSchema)` diff
  - `10.60–15.55s`: Dual Progressive Optimization (`strict=True` Tool Gate + live animated `$1.00 -> $0.10 (-90%)` KV Cache Meter)
  - `15.55–19.95s`: `200ms` silence dip (`15.40–15.62s`) -> `THE CATCH` visual geometry collapse (`6-Level Nested Tree` shrinking into `2-Level Flat DTO`) + animated TTFT latency bar (`1450ms -> 210ms`)
  - `19.95–23.50s`: Tight relatable closer looping seamlessly back to the crashing parser
- **DM-Share Trigger (`Sends Per Reach`):** Every team has regex cleanup code around `json.loads()` (`"Send this to whoever still cleans JSON with regex"`).

## 2. Beat Map & Conversational Spoken Script (`23.5s`)
| Beat | Time | Visual Layout Shift & SFX | Spoken Line (Conversational) |
|---|---|---|---|
| **01 Crash Hook** | `0.00–2.45s` | Full-stage `llm_parser.py` trace (`'Sure! \`\`\`json {"id": 904}'` -> `JSONDecodeError`) + `CRASHED` stamp (`sub crash thud @ 0.08s`, `3:4` cover-safe `y>=248px`) | *"Stop parsing JSON from raw AI text."* |
| **02 Regex Trap** | `2.45–5.95s` | Zoomed `re.sub` terminal diff (`180ms` whoosh `@2.40s`) + leaked bad tokens popping sequentially (`click @ 3.65s`) | *"Even polite prompts leak backticks and crash production."* |
| **03 Schema Lock** | `5.95–10.60s` | Big 2-node Token Mask blocking prose bullets + progressive `client.parse(OrderSchema)` glow (`click @ 7.35s, 9.00s`) | *"Pass a strict schema in response format so bad tokens can't compile."* |
| **04 Tools + Cache** | `10.60–15.55s` | `10.6s`: `strict=True` Tool Gate (`click @ 11.65s`) · `12.4s`: KV Prefix Cache countdown `$1.00 -> $0.10` (`shimmer @ 13.70s`) | *"Validate tool arguments first, then freeze static prefixes to cut cached token cost ninety percent."* |
| **05 The Catch** | `15.55–19.95s` | `200ms` silence dip (`15.40–15.62s`) -> Amber sub slam (`15.65s`) + 6-level tree collapsing into 2-level flat DTO (`1450ms -> 210ms`) | *"Watch out though: giant nested schemas spike latency — keep objects flat."* |
| **06 Loop CTA** | `19.95–23.50s` | Clean architectural summary snap-back leading directly to `0.00s` crash replay (`whoosh @ 19.90s`) | *"Send this to whoever still cleans JSON with regex."* |

## 3. Instagram Caption (Ready to Post — In-App Only)
```text
Begging an LLM "return ONLY JSON" works in demos — and crashes in production. Here is the clean fix:

❌ Bug: Regex + prompt-only JSON
Models still wrap JSON in "Sure! Here is your output: ```json ...```" or miss trailing commas -> `JSONDecodeError`.

✅ Fix 1: Strict Structured Outputs (`response_format`)
Constrained decoding restricts next-token sampling directly against your JSON Schema so malformed output can't be emitted.

✅ Fix 2: Strict Tool / Function Schemas
Validate argument types (`enum`, `required`, `additionalProperties: false`) before touching your database.

✅ Fix 3: Freeze System Prompt + Schema First
Keep static instructions & schemas identical at the front of every request to hit KV prefix caching (cheaper & faster reads).

⚠️ The Catch:
Deeply nested objects and huge regex/enum fields slow first-token latency — keep schemas flat and typed.

Send this to someone on your team still stripping markdown backticks before `json.loads()` — and save for your next LLM app.

Do you prefer Pydantic schemas or strict tool calling for structured output?

#AIEngineering #LLM #PromptEngineering #Python #SoftwareEngineering #SystemDesign #GenerativeAI
```

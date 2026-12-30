# EP05 — Why RAG Hallucinates Answers It Never Read

- **Scheduled For:** `2026-01-02` (Day 5 (2026-01-02) @ `7:30 PM IST`)
- **Source Sessions:** `S13 + S14`
- **Format:** `V3` Multi-Scene Motion Retention Architecture (`24.1s`, `1080×1920`, `30fps`, `3:4` center-safe top `@ y>=248px`)
- **Voice & Mix:** Gemini TTS (`sadachbia`) + tactile SFX + sidechained 48kHz stereo bed

## Spoken Script
| Beat | Visual Window | Line |
|---|---|---|
| `ep05_01` | `0.00–4.02s` | *"Stop splitting PDFs into blind five-hundred-char chunks."* |
| `ep05_02` | `4.02–8.47s` | *"Fixed slices sever sentences mid-fact and trigger confident hallucinations."* |
| `ep05_03` | `8.47–12.48s` | *"Index tiny child chunks for recall, then feed parent sections."* |
| `ep05_04` | `12.48–16.17s` | *"Prepend document headers and enforce inline source-page tags on every claim."* |
| `ep05_05` | `16.17–20.25s` | *"Watch out though: contextual prefixes double ingestion tokens — cache writes."* |
| `ep05_06` | `20.25–24.10s` | *"Send this to the engineer whose RAG invents answers."* |

## Instagram Caption (In-App Self-Contained)
```text
Blindly splitting PDFs every 500 characters silently breaks tables, exceptions, and rules in half. Here is how to stop RAG hallucinations:

❌ Bug: Fixed-length chunking
Cutting right before *"except on legacy plans"* makes the retrieved slice say the exact opposite of your document.

✅ Fix 1: Parent-Child Chunking
Embed small ~200–300 token child chunks for laser-sharp retrieval — then pass the full parent section into the LLM context.

✅ Fix 2: Contextual Prefix Headers
Prepend `[Doc Title · Section · Effective Date]` to each chunk before embedding so orphaned rows never lose scope.

✅ Fix 3: Strict Inline `[page]` Citations
Instruct the model to attach verifiable chunk/page IDs per claim or reply *"Not found in sources"*.

⚠️ The Catch:
Using an LLM to summarize context per chunk adds ingestion token cost — turn on prompt prefix caching per document and ingest incrementally by file hash.

Send this to someone on your team still debugging hallucinated RAG replies — and save for your pipeline build.

What chunking strategy worked best on your docs?

#AIEngineering #RAG #GenerativeAI #SoftwareEngineering #LLM #Python #ProductionAI
```

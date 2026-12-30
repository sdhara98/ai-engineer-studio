# EP04 — Why Vector Search Misses SKU-904 & ERR-42

- **Scheduled For:** `2026-01-01` (Day 4 (2026-01-01) @ `7:30 PM IST`)
- **Source Sessions:** `S11 + S12`
- **Format:** `V3` Multi-Scene Motion Retention Architecture (`23.5s`, `1080×1920`, `30fps`, `3:4` center-safe top `@ y>=248px`)
- **Voice & Mix:** Gemini TTS (`alnilam`) + tactile SFX + sidechained 48kHz stereo bed

## Spoken Script
| Beat | Visual Window | Line |
|---|---|---|
| `ep04_01` | `0.00–2.69s` | *"Vector search alone misses exact error codes."* |
| `ep04_02` | `2.69–7.01s` | *"Search SKU nine-oh-four, and dense embeddings return fuzzy garbage."* |
| `ep04_03` | `7.01–11.25s` | *"Combine keyword B-M-twenty-five with vector search using Reciprocal Rank Fusion."* |
| `ep04_04` | `11.25–15.61s` | *"Then cross-encoder reranking pushes top citations straight to number one."* |
| `ep04_05` | `15.61–19.68s` | *"Watch out though: reranking fifty candidates adds latency — cap K."* |
| `ep04_06` | `19.68–23.50s` | *"Send this to whoever still ships pure cosine search."* |

## Instagram Caption (In-App Self-Contained)
```text
Your RAG bot sounds fluent — then fails completely when users search `SKU-904` or `ERR-42`. Here is the fix:

❌ Bug: Vector-only cosine similarity
Embeddings compress meaning into smooth vectors, often ranking vague paragraphs above exact product IDs, dates, or error codes.

✅ Fix 1: Dual Retrieval (BM25 + pgvector)
Run exact lexical matching alongside semantic vector search so both synonyms and literal IDs survive.

✅ Fix 2: Reciprocal Rank Fusion (RRF)
Merge both ranked lists cleanly without fragile raw score normalization.

✅ Fix 3: Cross-Encoder Rerank (Top-5)
Score the top candidate pairs together before stuffing chunks into the prompt.

⚠️ The Catch:
Running a cross-encoder on 50–100 docs adds hundreds of milliseconds to TTFT — cap candidate inputs around `top_k=20`.

Send this to a teammate still debugging pure cosine search — and save for your next RAG build.

Quick check: pgvector or dedicated vector DB in prod?

#AIEngineering #RAG #VectorDatabase #Postgres #SoftwareEngineering #SystemDesign #LLM
```

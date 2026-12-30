"""Single canonical spec source for EP04–EP08 Reels, Stories, Blueprints, and Captions."""

EPISODES_V3 = {
    "EP04": {
        "slug": "hybrid-search-rag",
        "date": "2026-01-01",
        "day_label": "Day 4 (2026-01-01)",
        "sessions": "S11 + S12",
        "title": "Why Vector Search Misses SKU-904 & ERR-42",
        "voice": "alnilam",
        "duration": 23.5,
        "chords": [(0.0, 2.45, "Dm9"), (2.45, 3.55, "Bbmaj7"), (6.0, 4.6, "Fmaj7"), (10.6, 4.8, "C9sus"), (15.6, 4.35, "Gm9"), (19.95, 3.55, "Dm9")],
        "acts": [
            {"id": "ep04_01", "style": "urgent senior engineer hook", "text": "Vector search alone misses exact error codes.", "slot": [0.06, 2.35], "chunks": ["Vector search alone", "misses EXACT", "ERROR CODES."]},
            {"id": "ep04_02", "style": "crisp diagnostic pace", "text": "Search SKU nine-oh-four, and dense embeddings return fuzzy garbage.", "slot": [2.48, 5.85], "chunks": ["Search SKU-904", "and vectors return", "FUZZY NOISE."]},
            {"id": "ep04_03", "style": "clear architectural solution", "text": "Combine keyword B-M-twenty-five with vector search using Reciprocal Rank Fusion.", "slot": [6.00, 10.50], "chunks": ["Fuse BM25 +", "pgvector using", "RRF SCORING."]},
            {"id": "ep04_04", "style": "energetic engineering insight", "text": "Then cross-encoder reranking pushes top citations straight to number one.", "slot": [10.65, 15.35], "chunks": ["Cross-encoder rerank", "lifts the exact doc", "TO RANK #1."]},
            {"id": "ep04_05", "style": "knowing trade-off warning", "text": "Watch out though: reranking fifty candidates adds latency — cap K.", "slot": [15.65, 19.85], "chunks": ["Watch out:", "Reranking 50 docs", "ADDS LATENCY."]},
            {"id": "ep04_06", "style": "warm punchy closer", "text": "Send this to whoever still ships pure cosine search.", "slot": [20.00, 23.15], "chunks": ["Send to whoever", "still ships pure", "COSINE SEARCH."]},
        ],
        "scenes": {
            "s0": {"badge": "PROD MISS · VECTOR-ONLY RAG", "h1": "Vector search fails", "h2": "on SKU-904.", "col": "#FF4D6D", "fn": "retriever.py", "line1": "hits = pgvector.search('SKU-904 ERR-42')", "line2": "top1 = hits[0]", "line3": "✕ Exact SKU-904 recall: 0% match!", "stamp": "MISSED ID"},
            "s1": {"badge": "COSINE SIMILARITY TRAP", "h1": "Dense vectors blur", "h2": "exact tokens.", "col": "#FF4D6D", "fn": "dense_only.sql", "line1": "- ORDER BY embedding <=> query_vec LIMIT 5", "line2": "✕ Embeddings average meaning — drop symbols", "chips": [["FAIL #1", "Drops SKU-904"], ["FAIL #2", "Misses ERR-42"], ["FAIL #3", "Top-1 wrong doc"]]},
            "s2": {"badge": "HYBRID + RRF FUSION", "h1": "Fuse BM25 +", "h2": "pgvector first.", "col": "#38CCFF", "nodes": [["BM25 Keyword", "EXACT TOKENS"], ["RRF Fusion", "MERGE LISTS"], ["SKU-904 Found", "TOP CANDIDATES"]], "blocked": "✓ EXACT ID + SEMANTIC COMBINED", "fn": "hybrid_search.sql", "bad": "- vector_only(query, k=5)", "good": "+ rrf_merge(bm25(q,20), vector(q,20))"},
            "s3": {"badge": "RERANK TO PRECISION", "h1": "Cross-encoder lifts", "h2": "exact doc #1.", "col": "#14D994", "top_tag": "STEP A // BM25 + DENSE GATE", "top_title": "Candidate Recall -> 40 Mixed Chunks", "top_sub": "Catches rare error IDs + synonyms together", "top_val": "RECALLED", "top_lbl": "HIGH RECALL", "bot_tag": "STEP B // CROSS-ENCODER RERANK", "bot_title": "Score Pairs -> Keep Top 5 Citations", "bot_sub": "Deep token interaction per query-doc pair", "v0": 48, "v1": 94, "fmt": "pct", "bot_lbl": "TOP-3 RECALL"},
            "s4": {"badge": "THE CATCH · LATENCY BUDGET", "h1": "Reranking 50 docs", "h2": "spikes latency.", "col": "#FFCC38", "before_lbl": "BEFORE: K=50 RERANK", "after_lbl": "AFTER: CAP K=20", "before_lines": ["pairs = 50 docs", "cross_encoder(50)", "p95 = 780ms", "slow response..."], "after_lines": ["top_k = 20 pairs", "rerank_top(5)", "fast TTFT!"], "metric_title": "RERANK P95 LATENCY", "ms0": 780, "ms1": 165, "bad_lbl": "K=50 TOO SLOW ✕", "good_lbl": "CAP AT TOP-20 ✓"},
            "s5": {"badge": "PRODUCTION CHECKLIST", "h1": "Send to whoever", "h2": "uses cosine only.", "col": "#38CCFF", "fn": "rag_search.md", "rows": ["✓ 01: BM25 exact keywords + pgvector", "✓ 02: Reciprocal Rank Fusion (RRF)", "✓ 03: Cross-encoder rerank (cap K=20)"]},
        },
        "story": {
            "pill": "@learnai4all · EP04 CHEAT SHEET", "head": "Why Vectors Miss", "sub": "Exact IDs.", "col": "#FF4D6D",
            "desc": "Pure cosine similarity drops SKUs & error codes. Upgrade your RAG pipeline:",
            "rows": [["00", "Vector Only", "SKU-904 lost in averages", "#FF4D6D", "row-danger"], ["01", "BM25 Keyword", "Exact SKU & error match", "#38CCFF", ""], ["02", "pgvector Dense", "Captures user synonyms", "#B394FF", ""], ["03", "RRF + Rerank", "Pushes right doc to #1", "#14D994", ""], ["!!", "Latency Catch ★", "Cap rerank pairs at K<=20", "#FFCC38", "row-highlight"]],
            "before": "SKU-904 ──► cosine only ──► Wrong FAQ", "after": "BM25 + Vector ──► Rerank(20) ──► Rank #1", "cta": "Watch the full EP04 Reel on the grid ↓",
        },
        "caption": """Your RAG bot sounds fluent — then fails completely when users search `SKU-904` or `ERR-42`. Here is the fix:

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

#AIEngineering #RAG #VectorDatabase #Postgres #SoftwareEngineering #SystemDesign #LLM""",
    },
    "EP05": {
        "slug": "rag-chunking-citations",
        "date": "2026-01-02",
        "day_label": "Day 5 (2026-01-02)",
        "sessions": "S13 + S14",
        "title": "Why RAG Hallucinates Answers It Never Read",
        "voice": "sadachbia",
        "duration": 23.5,
        "chords": [(0.0, 2.45, "Dm9"), (2.45, 3.55, "Am7"), (6.0, 4.6, "Fmaj7"), (10.6, 4.8, "C9sus"), (15.6, 4.35, "Gm9"), (19.95, 3.55, "Dm9")],
        "acts": [
            {"id": "ep05_01", "style": "sharp senior dev hook", "text": "Stop splitting PDFs into blind five-hundred-char chunks.", "slot": [0.06, 2.35], "chunks": ["Stop splitting PDFs", "into blind", "500-CHAR CHUNKS."]},
            {"id": "ep05_02", "style": "clear diagnostic cadence", "text": "Fixed slices sever sentences mid-fact and trigger confident hallucinations.", "slot": [2.48, 5.85], "chunks": ["Fixed slices cut", "sentences mid-fact", "AND HALLUCINATE."]},
            {"id": "ep05_03", "style": "confident solution reveal", "text": "Index tiny child chunks for recall, then feed parent sections.", "slot": [6.00, 10.50], "chunks": ["Match child chunks,", "return FULL", "PARENT CONTEXT."]},
            {"id": "ep05_04", "style": "brisk technical flow", "text": "Prepend document headers and enforce inline source-page tags on every claim.", "slot": [10.65, 15.35], "chunks": ["Add doc headers +", "enforce inline", "[PAGE N] CITATIONS."]},
            {"id": "ep05_05", "style": "knowing trade-off warning", "text": "Watch out though: contextual prefixes double ingestion tokens — cache writes.", "slot": [15.65, 19.85], "chunks": ["Watch out:", "Contextual prefixes", "ADD WRITE COST."]},
            {"id": "ep05_06", "style": "warm closer", "text": "Send this to the engineer whose RAG invents answers.", "slot": [20.00, 23.15], "chunks": ["Send to whoever", "still wonders why RAG", "HALLUCINATES."]},
        ],
        "scenes": {
            "s0": {"badge": "PROD BUG · ORPHANED CHUNKS", "h1": "Blind slicing triggers", "h2": "hallucinations.", "col": "#FF4D6D", "fn": "chunker.py", "line1": "chunks = split_text(pdf, size=500)  # blind!", "line2": "cut = chunks[14]  # split", "line3": "✕ Bot replies: 'Sure! Refunds allowed.'", "stamp": "HALLUCINATED"},
            "s1": {"badge": "CONTEXT SEVERANCE", "h1": "Chunks lose who", "h2": "and which table.", "col": "#FF4D6D", "fn": "broken_split.log", "line1": "- chunk_14: '...only applies to Q3 legacy tier.'", "line2": "✕ LLM guesses wrong product + page number", "chips": [["FAIL #1", "Split mid-rule"], ["FAIL #2", "No doc title"], ["FAIL #3", "Zero proof tag"]]},
            "s2": {"badge": "PARENT-CHILD RETRIEVAL", "h1": "Search small, feed", "h2": "full parent section.", "col": "#38CCFF", "nodes": [["Child 256t", "SHARP MATCH"], ["Parent Link", "EXPAND SECTION"], ["Full Context", "ZERO GUESS"]], "blocked": "✓ SURROUNDING TABLE + HEADER PRESERVED", "fn": "parent_rag.py", "bad": "- context = retrieved_500_char_slice", "good": "+ context = db.get_parent(child.parent_id)"},
            "s3": {"badge": "CONTEXT + [PAGE N] PROOF", "h1": "Add headers &", "h2": "cite every page.", "col": "#14D994", "top_tag": "STEP A // CONTEXTUAL PREFIX", "top_title": "[Policy v4 · Auth Section] + chunk", "top_sub": "Prepend doc/heading summary at ingest", "top_val": "ANCHORED", "top_lbl": "CLEAR SCOPE", "bot_tag": "STEP B // MANDATORY CITATIONS", "bot_title": "Inline [source_id, page] Verification", "bot_sub": "Drops ungrounded claims automatically", "v0": 34, "v1": 8, "fmt": "pct_down", "bot_lbl": "ERROR RATE"},
            "s4": {"badge": "THE CATCH · INGEST BUDGET", "h1": "Contextual prefixes", "h2": "add write tokens.", "col": "#FFCC38", "before_lbl": "NAIVE RE-INGEST", "after_lbl": "CACHED INGEST", "before_lines": ["each chunk =", "send full PDF", "no prefix cache", "$$$ ingest bill"], "after_lines": ["cache full PDF", "batch 1x ingest", "store metadata"], "metric_title": "INGEST WRITE COST", "ms0": 100, "ms1": 15, "fmt": "dollar", "bad_lbl": "UNCACHED INGEST ✕", "good_lbl": "PREFIX CACHE WRITE ✓"},
            "s5": {"badge": "PRODUCTION CHECKLIST", "h1": "Send to whoever", "h2": "slices 500 chars.", "col": "#38CCFF", "fn": "rag_ingest.md", "rows": ["✓ 01: Small child search -> full parent return", "✓ 02: Prepend [Doc + Section] header cleanly", "✓ 03: Enforce strict inline [page] citations"]},
        },
        "story": {
            "pill": "@learnai4all · EP05 CHEAT SHEET", "head": "Fix RAG", "sub": "Hallucinations.", "col": "#FF4D6D",
            "desc": "Blind 500-char slicing breaks rules & tables in half. Upgrade your RAG ingestion:",
            "rows": [["00", "Blind Fixed Split", "Severs context mid-clause", "#FF4D6D", "row-danger"], ["01", "Parent-Child", "Match 256t, return 1024t", "#38CCFF", ""], ["02", "Doc Header Tag", "Prepend file + section name", "#B394FF", ""], ["03", "Inline [Page N]", "Force verifiable citations", "#14D994", ""], ["!!", "Ingest Catch ★", "Use prompt caching at ingest", "#FFCC38", "row-highlight"]],
            "before": "Raw PDF ──► 500ch cut ──► Hallucinated Answer", "after": "Child Match ──► Parent + Header ──► [Page 4]", "cta": "Watch the full EP05 Reel on the grid ↓",
        },
        "caption": """Blindly splitting PDFs every 500 characters silently breaks tables, exceptions, and rules in half. Here is how to stop RAG hallucinations:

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

#AIEngineering #RAG #GenerativeAI #SoftwareEngineering #LLM #Python #ProductionAI""",
    },
    "EP06": {
        "slug": "early-evals-ci-gate",
        "date": "2026-01-03",
        "day_label": "Day 6 (2026-01-03) — KEYSTONE LAYER 04",
        "sessions": "S23 + S25",
        "title": "Changed 1 Prompt Line — Broke 10 Prod Queries",
        "voice": "alnilam",
        "duration": 23.5,
        "chords": [(0.0, 2.45, "Dm9"), (2.45, 3.55, "Bbmaj7"), (6.0, 4.6, "Fmaj7"), (10.6, 4.8, "C9sus"), (15.6, 4.35, "Gm9"), (19.95, 3.55, "Dm9")],
        "acts": [
            {"id": "ep06_01", "style": "urgent warning hook", "text": "One prompt edit silently broke ten prod queries.", "slot": [0.06, 2.35], "chunks": ["One prompt tweak", "broke TEN", "PROD QUERIES."]},
            {"id": "ep06_02", "style": "diagnostic reality check", "text": "Passing three local demos hides regressions across real edge cases.", "slot": [2.48, 5.85], "chunks": ["Three local demos", "hide silent breakages", "IN PRODUCTION."]},
            {"id": "ep06_03", "style": "decisive engineering solution", "text": "Lock twenty real failure cases into your golden eval dataset.", "slot": [6.00, 10.50], "chunks": ["Lock 20 real cases", "into a GOLDEN", "EVAL DATASET."]},
            {"id": "ep06_04", "style": "crisp CI workflow cadence", "text": "Run faithfulness and recall assertions automatically on every pull request.", "slot": [10.65, 15.35], "chunks": ["Gate every PR on", "faithfulness +", "RECALL IN CI."]},
            {"id": "ep06_05", "style": "senior trade-off caution", "text": "Watch out though: LLM judges drift too — calibrate weekly.", "slot": [15.65, 19.85], "chunks": ["Watch out:", "LLM judges drift —", "CALIBRATE WEEKLY."]},
            {"id": "ep06_06", "style": "punchy closer", "text": "Send this to whoever ships prompt tweaks on vibes.", "slot": [20.00, 23.15], "chunks": ["Send to whoever", "still merges prompts", "ON VIBES."]},
        ],
        "scenes": {
            "s0": {"badge": "LAYER 04 · THE MISSING KEYSTONE", "h1": "1 prompt edit broke", "h2": "10 prod queries.", "col": "#FF4D6D", "fn": "prompt_v9.diff", "line1": "+ 'Keep answers ultra concise and friendly.'", "line2": "passed_demo = True", "line3": "✕ Prod: dropped refund disclaimers on 10 cases", "stamp": "REGRESSED"},
            "s1": {"badge": "VIBE-EVAL TRAP", "h1": "Manual checks miss", "h2": "silent regressions.", "col": "#FF4D6D", "fn": "manual_test.log", "line1": "✓ tested 3 easy prompts locally -> 'looks good!'", "line2": "✕ 14 edge cases broken without a single exception", "chips": [["FAIL #1", "Quiet refusal drop"], ["FAIL #2", "Lost JSON fields"], ["FAIL #3", "Zero CI signal"]]},
            "s2": {"badge": "20-Q GOLDEN DATASET", "h1": "Turn prod bugs into", "h2": "a 20-case golden set.", "col": "#FFCC38", "nodes": [["Prod Logs", "REAL FAILURES"], ["20-Q Golden", "EXPECTED RULES"], ["Eval Runner", "SCORE EVERY DIFF"]], "blocked": "✓ TEST PROMPT + MODEL + CHUNKING TOGETHER", "fn": "golden_set.json", "bad": "# Testing 3 happy paths by hand", "good": "+ run_evals('golden_20q.json', assert>=0.90)"},
            "s3": {"badge": "AUTOMATED CI EVAL GATE", "h1": "Block regressions", "h2": "before deploy.", "col": "#14D994", "top_tag": "STEP A // RAG + FORMAT CHECKS", "top_title": "Recall@K + Schema Valid + Citations", "top_sub": "Deterministic checks run in < 2 seconds", "top_val": "ASSERT OK", "top_lbl": "DETERMINISTIC", "bot_tag": "STEP B // FAITHFULNESS GATE", "bot_title": "PR Blocked If Faithfulness Drops Below 90%", "bot_sub": "Zero silent regressions reach prod", "v0": 62, "v1": 94, "fmt": "pct", "bot_lbl": "FAITHFULNESS"},
            "s4": {"badge": "THE CATCH · JUDGE DRIFT", "h1": "LLM judges drift", "h2": "calibrate weekly.", "col": "#FFCC38", "before_lbl": "UNCHECKED JUDGE", "after_lbl": "HUMAN CALIBRATED", "before_lines": ["blind LLM judge", "auto passes noise", "model upgrade shifts", "false green 95%"], "after_lines": ["human grade 20 rows", "pin judge version", "trace diffs weekly"], "metric_title": "HUMAN AGREEMENT %", "ms0": 64, "ms1": 93, "fmt": "pct_direct", "bad_lbl": "UNVERIFIED JUDGE ✕", "good_lbl": "HUMAN ALIGNED ✓"},
            "s5": {"badge": "KEYSTONE RULE · LAYER 04", "h1": "Send to whoever", "h2": "merges on vibes.", "col": "#FFCC38", "fn": "ci_evals.yaml", "rows": ["✓ 01: Save 20 real edge cases BEFORE agents", "✓ 02: Assert schema + recall + faithfulness in CI", "✓ 03: Recalibrate LLM judges on human labels"]},
        },
        "story": {
            "pill": "@learnai4all · EP06 KEYSTONE", "head": "Build Evals", "sub": "Before Agents.", "col": "#FFCC38",
            "desc": "Tweaking 1 prompt line breaks old queries silently. Run this CI gate BEFORE scaling:",
            "rows": [["00", "Vibe Testing", "3 manual demos hide prod bugs", "#FF4D6D", "row-danger"], ["01", "20-Q Golden Set", "Log real user failures first", "#FFCC38", "row-highlight"], ["02", "Deterministic Checks", "JSON schema + Recall@K", "#38CCFF", ""], ["03", "Faithfulness CI Gate", "Block PR if score < 0.90", "#14D994", ""], ["!!", "Judge Catch ★", "Calibrate judges vs humans weekly", "#B394FF", ""]],
            "before": "Edit Prompt ──► 3 Local Checks ──► Break Prod", "after": "Edit Prompt ──► 20-Q CI Gate ──► Safe Ship", "cta": "Watch the full EP06 Reel on the grid ↓",
        },
        "caption": """Every AI team learns this the hard way: editing one "harmless" line in a system prompt silently breaks 10 older use cases.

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

#AIEngineering #LLMOps #Evals #SoftwareEngineering #RAG #CI #ProductionAI""",
    },
    "EP07": {
        "slug": "agent-guardrails-mcp",
        "date": "2026-01-04",
        "day_label": "Day 7 (2026-01-04)",
        "sessions": "S17 + S18",
        "title": "Why AI Agents Double-Book & Burn $4 Loops",
        "voice": "sadachbia",
        "duration": 23.5,
        "chords": [(0.0, 2.45, "Dm9"), (2.45, 3.55, "Am7"), (6.0, 4.6, "Fmaj7"), (10.6, 4.8, "C9sus"), (15.6, 4.35, "Gm9"), (19.95, 3.55, "Dm9")],
        "acts": [
            {"id": "ep07_01", "style": "shocked senior engineer hook", "text": "This agent loop just booked one meeting thrice.", "slot": [0.06, 2.35], "chunks": ["One agent retry", "booked that slot", "THREE TIMES."]},
            {"id": "ep07_02", "style": "crisp diagnostic cadence", "text": "Retrying unbounded loops without side-effect guards burns wallets fast.", "slot": [2.48, 5.85], "chunks": ["Unbounded loops", "on write tools", "BURN PRODUCTION."]},
            {"id": "ep07_03", "style": "authoritative fix reveal", "text": "Enforce a strict step budget and validate typed M-C-P contracts.", "slot": [6.00, 10.50], "chunks": ["Cap max_steps=6 +", "validate typed", "MCP CONTRACTS."]},
            {"id": "ep07_04", "style": "energetic guardrail walkthrough", "text": "Pass an idempotency key and require human approval before mutations.", "slot": [10.65, 15.35], "chunks": ["Add idempotency +", "human confirm", "BEFORE WRITES."]},
            {"id": "ep07_05", "style": "knowing trade-off insight", "text": "Watch out though: pausing for approval slows autonomous flows — batch.", "slot": [15.65, 19.85], "chunks": ["Watch out:", "Approval gates", "ADD UX PAUSE."]},
            {"id": "ep07_06", "style": "sharp closer", "text": "Send this to whoever gave agents raw write access.", "slot": [20.00, 23.15], "chunks": ["Send to whoever", "gave agents", "RAW WRITE ACCESS."]},
        ],
        "scenes": {
            "s0": {"badge": "PROD INCIDENT · RUNAWAY LOOP", "h1": "Your agent booked", "h2": "1 meeting 3 times.", "col": "#FF4D6D", "fn": "agent_loop.py", "line1": "while not done: call_tool('create_event')", "line2": "retry_count += 3", "line3": "✕ Cost: $4.20 burned + 3 calendar invites", "stamp": "CHARGED 3X"},
            "s1": {"badge": "AGENT FAILURE MODES", "h1": "Loops + writes =", "h2": "silent disasters.", "col": "#FF4D6D", "fn": "agent_trace.log", "line1": "- Turn 12: retrying 'refund_user' after 502...", "line2": "✕ LLM treats HTTP timeout as 'try again!'", "chips": [["FAIL #1", "Infinite loops"], ["FAIL #2", "Triple writes"], ["FAIL #3", "Runaway bill"]]},
            "s2": {"badge": "BOUNDED MCP LOOP", "h1": "Cap steps & lock", "h2": "typed MCP tools.", "col": "#2EE6D1", "nodes": [["ReAct Loop", "MAX_STEPS = 6"], ["MCP Contract", "STRICT ARGS"], ["Safe Execute", "BOUNDED RUN"]], "blocked": "✕ RUNAWAY TURN 7+ BLOCKED CLEANLY", "fn": "bounded_agent.py", "bad": "- while not answer: run_any_tool()", "good": "+ run_agent(max_steps=6, tools=mcp_strict)"},
            "s3": {"badge": "SAFE WRITE GUARDRAILS", "h1": "Idempotency &", "h2": "human approval.", "col": "#14D994", "top_tag": "STEP A // DEDUPLICATED WRITES", "top_title": "Pass Idempotency-Key Per Tool Call", "top_sub": "Retries return cached result instead of 3x writes", "top_val": "RUN ONCE", "top_lbl": "IDEMPOTENT", "bot_tag": "STEP B // HUMAN-IN-THE-LOOP GATE", "bot_title": "Pause Writes (Email / Billing / Delete)", "bot_sub": "Reads run freely; state mutations ask first", "v0": 3, "v1": 1, "fmt": "writes", "bot_lbl": "SIDE EFFECTS"},
            "s4": {"badge": "THE CATCH · UX LATENCY", "h1": "Approval gates", "h2": "pause the UX flow.", "col": "#FFCC38", "before_lbl": "PAUSE EVERY STEP", "after_lbl": "BATCHED PREVIEW", "before_lines": ["confirm step 1", "confirm step 2", "confirm step 3", "user closes tab"], "after_lines": ["agent runs reads", "queues 1 diff card", "1 click approve!"], "metric_title": "APPROVAL FRICTION", "ms0": 900, "ms1": 180, "fmt": "pct_bar_label", "bad_lbl": "POPUP FATIGUE ✕", "good_lbl": "ONE BATCH DIFF ✓"},
            "s5": {"badge": "PRODUCTION CHECKLIST", "h1": "Send to whoever", "h2": "trusts loops blindly.", "col": "#2EE6D1", "fn": "agent_rules.md", "rows": ["✓ 01: Hard max_steps + token budget stop", "✓ 02: Strict MCP schemas + idempotency key", "✓ 03: Batched human confirmation on writes"]},
        },
        "story": {
            "pill": "@learnai4all · EP07 CHEAT SHEET", "head": "Stop Runaway", "sub": "Agent Loops.", "col": "#2EE6D1",
            "desc": "One retry on a write tool creates 3 charges or 3 bookings. Guard every agent loop:",
            "rows": [["00", "Unbounded While", "Retries burn tokens & writes", "#FF4D6D", "row-danger"], ["01", "Cap max_steps=6", "Hard stop + budget ceiling", "#2EE6D1", ""], ["02", "Typed MCP Tools", "Validate args before running", "#38CCFF", ""], ["03", "Idempotency + Confirm", "1 key + batch approval diff", "#14D994", ""], ["!!", "UX Catch ★", "Batch writes so users don't fatigue", "#FFCC38", "row-highlight"]],
            "before": "Timeout ──► Retry Loop ──► 3x Writes ($4.20)", "after": "Reads Free ──► Diff Preview ──► Safe Commit", "cta": "Watch the full EP07 Reel on the grid ↓",
        },
        "caption": """Never wire a `while True` agent straight into production write APIs. One slow timeout can trigger triple bookings or triple refunds.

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

#AIEngineering #AIAgents #MCP #SystemDesign #SoftwareEngineering #LLM #ProductionAI""",
    },
    "EP08": {
        "slug": "llm-gateway-routing-cache",
        "date": "2026-01-05",
        "day_label": "Day 8 (2026-01-05)",
        "sessions": "S29 + S30",
        "title": "Why Sending 'Hi' to Frontier Models Ruins Margin",
        "voice": "alnilam",
        "duration": 23.5,
        "chords": [(0.0, 2.45, "Dm9"), (2.45, 3.55, "Bbmaj7"), (6.0, 4.6, "Fmaj7"), (10.6, 4.8, "C9sus"), (15.6, 4.35, "Gm9"), (19.95, 3.55, "Dm9")],
        "acts": [
            {"id": "ep08_01", "style": "direct business-engineering hook", "text": "Stop sending simple greetings to frontier LLMs.", "slot": [0.06, 2.35], "chunks": ["Stop sending 'Hi'", "to your", "FRONTIER MODEL."]},
            {"id": "ep08_02", "style": "sharp margin diagnostic", "text": "One giant model handles easy queries and destroys margins.", "slot": [2.48, 5.85], "chunks": ["Frontier pricing on", "trivial requests", "KILLS MARGINS."]},
            {"id": "ep08_03", "style": "confident gateway architecture", "text": "Put an L-L-M gateway upfront to route easy tasks cheap.", "slot": [6.00, 10.50], "chunks": ["Route simple tasks", "to mini models", "AT GATEWAY."]},
            {"id": "ep08_04", "style": "fast high-leverage walkthrough", "text": "Serve repeated FAQs from semantic cache with automatic provider fallbacks.", "slot": [10.65, 15.35], "chunks": ["Add Redis semantic", "cache + instant", "FALLBACK ROUTING."]},
            {"id": "ep08_05", "style": "critical multi-tenant catch", "text": "Watch out though: un-scoped semantic cache leaks private user data.", "slot": [15.65, 19.85], "chunks": ["Watch out:", "Global cache keys", "LEAK TENANT DATA."]},
            {"id": "ep08_06", "style": "relatable closer", "text": "Send this to whoever runs one model for everything.", "slot": [20.00, 23.15], "chunks": ["Send to whoever", "routes everything to", "ONE BIG MODEL."]},
        ],
        "scenes": {
            "s0": {"badge": "PROD ECONOMICS · COST BLEED", "h1": "Stop calling Opus", "h2": "just to classify 'Hi'.", "col": "#FF4D6D", "fn": "margin_burn.log", "line1": "POST /chat {'msg': 'Hi!'} -> Frontier LLM", "line2": "traffic_simple = '80%'", "line3": "✕ Monthly LLM bill: $18,400 (-80% wasted)", "stamp": "OVERPAYING"},
            "s1": {"badge": "SINGLE-MODEL BOTTLENECK", "h1": "One endpoint =", "h2": "slow + brittle + pricey.", "col": "#FF4D6D", "fn": "no_gateway.py", "line1": "- res = frontier_api.chat(prompt) # single point", "line2": "✕ Rate-limit 429 takes your whole app offline", "chips": [["FAIL #1", "10x token cost"], ["FAIL #2", "Slow 4s TTFT"], ["FAIL #3", "Zero 429 failover"]]},
            "s2": {"badge": "TIERED LLM GATEWAY", "h1": "Route easy cheap,", "h2": "hard to frontier.", "col": "#38CCFF", "nodes": [["Query Classifier", "FAST TRIAGE"], ["Mini / Flash", "80% TRAFFIC"], ["Frontier Model", "HARD 20% ONLY"]], "blocked": "✓ FALLBACK AUTOMATICALLY ON 429 / 5XX", "fn": "llm_gateway.py", "bad": "- always_call('frontier-large', msg)", "good": "+ route(msg, easy='flash', hard='frontier')"},
            "s3": {"badge": "SEMANTIC CACHE + FALLBACK", "h1": "Cache hits & zero", "h2": "downtime routing.", "col": "#14D994", "top_tag": "STEP A // AUTO FALLBACK CHAIN", "top_title": "Primary 429 -> Secondary Provider in 40ms", "top_sub": "Circuit breaker prevents user outages", "top_val": "99.95%", "top_lbl": "UPTIME SLA", "bot_tag": "STEP B // REDIS SEMANTIC CACHE", "bot_title": "Serve Top Repeated FAQs Under 30ms", "bot_sub": "Zero LLM cost on matching public queries", "v0": 100, "v1": 32, "fmt": "dollar", "bot_lbl": "MONTHLY COST"},
            "s4": {"badge": "THE CATCH · TENANT LEAK", "h1": "Global cache keys", "h2": "leak private data.", "col": "#FFCC38", "before_lbl": "UNSCOPED CACHE ✕", "after_lbl": "TENANT SCOPED ✓", "before_lines": ["key = embed(query)", "'What is my salary?'", "hits cached Alice!", "critical leak!"], "after_lines": ["key = tenant_id", "  + role + query", "or public FAQ only!"], "metric_title": "DATA ISOLATION", "ms0": 100, "ms1": 0, "fmt": "leak_zero", "bad_lbl": "SHARED KEY RISK ✕", "good_lbl": "TENANT SCOPED ✓"},
            "s5": {"badge": "PRODUCTION CHECKLIST", "h1": "Send to whoever", "h2": "runs 1 giant model.", "col": "#38CCFF", "fn": "gateway_spec.md", "rows": ["✓ 01: Route 80% simple work to mini/flash", "✓ 02: Fallback provider chain on 429 / timeout", "✓ 03: Tenant-scope semantic cache (FAQ-only)"]},
        },
        "story": {
            "pill": "@learnai4all · EP08 CHEAT SHEET", "head": "Cut AI Costs", "sub": "Without Quality Drop.", "col": "#14D994",
            "desc": "Sending every request to one frontier model burns margin & crashes on 429. Build this gateway:",
            "rows": [["00", "1 Giant Model", "80% traffic overpays 10x", "#FF4D6D", "row-danger"], ["01", "Tiered Routing", "Easy -> mini · Hard -> frontier", "#38CCFF", ""], ["02", "Provider Fallback", "Auto switch on 429 / 503", "#14D994", ""], ["03", "Semantic Cache", "Sub-30ms replies on FAQs", "#2EE6D1", ""], ["!!", "Security Catch ★", "Never cache private PII globally", "#FFCC38", "row-highlight"]],
            "before": "All Queries ──► 1 Frontier API ──► $$$ + 429", "after": "Gateway ──► Cache / Mini / Frontier ──► -68% Bill", "cta": "Watch the full EP08 Reel on the grid ↓",
        },
        "caption": """Running every greeting, classification, and extraction call through your most expensive frontier model ruins margins and creates a single point of failure.

❌ Bug: Single-model monolith
One 429 rate-limit takes down your whole product — while trivial tasks pay full frontier prices.

✅ Fix 1: Tiered Model Router
Route classification, formatting, and simple Q&A to fast mini/flash models; reserve frontier models for complex reasoning.

✅ Fix 2: Automatic Fallback Chain
Detect 429/5xx in your LLM gateway and fail over seamlessly across providers or regions.

✅ Fix 3: Semantic Cache for Public FAQs
Embed frequent non-personalized queries in Redis and serve verified answers in `< 30ms`.

⚠️ The Catch:
Never store personalized or auth-gated answers under global semantic cache keys — always partition keys by `(tenant_id, role)` or limit semantic caching strictly to public docs.

Send this to a teammate still paying frontier rates for everything — and save for your system design build.

Do you route across multiple model tiers in prod yet?

#AIEngineering #SystemDesign #LLMOps #CostOptimization #Redis #BackendDeveloper #ProductionAI""",
    },
}

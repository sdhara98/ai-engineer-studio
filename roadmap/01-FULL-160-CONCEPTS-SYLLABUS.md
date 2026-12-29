# Complete 160-Concept AI Engineer Syllabus (48 Sessions + 8 Builds)

Depth legend for working SDEs:
- **[DEEP]** — Know well enough to implement & debug in production
- **[WORK]** — Know the tradeoffs & build with a library/API
- **[AWARE]** — Understand the concept, when to use it, and vocabulary (skip rabbit holes for now)

---

## Area 01: Backend Foundations (20 concepts — Fast-Track Audit)
> **Official Reference:** [roadmap.sh/backend](https://roadmap.sh/backend)
> **Mini-Build 1:** URL shortener + rate limiter + background job queue

- **S01** — Core Web & Data Audit (`HTTP & REST` [WORK], `API design` [DEEP], `Auth: JWT, OAuth` [WORK], `Postgres` [DEEP], `Indexes` [WORK], `Transactions` [WORK])
- **S02** — Reliability & Async Systems (`Redis caching` [WORK], `Rate limiting` [DEEP], `Message queues` [DEEP], `Background jobs` [DEEP], `Webhooks` [WORK], `Idempotency` [DEEP], `Retries & backoff` [DEEP], `Timeouts` [DEEP])
- **S03** — Streaming & Ops Basics (`WebSockets, SSE` [DEEP — crucial for LLM streaming], `Docker` [WORK], `CI/CD` [WORK], `Logging` [DEEP], `Metrics` [WORK], `Load balancing` [AWARE])
- **S04** — **Build 1:** URL shortener + token-bucket rate limiter + async job queue (plus quick Python `async` + `pydantic` refresher if not already fluent)

---

## Area 02: LLM Internals & API Mastery (20 concepts)
> **Official References:**
> - [Karpathy: Intro to LLMs (1hr)](https://www.youtube.com/watch?v=zjkBMFhNj_g)
> - [3Blue1Brown: Transformers](https://www.youtube.com/watch?v=wjZofJX0v4M)
> - [Karpathy: Let's build GPT from scratch](https://www.youtube.com/watch?v=kCc8FmEb1nY) (optional deep dive)
> - [OpenAI Prompt Engineering Guide](https://platform.openai.com/docs/guides/prompt-engineering)
> - [OpenAI Structured Outputs Guide](https://platform.openai.com/docs/guides/structured-outputs)
> - [OpenAI Function Calling Guide](https://platform.openai.com/docs/guides/function-calling)
> - [Hugging Face LLM Course](https://huggingface.co/learn/llm-course)
> **Mini-Build 2:** Streaming CLI chatbot + live token & cost counter

- **S05** — How LLMs Actually Think (`Tokenization` [DEEP], `Transformers` [WORK], `Self-attention` [WORK], `Context window` [DEEP])
- **S06** — Decoding & Performance (`KV cache` [WORK], `Temperature, top-p` [DEEP], `Reasoning models` [WORK], `Prompt caching` [DEEP])
- **S07** — Controlling Outputs (`System prompts` [DEEP], `Few-shot` [DEEP], `Structured outputs` [DEEP], `Function calling` [DEEP])
- **S08** — Economics & Limits (`Token pricing` [DEEP], `Hallucinations` [DEEP], `Multimodal input` [WORK], `Streaming` [DEEP])
- **S09** — Customization Tradeoffs (`Fine-tune vs prompt` [DEEP], `LoRA` [AWARE], `Quantization` [AWARE], `Distillation` [AWARE])
- **S10** — **Build 2:** Streaming CLI chatbot with SSE, structured JSON mode, and real-time token/cost counter

---

## Area 03: Production RAG (20 concepts)
> **Official References:**
> - [Anthropic: Contextual Retrieval](https://www.anthropic.com/research/contextual-retrieval)
> - [pgvector GitHub](https://github.com/pgvector/pgvector)
> - [RAGAS Docs](https://docs.ragas.io/)
> - [Eugene Yan: Patterns for Building LLM Systems](https://eugeneyan.com/writing/llm-patterns/)
> **Mini-Build 3:** "Chat with your PDFs" with inline citations + **early 20-question eval set**

- **S11** — Vector Search Basics (`Embeddings` [DEEP], `Cosine similarity` [DEEP], `Vector databases` [WORK], `pgvector` [DEEP])
- **S12** — Indexing & Classic Retrieval (`HNSW index` [WORK], `Metadata filters` [DEEP], `BM25` [DEEP], `Hybrid search` [DEEP])
- **S13** — Ingestion Quality (`Document parsing` [DEEP], `Chunking` [DEEP], `Parent-child chunks` [DEEP], `Citations` [DEEP])
- **S14** — Advanced Retrieval (`Reranking` [DEEP], `Query rewriting` [DEEP], `HyDE` [WORK], `Contextual retrieval` [DEEP])
- **S15** — Next-Gen RAG & Metrics (`GraphRAG` [AWARE], `Agentic RAG` [WORK], `Recall@K` [DEEP], `MRR & nDCG` [WORK])
- **S16** — **Build 3:** "Chat with your PDFs" using `pgvector` + hybrid search + reranking + inline citations (and create a quick 20-question starter eval set)

---

## Area 04: AI Agents & Protocols (20 concepts)
> **Official References:**
> - [Anthropic: Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)
> - [Anthropic: Effective Context Engineering for AI Agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
> - [Model Context Protocol (MCP) Docs](https://modelcontextprotocol.io)
> - [Agent2Agent (A2A) Protocol](https://a2a-protocol.org)
> **Mini-Build 4:** Calendar-booking agent using a real MCP server tool

- **S17** — Core Agent Mechanics (`Tool calling` [DEEP], `Agent loop` [DEEP], `ReAct` [DEEP], `Stop conditions` [DEEP])
- **S18** — Reasoning Patterns (`Planning` [WORK], `Reflection` [WORK], `Error recovery` [DEEP], `Human in the loop` [DEEP])
- **S19** — Memory & Context Engineering (`Short-term memory` [DEEP], `Long-term memory` [WORK], `Context engineering` [DEEP], `Context compaction` [DEEP])
- **S20** — Protocols (`MCP servers` [DEEP], `MCP clients` [DEEP], `A2A protocol` [AWARE], `Computer use` [AWARE])
- **S21** — Multi-Agent & State (`Agent handoffs` [WORK], `Orchestrator-worker` [DEEP], `State, checkpoints` [DEEP], `Agent frameworks` [WORK — build raw loop first!])
- **S22** — **Build 4:** Agent that books calendar meetings via an MCP tool, with checkpoints, error recovery, and human confirmation before mutating state

---

## Area 05: Evals & Observability (20 concepts)
> **Official References:**
> - [Hamel Husain: Your AI Product Needs Evals](https://hamel.dev/blog/posts/evals/)
> - [DeepEval Docs](https://docs.confident-ai.com/)
> - [RAGAS Docs](https://docs.ragas.io/)
> - [Langfuse Docs](https://langfuse.com/docs)
> **Mini-Build 5:** 50-question eval suite for your RAG app running in CI

- **S23** — Eval Foundations (`Golden datasets` [DEEP], `Error analysis` [DEEP], `Tracing` [DEEP], `Prompt versioning` [DEEP])
- **S24** — Grading Strategies (`LLM as a judge` [DEEP], `Pairwise compare` [WORK], `Rubric scoring` [DEEP], `User feedback` [DEEP])
- **S25** — RAG Eval Metrics (`Faithfulness` [DEEP], `Answer relevance` [DEEP], `Context precision` [DEEP], `Context recall` [DEEP])
- **S26** — Agent Evals (`Tool-call accuracy` [DEEP], `Trajectory evals` [WORK], `Cost & latency evals` [DEEP], `Red-team evals` [WORK])
- **S27** — Ship Safely (`Regression suites` [DEEP], `Evals in CI` [DEEP], `Online evals` [WORK], `A/B tests` [WORK])
- **S28** — **Build 5:** 50-question golden dataset + automated eval pipeline in GitHub Actions for Build 3 & Build 4

---

## Area 06: AI System Design (20 concepts)
> **Official References:**
> - [LiteLLM Docs](https://docs.litellm.ai)
> - [Eugene Yan: LLM Patterns](https://eugeneyan.com/writing/llm-patterns/)
> - [Langfuse Docs](https://langfuse.com/docs)
> **Mini-Build 6:** Mini LLM Gateway (router + cache + fallback + cost logging)

- **S29** — Routing & Resilience (`Model routing` [DEEP], `Fallbacks` [DEEP], `LLM gateway` [DEEP], `Provider rate limits` [DEEP])
- **S30** — Caching & Speed (`Semantic caching` [WORK], `Prefix caching` [DEEP], `Streaming replies` [DEEP], `Time to first token` [DEEP])
- **S31** — Throughput & Queues (`Throughput, latency` [DEEP], `Batch inference` [WORK], `Async pipelines` [DEEP], `Queue-based agents` [DEEP])
- **S32** — Architecture Decisions (`Multi-tenant design` [DEEP], `RAG vs fine-tuning` [DEEP], `Context management` [DEEP], `Idempotent tools` [DEEP])
- **S33** — Economics & Telemetry (`Token budgets` [DEEP], `Observability` [DEEP], `Cost per request` [DEEP], `Cost optimization` [DEEP])
- **S34** — **Build 6:** Mini LLM Gateway supporting model routing, fallback providers, caching, rate limits, and per-request cost tracking

---

## Area 07: AI Security & Guardrails (20 concepts)
> **Official References:**
> - [OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/)
> - [OWASP GenAI Security Project](https://genai.owasp.org/)
> **Mini-Build 7:** Break your own agent, then harden it with guardrails & RBAC

- **S35** — Threat Landscape (`Prompt injection` [DEEP], `Indirect injection` [DEEP], `Jailbreaks` [DEEP], `OWASP LLM Top 10` [DEEP])
- **S36** — Defenses at the Boundary (`Input guardrails` [DEEP], `Output validation` [DEEP], `PII redaction` [DEEP], `Content moderation` [WORK])
- **S37** — Data & Access Control (`Data leakage` [DEEP], `RAG access control` [DEEP], `Data poisoning` [AWARE], `Secrets management` [DEEP])
- **S38** — Securing Agents & Tools (`Least-privilege tools` [DEEP], `Tool sandboxing` [DEEP], `Agent authorization` [DEEP], `Human approval` [DEEP])
- **S39** — Trust & Governance (`MCP server trust` [DEEP], `Audit logs` [DEEP], `Rate-limit abuse` [WORK], `Red teaming` [WORK])
- **S40** — **Build 7:** Red-team your Build 4 agent with 15 attacks (prompt injection, indirect injection, secret exfil), patch every flaw, and log audit trails

---

## Area 08: Inference & Deployment (20 concepts)
> **Official References:**
> - [vLLM Official Docs](https://docs.vllm.ai/)
> - [vLLM PagedAttention Blog](https://vllm.ai/blog/2023/06/20/vllm.html)
> **Mini-Build 8:** Serve an open-weight model, benchmark latency & cost per 1K requests

- **S41** — Hosting Decisions (`API vs self-hosting` [DEEP], `GPU types, memory` [WORK], `GPU vs API cost` [DEEP], `GGUF, local models` [WORK])
- **S42** — Serving Engines (`vLLM` [WORK], `Continuous batching` [WORK], `PagedAttention` [AWARE/WORK], `Speculative decoding` [AWARE])
- **S43** — Compression & Scaling (`INT8 / 4-bit` [WORK], `Autoscaling` [WORK], `Cold starts` [DEEP], `Serverless inference` [WORK])
- **S44** — Safe Rollouts (`Model versioning` [DEEP], `Canary releases` [WORK], `Shadow traffic` [WORK], `Drift monitoring` [WORK])
- **S45** — Production SLOs (`Latency SLOs` [DEEP], `Multi-region` [AWARE], `Fallback providers` [DEEP], `Cost dashboards` [DEEP])
- **S46** — **Build 8:** Serve an open model locally or on serverless GPU (e.g., via vLLM / quantized model), measure TTFT/TPS, and compute real cost per 1K requests

---

## Bonus Capstone Sessions (2026 Polish)
- **S47** — AI-Assisted Engineering & Multimodal Basics (structured repo context, audio/vision APIs, data-retention/ZDR check)
- **S48** — Portfolio & Public Proof Pack (polish top 3 GitHub repos, architecture diagrams, eval scorecards, and pinned Instagram/LinkedIn launch thread)

# S01 — Backend Core Audit (For Working SDEs)

**Goal (~35–40 min):** Don't re-watch beginner tutorials. Rapidly score yourself on the 6 backend concepts that AI apps hit hardest, fix 1 weak spot, and capture 1 takeaway for your Instagram Reel.

## Concepts Covered
1. `HTTP & REST`
2. `API design`
3. `Auth: JWT, OAuth`
4. `Postgres`
5. `Indexes`
6. `Transactions`

## 10-Minute Self-Test (Score 0–2 each)
- **HTTP & REST:** Can you explain status codes `429` (rate limit), `502`, `504` (timeout), and why LLM gateways care about `Retry-After`?
- **API design:** How would you design `/v1/chat` so it supports both non-streaming JSON responses and streaming events without breaking clients?
- **Auth (JWT / OAuth):** Why must an AI Agent calling tools on a user's behalf forward scoped user auth instead of a global admin API key?
- **Postgres:** Why is Postgres + `pgvector` often better than spinning up a separate vector DB on day 1?
- **Indexes:** Difference between a B-tree index (exact metadata filter like `tenant_id`) vs an approximate nearest neighbor index (`HNSW` for embeddings)?
- **Transactions:** When storing a user message + assistant reply + token usage charge, what breaks if you don't wrap them cleanly?

## Quick Action (20 min)
Pick the **single lowest-scoring item** above and write a 10-line note (or small code snippet) explaining it in your own words.

## Creator Trigger (5 min — for your Instagram page)
Write one sentence answering:
> *"What surprised me or tripped up most devs about Backend + AI today?"*

When you finish, reply **`done`** on your daily check-in — we'll log S01, unlock **S02**, and optionally run the Reel Studio Team on your takeaway!

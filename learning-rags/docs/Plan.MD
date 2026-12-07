**Problem statement: a knowledge retrieval system modelled on Pi KMS**

**Context:** Pi agents and users need answers grounded in Pattern's knowledge, which comes from many sources: Zendesk articles, documents users upload and other services. KMS ingests that knowledge, keeps it current, and returns permitted, relevant chunks to agents and users.

**Functional requirements**

1. **Ingest from multiple sources:** Zendesk, user uploads and other services, all mapped to a common document record (doc ID, source, name, core type, org, profile, updated-at).
2. **Process:** parse, chunk (1000 tokens with 100 overlap), embed (`text-embedding-3-small` in Pi), and store vectors in a namespace per `{profile_id}_{organization_id}`, linked to the doc by `entity_id`. Doc records live in Postgres, with heading and section metadata on each chunk.
3. **Freshness:** when a source doc changes or is deleted, re-embed or remove its chunks by doc ID so no ghost chunks remain.
4. **Retrieve:** take a query plus profile and org, then:
   - run dense vector search over the chunks
   - run a keyword lane on doc name and core type (trigram matching)
   - fuse the scores as 0.7 × score + 0.3, with keyword-only hits capped at 0.4 (RRF is optional)
   - apply the Postgres visibility check
   - return the top-k chunks with their sources
5. **Data questions:** route questions like "my buy box last month" to scoped DB tools instead of retrieval.
6. **Answer (optional):** a grounded answer with citations, refusing when the answer isn't in the chunks.
7. **Evaluate:** a golden question set measuring Recall@k, MRR and faithfulness.

**Non-functional requirements:** tenant isolation, low latency, cost tracking, and traces for every request.

**Services:** ingestion, retrieval, a router or answer service, an eval runner, Postgres, a vector DB and a queue.

**Known gaps to explore and measure:** no BM25 over chunk content, reranking off by default, no parent-child chunking or contextual retrieval, and query rewriting and refusal handling not verified.

The retrieval details above come from Pi Expert checking the code. How KMS ingests from and syncs with each source is unverified, so design that part yourself, or I can ask Pi Expert.
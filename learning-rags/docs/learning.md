https://rag-notes-visual-guide-s6if.pages.grok.bot/

RAGs
1. Tokenization:
  The process of splitting text into tokens, which are the smallest units a model reads, and mapping each token to an integer ID from the model's fixed vocabulary. The model only ever sees these IDs, never raw text.

  Tokens are usually whole words or subword pieces, produced by methods like BPE or WordPiece. Common words stay whole, and rare words get split up, so "playing" might become "play" + "ing".

1. Embeddings:
  An embedding is a dense vector of fixed length that represents the meaning of a piece of text, so that texts with similar meaning have vectors close to each other."

  Trade-off: more dimensions capture more nuance but cost more storage and slower search. Also, the query and the docs must be embedded with the same model.

2. Chunking:
    Chunking is splitting documents into smaller, self-contained pieces before embedding, so that each chunk carries one focused idea that can be retrieved on its own.

    Overlap
    1. Chunking Strategy:
      Inorder to improve the performance and retrieval score, we need to engineer the chunking, so there are couple of strategies we will discuss inorder to retain the meaning of the sentence and performance of the system

      - Fixed size window: Split the text into chunks of a fixed number of tokens (or characters), whatever the content. It's simple and fast, but it cuts sentences and ideas at the edges, so we add overlap, where neighbouring chunks share a few tokens and boundary context isn't lost.

      - Recursive chunking: Split using a priority list of separators: paragraph (`\n\n`), then line (`\n`), then sentence, then space. It tries the biggest separator first and only moves to a smaller one if a piece is still over the size limit, so it keeps paragraphs and sentences whole whenever it can. It's the usual default, for example LangChain's `RecursiveCharacterTextSplitter`.

      - Sentence chunking: Detect sentence boundaries with an NLP library such as NLTK or spaCy, then pack whole sentences into a chunk until the size limit is reached. No sentence is ever cut in the middle.

      - Semantic chunking: Embed each sentence and compare neighbouring sentences with cosine similarity. When the similarity drops below a set threshold, the topic has changed, so start a new chunk. It uses an embedding model, not an LLM, so the extra cost is one embedding per sentence.

      - Agentic chunking: An LLM reads the document and decides the chunk boundaries itself, sometimes rewriting the text into self-contained statements. It gives the best quality, but it's slow, costly at ingest, and non-deterministic. Use it for messy, high-value documents.

3. Evaluation of chunking: Run a controlled experiment. Keep everything fixed (embedding model, retriever, top-k and the query set) and change only the chunking strategy or size. Then compare retrieval metrics.


4. Vector DB: A vector DB stores embeddings along with their text and metadata, and uses an approximate nearest neighbour index to quickly find the vectors closest to a query vector.
  Types:

  - Dedicated vector DBs: Pinecone (managed), Qdrant, Weaviate, Milvus.
  - Vector support added to a DB you already have: pgvector for Postgres, OpenSearch or Elasticsearch, Redis.
  - Libraries: FAISS. It's just an index in memory, not a database, so there's no persistence, updates or filtering built in.

  - How to choose: scale (number of vectors), latency target, metadata filtering, hybrid (BM25 + vector) support, managed vs self-hosted, cost, and what your stack already runs.


5. Lexical vs semantic: semantic search matches meaning, so "car" can find "automobile", but it can miss exact terms like product codes, error codes, names and acronyms. Lexical search matches the exact words, which catches those terms. Use both.
  BM25: the standard lexical ranking algorithm. It scores a doc for a query using three things:
    - Term frequency with saturation: more occurrences of the query word score higher, but with diminishing returns, so 10 mentions isn't 10x better than 1. The parameter `k1` (usually 1.2 to 2.0) controls this.

    - IDF (rarity): rare words count more than common ones, so "HNSW" matters more than "the".

    - Document length normalization: long docs naturally contain more words, so BM25 adjusts for length so they don't win just by being long. The parameter `b` (usually 0.75) controls this.


    Weakness: no understanding of meaning, so no synonyms or paraphrases. That's why it's paired with semantic search in hybrid retrieval.

6. Now the problem is, We have both results from cosine and lexical how to merge them then the next concept comes fusion
  Fusion (combining lexical and semantic results):

  1. Weighted score fusion (blend): normalize each list's scores to 0–1 (min-max), then combine: score=α⋅dense+(1−α)⋅bm25\text{score} = \alpha \cdot \text{dense} + (1-\alpha) \cdot \text{bm25}score=α⋅dense+(1−α)⋅bm25.

    - Pros: tunable, and it uses how strong each match is.
    - Cons: sensitive to score distributions, and α has to be tuned per dataset (and re-tuned when the data changes).

  2. RRF (Reciprocal Rank Fusion): ignore scores and use only ranks: RRF(d)=∑r1k+rankr(d)\text{RRF}(d) = \sum_{r} \frac{1}{k + \text{rank}_r(d)}RRF(d)=∑r​k+rankr​(d)1​, with k usually 60.

  - Pros: no normalization, almost no tuning, robust. A doc ranked high in either list rises, and a doc ranked well in both rises most.
  - Cons: throws away score magnitude, so a near-perfect match and a barely-better one count the same.

  When to pick which: RRF is the safe default when there's no labeled data. Use the weighted blend when you have an eval set to tune α.


7. Reranking: is a second-stage step in retrieval. It takes the candidate chunks returned by first-stage search, scores each one's relevance to the query again using a more accurate (and slower) model, and reorders them so the most relevant chunks come first. Only the top few are then passed to the LLM.

  Types:
    1. Cross-encoder (most common): a small model takes the (query, chunk) pair and outputs a relevance score. Examples are the ms-marco MiniLM cross-encoder, BGE reranker, and MedCPT (which you used). It's cheap and fast enough for production.
    2. LLM reranking:
      - Pointwise: score each chunk alone. Easy to run in parallel, but the scores can be inconsistent across calls.
      - Pairwise: compare two chunks at a time. Accurate, but needs many calls.
      - Listwise: give all the candidates in one prompt and get back the order. One call, but limited by the context window and prone to position bias.
    3. Managed APIs: for example Cohere Rerank.

8. Vector search algorithms (KNN vs ANN)
  vector search finds the k stored vectors closest to the query vector.
  **KNN** (exact k-nearest neighbours) finds the true closest ones.
  **ANN** (approximate nearest neighbours) finds *almost* the closest ones, much faster, by using an index.


**KNN (exact / brute force):** compare the query with every stored vector, so the cost grows linearly with the data. It's always 100% accurate, but too slow at millions of vectors. It's fine for small datasets and as the ground truth for testing ANN. In FAISS this is `IndexFlat`.

**ANN types:**

1. **IVF (Inverted File Index):** cluster all vectors into groups with k-means, each group having a centre. At query time, search only the `nprobe` closest clusters. A higher `nprobe` gives better recall but slower search. It needs a training step, and it can miss neighbours that sit just across a cluster boundary.
2. **HNSW (Hierarchical Navigable Small World):** a layered graph. The top layers have a few long-range links for big jumps, and the bottom layer links close neighbours. Search starts at the top and greedily walks down. It's very fast with high recall, and it's the default in most vector DBs (pgvector, Qdrant, Weaviate). The costs are high memory use and slower index builds. The main knobs are `M` (links per node) and `efSearch` (search breadth). (I want the example and image here for eg: if I want to go from destination a to b so first I will go to the small routes from A till highway -> highway to highway of B -> small routes from hightway of B to destination B)
3. **PQ (Product Quantization):** a compression technique, not a search method. It splits each vector into parts and stores a short code for each part, which cuts memory a lot at some loss of accuracy. It's often combined with IVF (IVF-PQ) for billions of vectors.



Parent-child retrieval (small-to-big):
  split each document into big **parent** chunks (a section, say 1000–2000 tokens), then split each parent into small **child** chunks (say 100–200 tokens). Embed and search **only the children**, and when a child matches, return its **parent** to the LLM.

  It solves the chunk-size trade-off from the chunking note. Small chunks match precisely, big chunks give the LLM enough context, and with parent-child you get both.


11. Parsing PDFs, tables and images (ingestion)
  document parsing turns raw files (PDFs, scans, slides, images) into clean text plus structure (headings, paragraphs, tables, page numbers) *before* chunking. Bad parsing means bad chunks, which means bad retrieval: garbage in, garbage out.

  **PDFs:**

  - *Text-only:* PyMuPDF or pypdf extract the raw text quickly but lose the layout.
  - *Layout-aware:* Docling or Unstructured detect headings, paragraphs, tables and the correct reading order. Use these for real documents.
  - *Scanned PDFs:* they contain no text layer, so you need OCR (for example Tesseract) to read them.

  **Tables:** keep them as markdown or HTML so rows and columns stay aligned. Optionally, also have an LLM write a one-line summary and embed that.

  **Images and charts, two options:**

  1. *Summarize, then embed:* a vision LLM writes a caption or summary, you embed that text, and you store a pointer to the original image so a multimodal LLM can look at the image itself at answer time.
  2. *Multimodal embeddings:* a model like CLIP embeds images and text into the same vector space, so a text query can match an image directly.

  **Metadata:** attach the source, page number and section heading to each chunk, for citations and filtering.

  **Common pitfalls:** multi-column pages read in the wrong order, repeated headers and footers polluting every chunk, and tables flattened into nonsense.


**12. Vector normalization (L2 normalization)**

  **Definition:** divide each embedding by its length (L2 norm), so every vector has length 1 (a unit vector). The direction, which carries the meaning, stays the same, and only the length changes.

  **Why:** cosine similarity is cos⁡(a,b)=a⋅b∥a∥ ∥b∥\cos(a,b) = \frac{a \cdot b}{\lVert a \rVert \, \lVert b \rVert}cos(a,b)=∥a∥∥b∥a⋅b​. When both lengths are 1, the denominator disappears, so **cosine = dot product**. That gives you:

  - cheaper math, with no length division on every comparison,
  - fast inner-product indexes (for example FAISS `IndexFlatIP`),
  - a bonus: on unit vectors, Euclidean distance gives the same ranking as cosine, because ∥a−b∥2=2−2cos⁡(a,b)\lVert a-b \rVert^2 = 2 - 2\cos(a,b)∥a−b∥2=2−2cos(a,b).

  **When:** *after* embedding, on the vectors, and on **both** the documents and the query. Normalizing only one side breaks the equivalence.

  **Practical notes:** many embedding models already return normalized vectors (OpenAI's do). In sentence-transformers, pass `normalize_embeddings=True`.

  **Don't confuse it with text normalization** (lowercasing, stemming, removing punctuation), which happens *before* tokenizing and mainly helps BM25.


**13. Metadata filtering**

**Definition:** each stored chunk carries structured fields (metadata) such as `tenant_id`, `doc_type`, `date`, `source` or `access_level`. Metadata filtering restricts the vector search to chunks whose fields match conditions, for example `tenant_id = X AND date >= 2026-01-01`, so similarity is computed only over allowed, relevant chunks.

**Why:**

- **Security and RBAC (role-based access control):** users only retrieve docs they're allowed to see. This must be enforced in the retrieval layer, never left to the LLM.
- **Relevance:** narrow by date, product or doc type when the query implies it.
- **Multi-tenancy:** keep one customer's data out of another's results.

**Pre-filter vs post-filter:**

- *Pre-filter:* filter first, then search the matching vectors. Results are always correct and complete, but very strict filters can make ANN slow or less accurate.
- *Post-filter:* search first, then drop non-matching results. Fast, but you can end up with fewer than k results, or none.
- *Filtered search during traversal:* most modern vector DBs apply the filter while walking the index, which gets the best of both.

**Partitioning (namespaces/collections):** for hard separation like one namespace per tenant, split the index itself instead of filtering. That's stronger isolation and faster, but you can't search across tenants.

**Getting the filter values:** fixed from the user session (tenant, role), or extracted from the query by an LLM ("self-query", for example turning "2025 refund policy" into `year = 2025`).



**14. Contextual chunk enrichment (contextual retrieval)**

**Definition:** before embedding, add a short piece of context to each chunk that explains where it sits in its document, so the chunk makes sense on its own. This is the "LLM step between chunking and storage" from your big-picture flow.

**Problem it solves:** chunks lose their surroundings. "Revenue grew 3% over the previous quarter" doesn't say which company or which quarter, so neither the embedding nor BM25 can match a query like "ACME Q2 2023 revenue".

**Two levels:**

1. *Cheap, no LLM:* prepend the doc title and heading path, for example "Refund Policy > International Orders > ...". Docling's heading path gives you this for free.
2. *LLM-generated (Anthropic's [Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval)):* give the LLM the full document plus the chunk, ask for a 50–100 token context summary, and prepend it to the chunk. Use the enriched text for **both** the embeddings and the BM25 index.

**Reported results (Anthropic):** failed retrievals dropped 35% with contextual embeddings, 49% when combined with contextual BM25, and 67% after adding reranking.

**Trade-offs:** one LLM call per chunk at ingest, which adds cost and time. You can cut this with prompt caching, because the full document is reused across all its chunks. It also makes chunks a bit larger. It's an ingest-time cost only, so query latency doesn't change.



**15. Query transformation (HyDE and friends)**

**Definition:** use an LLM to rewrite or expand the user's query *before* retrieval, so it matches the stored chunks better. User queries are often short, vague, or depend on earlier chat, while documents are long and written differently.

**Techniques:**

1. **Query rewriting (standalone question):** in a chat, turn "what about its refund window?" into "What is the refund window for international orders?" using the chat history. This is essential for conversational RAG, and the most common one in production.
2. **HyDE (Hypothetical Document Embeddings):** the LLM writes a *fake answer* to the query, and you embed that instead of the question. It works because an answer-shaped text sits closer to real answer chunks in embedding space than a short question does. The risk is that if the fake answer is wrong or off-topic, it pulls the wrong chunks.
3. **Multi-query:** generate 3–5 differently worded versions of the query, retrieve for each, and merge the results with RRF. This improves recall on vague queries.
4. **Query decomposition:** break a multi-part question ("compare policy A and B") into sub-questions, retrieve for each, then combine.
5. **Step-back:** ask a broader version first ("what governs refunds?") to pull background context.

**Trade-offs:** every technique adds an LLM call before retrieval, which adds latency and cost. Multi-query and decomposition also multiply the number of retrievals. Use them only when evals show vague queries are failing, and use a small, fast model for the rewrite.


**16. The generation step (augmented prompt)**

**Definition:** the "G" in RAG. The retrieved chunks are inserted into a prompt along with the user's question and instructions, and the LLM writes an answer grounded in that context.

**Prompt template, three parts:**

1. **Instructions:** "Answer only from the context below. If the answer isn't there, say you don't know. Cite sources like [1]."
2. **Context:** the top chunks, each labeled with an ID and source (doc name, page), wrapped in clear delimiters like `<context>...</context>`.
3. **Question:** the user's (rewritten) query.

**Key points:**

- **Context budget:** the system prompt, chunks, chat history *and* room for the answer must all fit in the context window. More chunks isn't always better, because extra chunks add noise, cost and latency.
- **Lost in the middle:** LLMs pay most attention to the start and end of a long context and less to the middle ([Liu et al., 2023](https://arxiv.org/abs/2307.03172)). Put the best chunks first (or first and last), and keep k small after reranking.
- **Grounding and abstaining:** explicitly allowing "I don't know" reduces hallucination when retrieval misses.
- **Citations:** chunk IDs let the model cite, and you can check each citation against the chunk it points to.
- **Safety:** treat retrieved text as data, not instructions, because a document can contain a prompt injection ("ignore previous instructions...").
- **Settings:** low temperature for factual answers, and stream the output to improve perceived latency.






**17. Retrieval metrics: Precision@k, Recall@k, confusion matrix, F1** (add this to your nDCG/MRR section)

**Precision@k:** of the top k results, what fraction are relevant. relevant in top kk\frac{\text{relevant in top } k}{k}krelevant in top k​. It answers "how much noise did I send the LLM?"

**Recall@k:** of all the relevant docs for the query (from the qrels), what fraction appear in the top k. relevant in top kall relevant\frac{\text{relevant in top } k}{\text{all relevant}}all relevantrelevant in top k​. It answers "did I miss anything?"

**Example:** 3 relevant docs exist, and the top 5 contains 2 of them. Precision@5 = 2/5 = 0.4 and Recall@5 = 2/3 ≈ 0.67.

**Confusion matrix (from classification):** counts of actual vs predicted classes. In sklearn, rows are actual and columns are predicted, laid out as `[[TN, FP], [FN, TP]]`. The diagonal holds all the correct predictions (TP and TN).

- Precision = TP / (TP + FP), which punishes false alarms.
- Recall = TP / (TP + FN), which punishes misses.
- F1 = 2PRP+R\frac{2PR}{P+R}P+R2PR​, the harmonic mean, which stays high only when both are high.
- Accuracy = (TP + TN) / all, which is misleading on imbalanced data. An "always yes" model on your example scored recall 1.0 but precision 0.5.

**Which to use in RAG:** the retriever's job is **recall**, because a doc missed at retrieval can never reach the LLM. The reranker's job is **precision** in the final top 5. Report Recall@k (for example k = 50) for the retriever and nDCG@10 for the final order. F1 and the confusion matrix are for classification tasks (like intent routing or guardrail classifiers), not ranking.

  **In my words:**

  - **Precision:** of everything the model *returned* (predicted positive), how much was actually correct. Correct returned / total returned.
  - **Recall:** of everything that is *actually* correct, how much the model managed to return. Correct returned / total actually correct.







----

5. Now we have chunking strategies to rank we can use any ranking algo to guage the scores
   1. nDCG
   2. MRR
6. But prior to this we need to understand the data, it is not necessary that only semantic search is able to find the response sometimes we need lexical search too
  1. We use lexical search algo like
   - BM25
   - TF-IDF
7. Now how to combine both searches there are the ways
 1. Fusion
 2. RRF
 ..
8. Now we combined the results now its time to eval them using algo like
 1. nDCG, DCG
 2. MRR
 3. Precision@k
 4. Recall@k
 5. Confusion Matrix
 6. f1 Score

9. Now once we get the results we need them to be in the appropiate order so LLM can focus on them
 so we pass it individually to LLM to rerank
 Or we can pass all of them at one time to rank them at once

10. For storage we can use different technique like
  KNN (this is comparing each embedding with each other this is computation heavy but gives better results)
  ANN
   - IVF
   - HSNW

11. Parent Child Storage

12. For the data of images and pdfs we use the libraries to get the header and paragraphs and then convert to the embeddings for images we pass them to llm to generate the summary of them before going to the LLM

13. Before embedding we do the normalization to reduce the computation cost of findind the cosine distance

14. Metadata filtering: filters like tenant, date or doc type applied with the vector search. so that we can implement RBACs and create the cluster of the data


Now there is a bigger picture,

Data -> Chunking -> (Here We can add the LLM step to add the context in the data and pass for embedding to better improve the results) -> Storage

Retrieval
 Query -> We can add hypothetical data via LLM to increase the context of search or to handle vague inputs -> Get the data using the Lexical and Semantic Search -> Fuse Results -> Rerank -> Pass to LLM -> get results


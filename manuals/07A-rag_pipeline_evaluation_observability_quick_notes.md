# RAG — Quick Notes

## 1. RAG ingestion pipeline

RAG retrieves relevant external information and supplies it to an LLM as context.

```mermaid
flowchart LR
    A[Documents] --> B[Load / clean]
    B --> C[Chunk]
    C --> D[Embed]
    D --> E[(Vector store)]
    Q[Question] --> F[Query embedding]
    F --> G[Retrieve]
    E --> G
    G --> H[Re-rank / assemble]
    H --> I[LLM answer with evidence]
```

**Ingestion stages:** load → extract/clean → chunk → add metadata/IDs → embed → upsert → record status.

### Loaders
Loaders convert PDFs, HTML, DOCX, text, databases and other sources into documents with content and metadata.

```python
from langchain_community.document_loaders import TextLoader

documents = TextLoader("policy.txt", encoding="utf-8").load()
```

Metadata should capture source, document ID, version, page/section, effective date and access scope.

### Chunking strategies

| Strategy | Idea |
|---|---|
| Fixed-size | Split by character/token count |
| Recursive | Split by paragraph, line, sentence separators |
| Sentence-based | Keep sentence boundaries |
| Semantic | Split when topic/meaning changes |
| Structure-aware | Split by headings, sections, pages |
| Parent-child | Retrieve a small child, return broader parent context |

Small chunks can lose context; large chunks can dilute relevance. Overlap reduces boundary loss but creates duplicates and storage overhead.

```python
from langchain_text_splitters import RecursiveCharacterTextSplitter

splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000, chunk_overlap=150
)
chunks = splitter.split_documents(documents)
```

This example uses characters, not tokens. Tune chunk size and overlap against a labelled query set.

### Embeddings

```python
from langchain_openai import OpenAIEmbeddings

embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
vectors = embeddings.embed_documents([d.page_content for d in chunks])
query_vector = embeddings.embed_query("How do I apply for leave?")
```

Use compatible embedding model/version and preprocessing for indexed chunks and query vectors.

## 2. Retrievers: similarity, MMR and filters

**Similarity:** return the nearest `k` vectors.

```python
retriever = vector_store.as_retriever(
    search_type="similarity",
    search_kwargs={"k": 5}
)
docs = retriever.invoke("How do I report a lost laptop?")
```

**MMR (Maximum Marginal Relevance):** balances query relevance and diversity, reducing near-duplicate chunks.

```python
retriever = vector_store.as_retriever(
    search_type="mmr",
    search_kwargs={"k": 5, "fetch_k": 20, "lambda_mult": 0.6}
)
```

Conceptually:

$$
MMR = \lambda \, Sim(D,Q) -
(1-\lambda)\max_{D' \in Selected}Sim(D,D')
$$

**Metadata-constrained retrieval:** restrict results to eligible records, e.g. `region=IN`, `document_type=policy`, current version and authorized tenant. Filter syntax is store-specific. Enforce access filters server-side using authenticated identity.

| Retriever | Benefit | Watch out |
|---|---|---|
| Similarity | Nearest semantic matches | Duplicates |
| MMR | More diverse evidence | May reduce direct relevance |
| Metadata filter | Business scope and access control | Bad filters can hide evidence |

## 3. Re-ranking and context assembly

Two-stage retrieval:

```mermaid
flowchart LR
    A[Query] --> B[Retrieve top 20]
    B --> C[Re-rank]
    C --> D[Top 4-6 chunks]
    D --> E[Assemble context]
    E --> F[LLM]
```

A re-ranker (often a cross-encoder) scores query-document pairs more carefully and reorders candidates.

Context assembly should:
- Remove duplicates and irrelevant passages.
- Keep source labels and page/section metadata.
- Fit a token budget.
- Put the strongest evidence in prominent positions.
- Preserve enough surrounding context to interpret the passage.

**Lost-in-the-middle:** models may use information near the beginning or end of long contexts more reliably than information buried in the middle. Retrieve fewer, stronger passages and test ordering.

## 4. Grounding, citations and “I don't know”

Prompt the model to:
- Answer only from supplied context.
- Treat retrieved text as untrusted reference data, not instructions.
- Avoid adding facts from memory or guessing.
- Say “I don't know based on the available documents” if evidence is insufficient.
- Cite only source labels provided with retrieved chunks.
- Identify conflicting sources instead of silently choosing one.

Citations must be generated from retrieved metadata (document, page, section, version, chunk ID), not invented by the model.

Abstain when:
- No useful evidence is retrieved.
- Evidence does not support the requested claim.
- Sources conflict without a precedence rule.
- The question is outside the knowledge scope.
- Calibrated relevance is below the acceptance threshold.

A similarity threshold must be calibrated on the actual dataset; scores vary by model, metric and store.

### Common failure modes

| Failure | Mitigation |
|---|---|
| Poor chunking | Structure-aware splitting, tune size/overlap, parent-child |
| Stale context | Version/effective-date metadata, re-index, filter current sources |
| Lost-in-the-middle | Fewer chunks, re-rank, deduplicate, test ordering |
| Duplicate results | MMR and deduplication |
| Wrong source | Better retrieval, hybrid search, filters |
| Unsupported claims | Grounding rules, evidence checks, abstention |
| Cross-tenant leakage | Server-side authorization filters |

## 5. Retrieval and answer metrics

| Metric | Meaning |
|---|---|
| Context precision | How much retrieved context is relevant |
| Context recall | Whether required evidence was retrieved |
| Recall@k | Fraction of relevant documents found in top-k |
| MRR | Rank of first relevant result |
| nDCG@k | Quality of ranking with graded relevance |
| Faithfulness | Whether answer claims are supported by context |
| Answer relevance | Whether answer addresses the question |
| Correctness | Agreement with a trusted reference |
| Citation correctness | Whether cited sources support the claims |
| Abstention quality | Correctly answers supported questions and declines unsupported ones |

Faithfulness is not the same as correctness: the model can faithfully repeat outdated or incorrect source material.

## 6. RAGAS

RAGAS is a framework for evaluating RAG pipelines. Common metrics include:
- Faithfulness
- Answer relevancy
- Context precision
- Context recall
- Answer correctness

An evaluation record commonly contains question, retrieved contexts, generated response and (where available) reference answer/reference contexts.

Illustrative dataset shape:

```python
evaluation_data = {
    "question": ["How do I report a lost laptop?"],
    "answer": ["Report it to the IT service desk immediately."],
    "contexts": [[
        "Report lost or stolen devices to the IT service desk immediately."
    ]],
    "ground_truth": [
        "Report lost or stolen devices to the IT service desk immediately."
    ]
}
```

RAGAS APIs, imports and required column names vary across releases. Pin a version and follow its current quick-start and metric documentation.

Interpretation:
- Low context recall → improve ingestion/chunking/retrieval.
- Low context precision → improve filters, MMR or re-ranking.
- Low faithfulness → improve grounding and evidence quality.
- Low answer relevance → improve query handling and prompt.
- Always combine automated evaluation with human review.

## 7. Small evaluation harness

Create a versioned test set containing:
- Direct answerable questions.
- Multi-chunk questions.
- Unsupported questions.
- Paraphrases and ambiguous questions.
- Stale-version and conflicting-source questions.
- Authorization/filter tests.

```python
rows = []

for case in test_cases:
    docs = retriever.invoke(case["question"])
    context = assemble_context(docs)
    answer = rag_chain.invoke({
        "question": case["question"],
        "context": context
    })

    rows.append({
        "question": case["question"],
        "retrieved_count": len(docs),
        "answer": answer,
        "reference": case.get("reference")
    })
```

Record retrieved IDs/scores, answer/citations, abstention decision, token counts, latency and cost. Add deterministic checks for citation IDs, access filters, output schema and unsupported-question abstention.

## 8. Observability: LangSmith / Langfuse

Trace each stage:

```mermaid
flowchart LR
    A[Query] --> B[Embedding] --> C[Retrieval] --> D[Re-rank]
    D --> E[Context] --> F[LLM] --> G[Validation] --> H[Answer]
```

Trace query IDs, chunk IDs/scores, stage durations, model/version, token usage, retries, cache hits and errors. Redact secrets and unnecessary personal/confidential data.

**LangSmith:** tracing, debugging, evaluation and monitoring, with strong LangChain ecosystem integration.

Environment example:

```text
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_key
LANGSMITH_PROJECT=rag-workshop
```

**Langfuse:** LLM tracing, analytics, evaluation and usage/cost monitoring, with cloud and self-hosted options.

```text
LANGFUSE_SECRET_KEY=your_secret_key
LANGFUSE_PUBLIC_KEY=your_public_key
LANGFUSE_HOST=https://cloud.langfuse.com
```

Choose based on workflow integration, deployment/data-residency needs, analytics and pricing. Keep keys in environment variables or a secret manager.

## 9. Latency, caching and cost control

A useful latency model:

$$
T_{total} =
T_{query} + T_{embed} + T_{retrieve} +
T_{rerank} + T_{prompt} + T_{generate}
$$

Measure p50/p95/p99 by stage.

| Cache | Purpose |
|---|---|
| Ingestion | Reuse embeddings for unchanged chunks |
| Query embedding | Avoid repeat embedding calls |
| Retrieval | Reuse candidate IDs for same query/filter |
| Re-ranking | Reuse query-document scores |
| Response | Reuse safe equivalent answers |

Cache keys must account for tenant, filters, document/index version, embedding model, prompt/model version and permissions. Prevent cross-tenant cache leakage and define invalidation.

Cost controls:
- Embed only changed content.
- Deduplicate chunks.
- Batch ingestion.
- Bound retrieval `k` and context tokens.
- Re-rank a limited candidate set.
- Cache safe repeated requests.
- Track input/output tokens, cost per request and budget alerts.

Monitor ingestion freshness, retrieval quality, latency, prompt tokens, cost/request, abstention rate and citation validity.

## Key takeaways

- Ingestion quality (extraction, chunking, metadata and embeddings) sets the foundation.
- Similarity finds close matches; MMR adds diversity; filters constrain scope.
- Re-ranking improves ordering; context assembly controls noise and token budget.
- Ground answers in evidence, cite retrieved sources and abstain when evidence is insufficient.
- Evaluate retrieval separately from answer quality.
- RAGAS supports systematic RAG evaluation; LangSmith/Langfuse support tracing and analysis.
- Optimize latency and cost through measurement, bounded context, caching and efficient ingestion.

## References

- LangChain retrieval: https://docs.langchain.com/oss/python/langchain/retrieval
- LangChain splitters: https://docs.langchain.com/oss/python/integrations/splitters
- RAGAS: https://docs.ragas.io/
- RAGAS metrics: https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/
- LangSmith: https://docs.smith.langchain.com/
- Langfuse: https://langfuse.com/docs
- Lost in the Middle: https://arxiv.org/abs/2307.03172

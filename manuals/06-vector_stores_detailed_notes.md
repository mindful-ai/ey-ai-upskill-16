# Vector Stores: Concepts, ANN Indexing, Chroma, Qdrant and Store Selection

## Learning objectives

By the end of this module, learners should be able to:

1. Explain the role of a vector store in a semantic-search or RAG system.
2. Describe collections, vectors, IDs and metadata.
3. Explain approximate nearest-neighbour (ANN) search and the intuition behind HNSW.
4. Choose distance metrics and apply metadata filters.
5. Build a persistent local vector store using Chroma.
6. Run Qdrant as a self-hosted service using Docker.
7. Select a vector store based on footprint, scale, filtering, operations and cost.

> **Version note:** Vector database APIs and configuration defaults evolve. The examples use current Python client patterns as a practical starting point. Check the documentation for your installed Chroma and Qdrant versions before production deployment.

---

## 1. Vector store concepts

### What is a vector store?

A vector store manages embedding vectors and supports similarity search. It typically stores each vector together with an ID and optional metadata, and may also retain the original text or a document reference.

In a RAG application, the typical flow is:

1. Split source documents into chunks.
2. Generate an embedding for each chunk.
3. Store each embedding with an ID, text and metadata.
4. Embed the user's query.
5. Search for similar vectors.
6. Return the matching chunks to the language model as context.

```mermaid
flowchart LR
    A[Documents] --> B[Chunking]
    B --> C[Embedding model]
    C --> D[Vector store]
    Q[User query] --> E[Query embedding]
    E --> F[Similarity search]
    D --> F
    F --> G[Relevant chunks]
    G --> H[LLM response]
```

A vector store is not the embedding model. The embedding model converts text or other content into vectors; the vector store persists and searches those vectors.

### Core data elements

| Element | Meaning | Example |
|---|---|---|
| Collection | Logical grouping of related records | `banking_faq` |
| Vector | Numeric embedding representing content | `[0.12, -0.08, ...]` |
| ID | Unique identifier for a stored record | `faq_00042` |
| Metadata | Structured attributes used for filtering and context | `{"department":"cards","region":"IN"}` |
| Document/payload | Original text or associated content | `"To block a lost card..."` |

### Example record

```json
{
  "id": "faq_00042",
  "vector": [0.12, -0.08, 0.31, 0.04],
  "document": "To block a lost debit card, use the official bank app...",
  "metadata": {
    "category": "debit_card",
    "region": "IN",
    "language": "en",
    "source": "approved_faq_v3"
  }
}
```

The vector above is illustrative and deliberately short. Real embeddings usually contain hundreds or thousands of dimensions.

### Why IDs and metadata matter

- **IDs** support deterministic updates, deletion, deduplication and traceability.
- **Metadata** enables filtering, access partitioning, source tracking and business context.
- **Documents/payloads** let the application return useful text instead of only vector IDs.

Use stable IDs where possible. For example, derive an ID from a source document identifier and chunk number, or use a deterministic hash. This makes re-indexing and upserting easier.

### Collection design

A collection usually groups vectors with compatible embedding dimensions and distance configuration. A useful collection boundary might be a corpus, tenant, environment or application domain.

Do not create a collection for every tiny category without a reason. Too many collections increase administration overhead; one huge collection may make lifecycle, access and operational boundaries harder to manage.

---

## 2. Indexing and approximate nearest-neighbour search

### Exact nearest-neighbour search

Suppose a collection contains one million vectors. Exact search compares the query vector with every stored vector and ranks all candidates by distance.

This is conceptually simple, but becomes expensive as the number of vectors grows.

If there are `N` vectors and each has `d` dimensions, a brute-force query has work roughly proportional to:

$$
O(N \times d)
$$

This is a simplified intuition; actual performance also depends on hardware, batching, memory layout and implementation.

### Approximate nearest-neighbour (ANN)

ANN indexes trade a small amount of recall for much faster search. Rather than comparing the query with every vector, the index organizes vectors so it can visit a promising subset.

Important terms:

| Term | Meaning |
|---|---|
| Recall@k | Fraction of true top-k neighbours found by the approximate search |
| Latency | Time taken to complete a query |
| Throughput | Number of queries handled per unit time |
| Build time | Time required to construct or update the index |
| Memory footprint | RAM consumed by vectors and index structures |

There is a practical trade-off: higher recall can require more search work and therefore more latency.

### HNSW intuition

HNSW means **Hierarchical Navigable Small World**. It builds a multi-layer graph over vectors.

- Higher layers contain fewer, longer-range connections.
- Lower layers contain more local connections.
- Search starts in a sparse upper layer and moves toward promising neighbours.
- It descends through layers, refining the candidate location.
- At the bottom layer, it explores nearby candidates to produce the final result.

```mermaid
flowchart TD
    Q[Query vector] --> L2[Upper sparse graph: large jumps]
    L2 --> L1[Middle graph: refine region]
    L1 --> L0[Bottom dense graph: local neighbours]
    L0 --> R[Top-k approximate results]
```

Think of navigating a city:
- The upper layer is the highway network.
- The middle layer is the main roads.
- The bottom layer is the local street network.

The index uses long-range links to get close quickly, then local links to refine the answer.

### HNSW tuning intuition

| Parameter | General role | Typical trade-off |
|---|---|---|
| `M` | Approximate number of graph connections per element | Higher values can improve connectivity/recall but consume more memory and build time |
| `ef_construct` | Candidate list size during index construction | Higher values can improve graph quality but increase indexing time |
| `ef_search` | Search candidate breadth at query time | Higher values can improve recall but increase query latency |

Exact names, limits and defaults depend on the vector database and version. Tune using your actual data and query distribution rather than blindly copying defaults.

### Measure, do not guess

Build a representative evaluation set with known relevant documents. Compare ANN results against exact nearest-neighbour results or human-labelled relevance judgments.

Track:
- Recall@k or another retrieval-quality metric.
- p50 and p95 query latency.
- Index build/update time.
- RAM and disk usage.
- Throughput under realistic concurrency.

---

## 3. Distance metrics and metadata filtering

### Similarity and distance

A vector store ranks candidates using a configured metric. Common choices include cosine similarity/distance, dot product and Euclidean (L2) distance.

#### Cosine similarity

Cosine similarity measures the angle between vectors:

$$
\operatorname{cosine}(A,B) =
\frac{A \cdot B}{\|A\|\|B\|}
$$

It focuses on direction rather than magnitude. Higher cosine similarity generally means greater directional similarity.

Cosine distance is often defined as:

$$
d_{\text{cosine}} = 1 - \operatorname{cosine}(A,B)
$$

#### Dot product

$$
A \cdot B = \sum_{i=1}^{d} A_i B_i
$$

Dot product is sensitive to both direction and vector magnitude unless the vectors are normalized. For unit-normalized vectors, dot product equals cosine similarity.

#### Euclidean distance

$$
d_{L2}(A,B) = \sqrt{\sum_{i=1}^{d}(A_i-B_i)^2}
$$

This measures straight-line distance between points in vector space.

### Choosing a metric

| Metric | Useful intuition | Important consideration |
|---|---|---|
| Cosine | Compare direction/semantic orientation | Common for text embeddings |
| Dot product | Compare aligned direction and magnitude | Check embedding model's normalization/training assumptions |
| Euclidean (L2) | Geometric distance | Scale and normalization affect results |

Follow the embedding model's recommended similarity function. Do not assume every embedding model is optimized for cosine similarity.

### Metadata filtering

Similarity alone may return a semantically relevant record from the wrong business context. Metadata filters narrow the eligible records.

Example: a user asks about debit-card blocking. Search only approved English-language India FAQ entries.

```python
where = {
    "category": "debit_card",
    "region": "IN",
    "language": "en"
}
```

Conceptual query:

```mermaid
flowchart TD
    A[User query] --> B[Embedding]
    B --> C[Vector similarity search]
    F[Metadata filter: region, category, access] --> C
    C --> D[Filtered top-k matches]
```

Filtering can be applied before or during candidate selection depending on the database's query engine and index design. Some systems also support payload/metadata indexes to make filtering efficient.

### Filter design considerations

- Use consistent types: `region` should not be `"IN"` in one record and an integer in another.
- Keep frequently filtered fields indexed where supported.
- Apply tenant and authorization filters on the server side; do not trust client-provided tenant IDs.
- Avoid putting sensitive data into metadata unless there is a clear need and appropriate controls.
- Test filter selectivity. A very restrictive filter may leave too few candidates.
- Verify how the database combines filtering with ANN search, especially for highly selective filters.

---

## 4. Chroma for embedded and rapid prototyping

### What is Chroma?

Chroma is an open-source vector database commonly used for local development, embedded workflows and rapid RAG prototyping. Its Python client provides collections and operations to add, query, update and delete records.

For a simple local prototype, Chroma can persist data to a directory on disk. This is convenient for notebooks and small applications without operating a separate database service.

### Install

```bash
pip install -U chromadb
```

### Create a persistent collection

```python
import chromadb

client = chromadb.PersistentClient(path="./chroma_data")

collection = client.get_or_create_collection(
    name="banking_faq",
    metadata={"description": "Approved general banking FAQs"}
)
```

`PersistentClient` stores Chroma data locally at the configured path. Keep this directory on durable storage and include it in backup planning if the data matters.

### Add records

Chroma can use a configured embedding function or accept embeddings generated by your application. This example uses application-provided embeddings so the embedding model remains explicit.

```python
ids = ["faq_001", "faq_002"]
documents = [
    "To block a lost debit card, use the official banking app or customer-care channel.",
    "You can download account statements from internet banking."
]
metadatas = [
    {"category": "debit_card", "region": "IN"},
    {"category": "statement", "region": "IN"}
]

# Replace with vectors generated by your chosen embedding model.
embeddings = [
    [0.10, 0.20, 0.30, 0.40],
    [0.15, 0.18, 0.28, 0.35]
]

collection.upsert(
    ids=ids,
    documents=documents,
    metadatas=metadatas,
    embeddings=embeddings
)
```

The example vectors are placeholders and must be replaced by real embeddings of the correct dimension before semantic search.

### Query the collection

```python
query_embedding = [0.11, 0.19, 0.29, 0.39]  # illustrative only

results = collection.query(
    query_embeddings=[query_embedding],
    n_results=2,
    where={"region": "IN"}
)

print(results["ids"])
print(results["documents"])
print(results["metadatas"])
```

### Persistence basics

```python
# In a later process or notebook session:
client = chromadb.PersistentClient(path="./chroma_data")
collection = client.get_collection("banking_faq")

print(collection.count())
```

Important practices:
- Reopen the same persistence path to access the same local data.
- Use stable IDs and `upsert` for repeatable indexing.
- Keep the embedding model and dimension consistent within a collection.
- Back up the persistence directory using a database-aware procedure appropriate to the deployment.
- Do not assume a local persistence directory is automatically a highly available production database.

### Chroma strengths and limitations

| Strengths | Considerations |
|---|---|
| Simple Python developer experience | Operational topology differs by deployment mode |
| Convenient local persistence | Local disk path needs backup and lifecycle management |
| Good for prototypes and small/medium experiments | Benchmark before large-scale or highly concurrent production use |
| Easy to integrate in RAG notebooks | Multi-user security, availability and operations need deliberate design |

---

## 5. Qdrant for self-hosted production deployment

### What is Qdrant?

Qdrant is an open-source vector search engine designed for similarity search with payload filtering. It can be run as a service and accessed over an API or client library.

A self-hosted deployment separates the vector database service from the application process. This is useful when multiple applications or workers need to access a shared collection.

### Run Qdrant with Docker

For a local demonstration:

```bash
docker pull qdrant/qdrant
docker run -p 6333:6333 -p 6334:6334 \
  -v "$(pwd)/qdrant_storage:/qdrant/storage" \
  qdrant/qdrant
```

- `6333`: HTTP API and dashboard endpoints.
- `6334`: gRPC endpoint.
- The mounted directory stores database data beyond the container lifecycle.

On Windows PowerShell, use a PowerShell-compatible volume path, for example:

```powershell
docker run -p 6333:6333 -p 6334:6334 `
  -v "${PWD}\qdrant_storage:/qdrant/storage" `
  qdrant/qdrant
```

Open the local dashboard at `http://localhost:6333/dashboard` if available in the running image/version.

> This is a local development command, not a hardened production deployment. Production needs authentication, network isolation, TLS where appropriate, persistent storage, backups, monitoring, resource limits and a tested upgrade/recovery plan. Do not expose an unauthenticated database endpoint to the public internet.

### Install the Python client

```bash
pip install -U qdrant-client
```

### Create a collection and upsert points

```python
from qdrant_client import QdrantClient, models

client = QdrantClient(url="http://localhost:6333")

client.create_collection(
    collection_name="banking_faq",
    vectors_config=models.VectorParams(
        size=4,  # illustrative dimension; use your real embedding dimension
        distance=models.Distance.COSINE
    )
)

client.upsert(
    collection_name="banking_faq",
    points=[
        models.PointStruct(
            id="faq_001",
            vector=[0.10, 0.20, 0.30, 0.40],
            payload={
                "text": "To block a lost debit card, use the official bank app.",
                "category": "debit_card",
                "region": "IN"
            }
        ),
        models.PointStruct(
            id="faq_002",
            vector=[0.15, 0.18, 0.28, 0.35],
            payload={
                "text": "Download statements from internet banking.",
                "category": "statement",
                "region": "IN"
            }
        )
    ]
)
```

The four-dimensional vectors are placeholders to keep the example readable. Replace them with vectors from the same embedding model and use the correct dimension.

### Search with a metadata filter

```python
query_vector = [0.11, 0.19, 0.29, 0.39]  # illustrative only

hits = client.query_points(
    collection_name="banking_faq",
    query=query_vector,
    query_filter=models.Filter(
        must=[
            models.FieldCondition(
                key="region",
                match=models.MatchValue(value="IN")
            )
        ]
    ),
    limit=3,
    with_payload=True
).points

for hit in hits:
    print(hit.id, hit.score, hit.payload)
```

Qdrant's API evolves; older client examples may use a `search` method, while current examples use `query_points`. Use the method supported by the installed client version.

### Payload indexes

If you frequently filter on payload fields, create payload indexes for those fields. This helps the query engine optimize filtered search.

```python
client.create_payload_index(
    collection_name="banking_faq",
    field_name="region",
    field_schema=models.PayloadSchemaType.KEYWORD
)
```

Choose payload index types based on the field's actual data type and filter operations. Indexing every field can increase memory and storage overhead; index fields used by real query patterns.

### Production checklist for Qdrant

- **Persistence:** use durable volumes or managed persistent storage.
- **Security:** configure API keys/authentication, network controls and TLS as appropriate.
- **Backups:** define snapshots, retention and restore drills.
- **Capacity:** monitor RAM, disk, CPU, collection size and index growth.
- **Performance:** benchmark query latency and throughput at expected concurrency.
- **Filtering:** create payload indexes for common filters and test selective queries.
- **Availability:** plan replicas, sharding or cluster topology only when workload and operational capability justify them.
- **Operations:** pin versions, monitor logs/metrics, test upgrades and document recovery.
- **Application resilience:** use timeouts, retries with backoff and connection pooling.

---

## 6. Choosing a vector store

There is no universally best vector database. Choose based on the application workload, operational constraints and the team’s ability to run the system.

### Decision dimensions

| Dimension | Questions to ask |
|---|---|
| Footprint | Can it run in-process or does it need a separate service? How much RAM/disk does it consume? |
| Scale | How many vectors today and in the next 12–24 months? What is the update rate? |
| Filtering | Are filters simple, highly selective, multi-field or tenant-specific? |
| Latency | What p95/p99 latency is required? |
| Throughput | How many concurrent queries and writes are expected? |
| Operations | Who handles upgrades, backups, monitoring, recovery and security? |
| Cost | What are infrastructure, storage, engineering and on-call costs? |
| Portability | Can the application change stores without rewriting retrieval logic? |

### Chroma versus Qdrant

| Consideration | Chroma | Qdrant |
|---|---|---|
| Common starting point | Local development, embedded use, prototypes | Shared vector service, self-hosted deployments |
| Developer workflow | Simple Python collection API | Client/server API and richer service configuration |
| Persistence | Local persistent client or supported server deployment | Service storage path/volume |
| Filtering | Metadata filters | Payload filters and payload indexes |
| Deployment | Embedded/local or server mode depending on setup | Docker/container or other service deployment |
| Operations | Lightweight for local use; production mode still needs design | More explicit service operations and production controls |
| Best fit | Fast experimentation and compact applications | Applications needing a dedicated, shared vector-search service |

These are common usage patterns, not hard limits. Benchmark both against the same corpus, embeddings, filters and concurrency before deciding.

### Practical selection guide

```mermaid
flowchart TD
    A[Choose a vector store] --> B{Local prototype or notebook?}
    B -- Yes --> C[Start with Chroma]
    B -- No --> D{Need a shared self-hosted service?}
    D -- Yes --> E[Evaluate Qdrant]
    D -- No --> F[Compare embedded and managed options]
    C --> G[Benchmark quality, latency and resource use]
    E --> G
    F --> G
    G --> H[Select based on workload and operating cost]
```

### Total cost of ownership

Do not compare only software licensing or per-GB storage. Consider:

$$
TCO = Infrastructure + Storage + Operations + Engineering + Recovery
$$

For self-hosting, operational effort can exceed the cost of the database process itself. Include backup storage, monitoring, upgrades, incident response, security reviews and staff time.

### Recommended evaluation exercise

Create one representative dataset and run the same experiment against Chroma and Qdrant:

1. Generate embeddings once using the same embedding model.
2. Index the same IDs, vectors, text and metadata.
3. Run the same query set.
4. Apply identical metadata filters.
5. Compare Recall@k, p50/p95 latency, throughput, indexing time, RAM and disk.
6. Record operational steps required for persistence, backup and restore.

Do not compare results from different embedding models or different chunking strategies; that confounds the database comparison.

---

## 7. Hands-on exercises

### Exercise 1 — Understand the record
Create five FAQ records with unique IDs, embeddings, text and metadata. Explain which fields support retrieval, filtering and traceability.

### Exercise 2 — Chroma persistence
Create a persistent Chroma collection, upsert records, close/restart the Python process, reopen the collection and verify its count.

### Exercise 3 — Metadata filtering
Query the collection with and without a `region` or `category` filter. Observe how the candidate set changes.

### Exercise 4 — Qdrant with Docker
Run Qdrant in Docker with a mounted storage directory. Create a collection, upsert points and query them from Python.

### Exercise 5 — ANN tuning
Use a representative dataset to vary HNSW search settings where exposed by the chosen store. Measure recall and latency.

### Exercise 6 — Store selection
Write a one-page recommendation for a hypothetical enterprise RAG service. Include expected corpus size, update rate, filters, latency target, availability, staffing and estimated operating footprint.

---

## 8. Key takeaways

- A vector store manages embeddings and retrieves similar records.
- Collections group vectors; IDs identify records; metadata enables filtering and traceability.
- ANN indexes trade exactness for speed.
- HNSW uses a multi-layer graph to navigate toward likely neighbours.
- Select distance metrics based on the embedding model's training and normalization assumptions.
- Metadata filtering is essential for business context and access boundaries.
- Chroma is convenient for local development and rapid prototyping.
- Qdrant provides a dedicated vector-search service that can be self-hosted with Docker.
- Production readiness depends on security, backups, monitoring, capacity and recovery—not merely a successful Docker run.
- Choose based on measured retrieval quality, latency, filtering behavior, footprint and total operating cost.

## References

- Chroma documentation: https://docs.trychroma.com/
- Chroma clients and persistence: https://docs.trychroma.com/docs/run-chroma/clients
- Qdrant documentation: https://qdrant.tech/documentation/
- Qdrant Docker quick start: https://qdrant.tech/documentation/quickstart/
- Qdrant indexing: https://qdrant.tech/documentation/manage-data/indexing/
- Qdrant filtering: https://qdrant.tech/documentation/concepts/filtering/
- HNSW paper: https://arxiv.org/abs/1603.09320

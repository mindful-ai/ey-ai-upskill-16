# Vector Stores — Quick Notes

## 1. Vector store concepts

A vector store persists embeddings and supports similarity search. In a RAG system:

1. Split documents into chunks.
2. Generate an embedding for each chunk.
3. Store vectors with IDs, text and metadata.
4. Embed the user query.
5. Retrieve similar chunks.
6. Send relevant context to the LLM.

| Element | Meaning |
|---|---|
| Collection | Logical group of vectors, e.g. `banking_faq` |
| Vector | Numeric embedding |
| ID | Unique record identifier |
| Metadata | Filterable attributes such as category, region, source |
| Document/payload | Original text or associated content |

```mermaid
flowchart LR
    A[Chunks] --> B[Embedding model] --> C[Vector store]
    Q[User query] --> D[Query embedding] --> E[Similarity search]
    C --> E
    E --> F[Relevant chunks] --> G[LLM]
```

The embedding model creates vectors; the vector store stores and searches them. Use stable IDs for repeatable updates and deletion.

## 2. Indexing and ANN intuition (HNSW)

**Exact nearest-neighbour search** compares the query against every stored vector. Its simplified work is proportional to:

$$
O(N \times d)
$$

where `N` is the number of vectors and `d` is the vector dimension.

**Approximate nearest-neighbour (ANN)** uses an index to search a promising subset, trading some recall for lower latency.

**HNSW = Hierarchical Navigable Small World.** It organizes vectors into graph layers:

- Upper sparse layers: long-range navigation.
- Lower dense layers: local refinement.
- Search moves from upper to lower layers and returns approximate top-k neighbours.

```mermaid
flowchart TD
    A[Query] --> B[Upper graph: large jumps]
    B --> C[Middle graph: refine]
    C --> D[Lower graph: local neighbours]
    D --> E[Top-k results]
```

| Parameter | Intuition | Trade-off |
|---|---|---|
| `M` | Graph connections per element | More memory; potentially better connectivity |
| `ef_construct` | Candidate breadth during index construction | Better graph quality may take longer to build |
| `ef_search` | Candidate breadth during query | Higher recall may mean higher latency |

Measure Recall@k, p95 latency, throughput, indexing time, RAM and disk on representative data.

## 3. Distance metrics and metadata filtering

| Metric | Intuition | Notes |
|---|---|---|
| Cosine | Angle/direction similarity | Common for text embeddings |
| Dot product | Alignment and magnitude | Equals cosine for unit-normalized vectors |
| Euclidean / L2 | Straight-line distance | Sensitive to scale and normalization |

Cosine similarity:

$$
\operatorname{cosine}(A,B) =
\frac{A \cdot B}{\|A\|\|B\|}
$$

Cosine distance is commonly `1 - cosine similarity`. Follow the embedding model's recommended metric.

**Metadata filtering** restricts candidates to the right business context, e.g. `region=IN`, `category=debit_card`, `language=en`.

- Keep metadata types consistent.
- Index frequently filtered fields where supported.
- Enforce tenant/access filters server-side.
- Test highly selective filters and their impact on recall.

## 4. Chroma: embedded / rapid prototyping

Install:

```bash
pip install -U chromadb
```

Create a persistent collection:

```python
import chromadb

client = chromadb.PersistentClient(path="./chroma_data")
collection = client.get_or_create_collection("banking_faq")
```

Add records (vectors below are placeholders; use real embeddings of the collection's configured dimension):

```python
collection.upsert(
    ids=["faq_001", "faq_002"],
    documents=[
        "Block a lost debit card using the official bank app.",
        "Download statements through internet banking."
    ],
    metadatas=[
        {"category": "debit_card", "region": "IN"},
        {"category": "statement", "region": "IN"}
    ],
    embeddings=[
        [0.10, 0.20, 0.30, 0.40],
        [0.15, 0.18, 0.28, 0.35]
    ]
)
```

Query:

```python
results = collection.query(
    query_embeddings=[[0.11, 0.19, 0.29, 0.39]],
    n_results=2,
    where={"region": "IN"}
)
```

Persistence: reopen the same `PersistentClient(path=...)` directory in a later process. Use stable IDs and `upsert`; back up important data and do not assume local persistence is automatically highly available.

**Good fit:** notebooks, local development and rapid RAG prototypes.

## 5. Qdrant: self-hosted production deployment

Qdrant is a vector-search service with payload filtering. Run locally with Docker:

```bash
docker pull qdrant/qdrant
docker run -p 6333:6333 -p 6334:6334 \
  -v "$(pwd)/qdrant_storage:/qdrant/storage" \
  qdrant/qdrant
```

- `6333`: HTTP API/dashboard.
- `6334`: gRPC.
- Mounted storage: data persists beyond the container lifecycle.

PowerShell volume syntax differs:

```powershell
docker run -p 6333:6333 -p 6334:6334 `
  -v "${PWD}\qdrant_storage:/qdrant/storage" `
  qdrant/qdrant
```

Install client:

```bash
pip install -U qdrant-client
```

Create a collection and insert points:

```python
from qdrant_client import QdrantClient, models

client = QdrantClient(url="http://localhost:6333")

client.create_collection(
    collection_name="banking_faq",
    vectors_config=models.VectorParams(
        size=4,  # illustrative; use real embedding dimension
        distance=models.Distance.COSINE
    )
)

client.upsert(
    collection_name="banking_faq",
    points=[
        models.PointStruct(
            id="faq_001",
            vector=[0.10, 0.20, 0.30, 0.40],
            payload={"text": "Block a lost card using official channels.", "region": "IN"}
        )
    ]
)
```

Search with filter:

```python
hits = client.query_points(
    collection_name="banking_faq",
    query=[0.11, 0.19, 0.29, 0.39],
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
```

The four-dimensional vectors are examples only. Replace with real vectors and the correct dimension. Client APIs can change; current clients use `query_points`, while older examples may use other search methods.

**Production basics:** durable volumes, authentication, network isolation, TLS where appropriate, snapshots/backups, monitoring, resource limits, upgrade and restore testing. Never expose an unauthenticated database endpoint publicly.

## 6. Choosing a store

| Dimension | Questions |
|---|---|
| Footprint | Embedded or separate service? RAM and disk requirements? |
| Scale | Vector count, growth, update frequency? |
| Filtering | Simple filters or complex/selective multi-field filters? |
| Performance | p95 latency and concurrent query targets? |
| Operations | Who handles backups, upgrades, monitoring and recovery? |
| Cost | Infrastructure plus engineering, on-call and operational effort? |

| Chroma | Qdrant |
|---|---|
| Commonly used for local prototyping and embedded workflows | Dedicated shared vector-search service |
| Simple Python workflow | Client/server API and service configuration |
| Local persistence is straightforward | Persistent service storage via volume |
| Benchmark production deployment mode and concurrency | Plan security, backup, monitoring and capacity |

```mermaid
flowchart TD
    A[Choose store] --> B{Local prototype?}
    B -- Yes --> C[Start with Chroma]
    B -- No --> D{Shared self-hosted vector service?}
    D -- Yes --> E[Evaluate Qdrant]
    D -- No --> F[Compare embedded and managed options]
    C --> G[Benchmark same data and queries]
    E --> G
    F --> G
```

Compare using identical embeddings, records, filters and queries. Measure Recall@k, p50/p95 latency, throughput, indexing time, RAM, disk and operational effort.

Total cost is broader than software or storage:

$$
TCO = Infrastructure + Storage + Operations + Engineering + Recovery
$$

## Key takeaways

- Collections group vectors; IDs identify records; metadata enables filtering and traceability.
- ANN accelerates retrieval by searching a promising subset.
- HNSW uses hierarchical graph navigation.
- Choose the distance metric according to the embedding model.
- Chroma is convenient for local prototypes; Qdrant is useful as a dedicated self-hosted service.
- Production readiness requires security, persistence, backups, monitoring and recovery.
- Select a store using measured quality, latency, filtering, footprint and total operating cost.

## References

- Chroma: https://docs.trychroma.com/
- Chroma clients: https://docs.trychroma.com/docs/run-chroma/clients
- Qdrant: https://qdrant.tech/documentation/
- Qdrant quick start: https://qdrant.tech/documentation/quickstart/
- Qdrant indexing: https://qdrant.tech/documentation/manage-data/indexing/
- Qdrant filtering: https://qdrant.tech/documentation/concepts/filtering/
- HNSW paper: https://arxiv.org/abs/1603.09320

# Embeddings, Similarity Search and Chunking
## Detailed Workshop Notes

**Module focus:** How text becomes vectors, how vector similarity supports retrieval, how to generate embeddings with OpenAI's `text-embedding-3` models, and how chunking and hybrid search influence retrieval quality.

---

## Learning objectives

By the end of this module, learners should be able to:

1. Explain what a text embedding is and why it represents meaning numerically.
2. Interpret a vector as a point in a high-dimensional space.
3. Calculate and interpret cosine similarity and distance.
4. Generate text embeddings using the OpenAI Python SDK.
5. Explain chunk size, overlap and their impact on retrieval.
6. Compare keyword search with semantic search and identify when to combine them.

## 1. What are embeddings?

An **embedding** is a numerical representation of an input such as a sentence, paragraph, image or other supported data. A text embedding is usually represented as a vector: an ordered list of floating-point numbers.

A language model converts text into a fixed-length vector. The vector is designed so that texts with related meanings tend to have similar representations under a suitable similarity measure.

For example, consider these sentences:

- "How can I reset my account password?"
- "I forgot my login credentials. How do I regain access?"
- "What is the weather forecast for tomorrow?"

The first two sentences use different words but express a closely related intent. A useful embedding model should place their vectors relatively close together. The weather question should generally be farther away.

### 1.1 From text to numbers

A simplified flow:

```mermaid
flowchart LR
    A["Text input"] --> B["Embedding model"]
    B --> C["Vector of floating-point values"]
    C --> D["Vector index / database"]
    E["User query"] --> F["Same embedding model"]
    F --> G["Query vector"]
    G --> H["Similarity search"]
    D --> H
    H --> I["Ranked relevant text chunks"]
```

The embedding model is not simply assigning one number to each word. It learns a distributed representation in which many dimensions jointly encode patterns and relationships.

### 1.2 What does a vector look like?

A real embedding can contain hundreds or thousands of values. A tiny illustrative vector might look like:

```python
sentence_a = [0.21, -0.14, 0.83, 0.05]
sentence_b = [0.19, -0.10, 0.79, 0.08]
sentence_c = [-0.72, 0.44, 0.11, -0.31]
```

The values above are invented for illustration; they are not outputs from an OpenAI model.

- `sentence_a` and `sentence_b` have similar numerical patterns.
- `sentence_c` points in a substantially different direction.
- In a real embedding space, dimensions are learned and usually do not have simple human-readable labels such as "finance" or "travel".

### 1.3 Meaning becomes geometry

A vector can be treated as a point or direction in a mathematical space.

In two dimensions, a point is described by `(x, y)`. In three dimensions, it is described by `(x, y, z)`. A text embedding may have 1,536 or 3,072 dimensions by default, so it cannot be directly drawn on a normal two-dimensional chart.

The geometric intuition still applies:

- Similar texts tend to have vectors pointing in similar directions.
- Unrelated texts tend to have less aligned vectors.
- Search compares a query vector with stored document vectors and ranks the closest matches.

```mermaid
flowchart TD
    Q["Query: reset my password"] --> VQ["Query vector"]
    A["Text: forgot login credentials"] --> VA["Document vector A"]
    B["Text: change account password"] --> VB["Document vector B"]
    C["Text: order a pizza"] --> VC["Document vector C"]
    VQ --> S["Compare vector similarity"]
    VA --> S
    VB --> S
    VC --> S
    S --> R["Rank A and B above C"]
```

**Important:** Similarity is not proof of factual correctness. An embedding model estimates relatedness, not truth, authority, freshness or permission to access a document.

### 1.4 Common uses

| Use case | How embeddings help |
|---|---|
| Semantic search | Find text that means something similar to the query |
| Retrieval-Augmented Generation (RAG) | Retrieve relevant chunks to provide as model context |
| Clustering | Group related documents or support tickets |
| Recommendations | Find items related to a selected item |
| Classification | Compare text with example labels or class descriptions |
| Duplicate detection | Identify near-duplicate content |
| Anomaly detection | Identify items unusually far from normal groups |

---

## 2. Similarity metrics: cosine similarity and distance intuition

A vector search system needs a way to compare two vectors. Common choices include cosine similarity, dot product and Euclidean distance.

### 2.1 Cosine similarity

Cosine similarity measures the cosine of the angle between two vectors.

$$
\operatorname{cosine}(A,B) =
\frac{A \cdot B}{\|A\|\,\|B\|}
$$

Where:

- $A \cdot B$ is the dot product.
- $\|A\|$ is the magnitude (length) of vector $A$.
- $\|B\|$ is the magnitude of vector $B$.

For non-zero vectors, cosine similarity ranges from `-1` to `1` mathematically:

| Value | Geometric intuition |
|---:|---|
| `1` | Same direction |
| `0` | Perpendicular directions |
| `-1` | Opposite directions |

In many practical text-embedding retrieval settings, observed scores are often positive, but the full mathematical range still applies.

### 2.2 Why direction matters

Consider two vectors:

$$
A = [1, 2], \qquad B = [2, 4]
$$

They point in exactly the same direction. Their magnitudes differ, but their cosine similarity is `1`.

Now consider:

$$
C = [-2, 1]
$$

`C` points in a different direction from `A`. Its cosine similarity with `A` is lower.

Cosine similarity focuses on direction rather than raw vector length. This is useful when vector magnitude is not intended to dominate semantic matching.

### 2.3 Dot product

The dot product is:

$$
A \cdot B = \sum_{i=1}^{n} A_i B_i
$$

It combines directional alignment and vector magnitudes. If vectors are normalized to length 1, the dot product equals cosine similarity.

OpenAI documents its embeddings as normalized to length 1. Consequently, cosine similarity can be computed using a dot product, and cosine similarity and Euclidean distance produce the same ranking for these normalized vectors. See the [OpenAI embeddings guide](https://developers.openai.com/api/docs/guides/embeddings).

### 2.4 Euclidean distance

Euclidean distance measures straight-line distance between two points:

$$
d(A,B) = \sqrt{\sum_{i=1}^{n}(A_i-B_i)^2}
$$

For normalized vectors, smaller Euclidean distance corresponds to greater cosine similarity. Do not assume that a raw distance score has the same direction or scale as a similarity score.

| Metric | What it measures | Better match |
|---|---|---|
| Cosine similarity | Angle / directional alignment | Higher score |
| Dot product | Alignment combined with magnitude | Higher score |
| Euclidean distance | Straight-line separation | Lower distance |

### 2.5 Beginner-friendly Python example

The following example uses NumPy and small illustrative vectors. It does not call an embedding model.

```python
import numpy as np

vector_a = np.array([1.0, 2.0])
vector_b = np.array([2.0, 4.0])
vector_c = np.array([-2.0, 1.0])

def cosine_similarity(a, b):
    denominator = np.linalg.norm(a) * np.linalg.norm(b)
    if denominator == 0:
        raise ValueError("Cosine similarity is undefined for a zero vector.")
    return float(np.dot(a, b) / denominator)

print("A vs B:", cosine_similarity(vector_a, vector_b))
print("A vs C:", cosine_similarity(vector_a, vector_c))
```

Expected intuition:

- A vs B is `1.0`, because the vectors point in the same direction.
- A vs C is lower, because their directions differ.

### 2.6 Similarity score is not a probability

A cosine similarity of `0.82` does **not** mean there is an 82% probability that the texts are equivalent or correct. It is a geometric score. Its practical meaning depends on the embedding model, dataset, domain, chunking strategy and retrieval task.

Thresholds should be tuned against representative queries and judged results rather than selected arbitrarily.

---

## 3. Generating embeddings with OpenAI text-embedding-3 models

OpenAI provides two third-generation text embedding models:

| Model | Default dimensions | Typical positioning |
|---|---:|---|
| `text-embedding-3-small` | 1,536 | Cost-efficient general-purpose embedding |
| `text-embedding-3-large` | 3,072 | Higher-capability option, including multilingual tasks |

Both models support a `dimensions` parameter to request shorter output vectors. The default dimensions and API behavior are documented in the [OpenAI embeddings guide](https://developers.openai.com/api/docs/guides/embeddings) and [Create embeddings API reference](https://developers.openai.com/api/reference/resources/embeddings/methods/create).

### 3.1 Install the SDK

Run this in a notebook cell or terminal:

```bash
pip install --upgrade openai python-dotenv
```

### 3.2 Configure the API key safely

Do not hardcode API keys in notebooks, source files or Git repositories.

Create a `.env` file in the project directory:

```text
OPENAI_API_KEY=your_api_key_here
```

Add `.env` to `.gitignore`:

```text
.env
```

Load the key using environment configuration:

```python
from dotenv import load_dotenv
import os
from openai import OpenAI

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise RuntimeError("OPENAI_API_KEY was not found.")

client = OpenAI(api_key=api_key)
```

In managed environments, prefer the platform's secret manager rather than a local `.env` file.

### 3.3 Generate one embedding

```python
text = "How can I reset my mobile banking password?"

response = client.embeddings.create(
    model="text-embedding-3-small",
    input=text
)

embedding = response.data[0].embedding

print("Number of dimensions:", len(embedding))
print("First five values:", embedding[:5])
```

With the default model configuration, `text-embedding-3-small` returns 1,536 values.

### 3.4 Generate embeddings for multiple texts

The API accepts an array of input strings. Batch related inputs where practical instead of making one request per short text.

```python
documents = [
    "How do I report a lost debit card?",
    "How can I reset my mobile banking password?",
    "Where can I download my loan statement?"
]

response = client.embeddings.create(
    model="text-embedding-3-small",
    input=documents
)

vectors = [item.embedding for item in response.data]

print("Documents:", len(documents))
print("Vectors:", len(vectors))
print("Dimensions of first vector:", len(vectors[0]))
```

The API response includes an index for each returned embedding. For robust data pipelines, preserve the mapping between each input record and its returned vector.

### 3.5 Request fewer dimensions

The `dimensions` parameter is supported by the `text-embedding-3` family.

```python
response = client.embeddings.create(
    model="text-embedding-3-large",
    input="A customer wants to update their registered mobile number.",
    dimensions=1024
)

vector = response.data[0].embedding
print("Dimensions:", len(vector))
```

Reducing dimensions can lower storage and vector-computation costs. It can also affect retrieval quality. Evaluate the chosen dimension on your own query/document set before production.

### 3.6 Input limits and operational considerations

The current API reference documents an 8,192-token maximum per input for these embedding models and a maximum of 300,000 input tokens summed across a request. Check the current API reference before designing large batch jobs.

Practical guidance:

- Reject empty strings before calling the API.
- Split long documents into chunks before embedding.
- Batch requests within API limits.
- Store the model name and dimensions with each vector.
- Re-embed documents if you change the embedding model or dimensions.
- Monitor token usage, request errors, latency and cost.
- Keep a stable mapping from vector ID to source document and chunk ID.

### 3.7 Store vectors with their metadata

An embedding should not be stored without the source text and metadata needed to use it.

| Field | Example |
|---|---|
| `document_id` | `POLICY-102` |
| `chunk_id` | `POLICY-102-CHUNK-03` |
| `text` | The actual chunk text |
| `embedding` | Numeric vector |
| `model` | `text-embedding-3-small` |
| `dimensions` | `1536` |
| `source` | `loan_policy.pdf` |
| `updated_at` | Source update timestamp |

A vector database can store the vector and metadata together. At retrieval time, metadata filters can restrict results by document type, business unit, tenant, access permissions or effective date.

---

## 4. Chunking intuition and its effect on retrieval quality

Embedding models have input limits, but chunking is not only a way to avoid those limits. It determines the unit of retrieval.

A long document may contain many topics. If the entire document is embedded as one vector, the representation may not be sufficiently focused for a narrow question.

**Chunking** divides a document into smaller, overlapping or non-overlapping text segments. Each segment is embedded and indexed separately.

### 4.1 Document-to-chunks flow

```mermaid
flowchart TD
    A["Long document"] --> B["Extract and clean text"]
    B --> C["Split into chunks"]
    C --> D["Chunk 1"]
    C --> E["Chunk 2"]
    C --> F["Chunk 3"]
    D --> G["Generate one embedding per chunk"]
    E --> G
    F --> G
    G --> H["Store vectors with chunk metadata"]
    H --> I["Retrieve the best matching chunks"]
```

### 4.2 Chunk size

Chunk size is the amount of text placed in one chunk. It may be measured in tokens, characters or another unit. Token-based sizing is generally more aligned with model limits.

| Chunk size | Advantages | Risks |
|---|---|---|
| Small | Focused retrieval; less irrelevant context | May lose context; more chunks and metadata |
| Large | Preserves more context; fewer chunks | Can mix topics; may retrieve irrelevant text |
| Medium | Often a useful starting point | Still requires evaluation |

There is no universal ideal chunk size. A practical experiment might compare 250, 500 and 800 tokens, but the best values depend on document structure, question type and downstream context budget.

### 4.3 Chunk overlap

Overlap repeats some text from the end of one chunk at the beginning of the next.

Example:

```text
Document:
[A B C D E F G H]

Chunk size = 4 units
Overlap = 1 unit

Chunk 1: [A B C D]
Chunk 2:       [D E F G]
Chunk 3:             [G H]
```

Overlap helps preserve context when an important sentence or concept crosses a chunk boundary.

Trade-offs:

- Too little overlap can split important definitions or procedures.
- Too much overlap creates duplicate content and increases embedding/storage cost.
- Overlap should be evaluated, not chosen by habit.

### 4.4 Prefer structure-aware chunking

Avoid blindly splitting every document at an arbitrary character count. Preserve meaningful structure where possible:

1. Split by document sections or headings.
2. Split long sections into paragraphs.
3. Split oversized paragraphs into sentence groups.
4. Apply a token limit to each chunk.
5. Add modest overlap where continuity is important.
6. Attach source, page, heading and chunk identifiers.

For example, a policy document should ideally keep a heading with the paragraph it governs. A code document should preserve function or class boundaries. A table should be represented in a way that retains column headings and row relationships.

### 4.5 Beginner-friendly character chunking example

This example uses character counts to demonstrate the mechanics. Character counts are **not** token counts; use a tokenizer for production token-aware chunking.

```python
def split_into_chunks(text, chunk_size=100, overlap=20):
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive.")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be >= 0 and smaller than chunk_size.")

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])

        if end >= len(text):
            break

        start = end - overlap

    return chunks


sample_text = (
    "Embeddings represent text as vectors. "
    "Vector search compares a query with stored document chunks. "
    "Chunking controls how much context is represented by each vector."
)

chunks = split_into_chunks(sample_text, chunk_size=70, overlap=15)

for number, chunk in enumerate(chunks, start=1):
    print(f"Chunk {number}: {chunk}")
```

### 4.6 Chunking and retrieval quality

Chunking influences several retrieval outcomes:

| Design choice | Possible retrieval effect |
|---|---|
| Very small chunks | Precise matches but incomplete answers |
| Very large chunks | Broad matches but noisy context |
| No overlap | Boundary information may be lost |
| Excessive overlap | Duplicate results and wasted context |
| Poor metadata | Difficult to cite or filter sources |
| Structure-aware chunks | Better preservation of headings and relationships |

A common RAG pipeline retrieves a few relevant chunks and supplies them to a language model. If chunks are too large, the context window may be filled with irrelevant text. If chunks are too small, the model may not receive the surrounding conditions or exceptions needed to answer correctly.

### 4.7 Parent-child retrieval

A useful advanced pattern is to index small child chunks but retrieve their larger parent section after a match. This gives focused search with richer context for answer generation.

```mermaid
flowchart TD
    A["Full policy section"] --> B["Parent section"]
    B --> C["Child chunk 1"]
    B --> D["Child chunk 2"]
    B --> E["Child chunk 3"]
    C --> F["Embed and index child chunks"]
    D --> F
    E --> F
    F --> G["Query retrieves child chunk 2"]
    G --> H["Fetch parent section"]
    H --> I["Send useful context to LLM"]
```

---

## 5. Semantic versus keyword search

Both methods retrieve information, but they match text differently.

### 5.1 Keyword search

Keyword search looks for exact terms, term variants or lexical matches. Traditional approaches include inverted indexes, TF-IDF and BM25.

Example query:

> "reset mobile banking password"

A keyword search may rank documents containing `reset`, `mobile`, `banking` and `password` highly.

**Strengths**
- Excellent for exact names, IDs, codes and technical terms.
- Often interpretable: matching terms can be inspected.
- Efficient and mature.
- Useful when exact wording is important.

**Limitations**
- May miss synonyms and paraphrases.
- A document can be relevant even when it uses different words.
- Exact term matching can struggle with natural-language questions.

### 5.2 Semantic search

Semantic search embeds the query and candidate text, then ranks them by vector similarity.

Example:

> "I cannot get into my account because I forgot my credentials."

This may retrieve a document titled:

> "How to reset your mobile banking password"

Even though the exact words differ, the meaning is related.

**Strengths**
- Handles paraphrases and related concepts.
- Useful for natural-language questions.
- Can improve discovery across varied vocabulary and multilingual text.

**Limitations**
- May retrieve conceptually related but factually wrong material.
- Can miss exact identifiers, rare terms or strings.
- Requires embedding generation, storage and vector search.
- Similarity thresholds and retrieval quality need evaluation.

### 5.3 Side-by-side comparison

| Dimension | Keyword search | Semantic search |
|---|---|---|
| Matching basis | Words and terms | Vector meaning representation |
| Synonyms | Limited unless expanded | Usually stronger |
| Exact IDs and codes | Strong | May be weaker |
| Paraphrases | Often weaker | Usually stronger |
| Explainability | Matched terms are visible | Similarity score is less intuitive |
| Infrastructure | Inverted index | Embedding model and vector index |
| Best for | Exact lookup and identifiers | Natural-language discovery |

### 5.4 Example: where each method wins

| User query | Likely stronger first approach | Reason |
|---|---|---|
| "Find invoice INV-2026-041" | Keyword | Exact identifier |
| "How do I regain access after forgetting my login?" | Semantic | Paraphrase |
| "What does clause 7.2 say?" | Keyword | Exact section number |
| "What happens if a payment is late?" | Semantic | Concept may be described using different words |
| "Error code ORA-00001" | Keyword | Exact technical code |
| "The application says a record already exists" | Semantic + keyword | Semantic intent plus exact error terms |

### 5.5 Hybrid search

A production retrieval system often combines keyword and semantic search.

```mermaid
flowchart TD
    Q["User query"] --> K["Keyword retrieval (BM25)"]
    Q --> E["Embedding generation"]
    E --> V["Vector similarity retrieval"]
    K --> R["Merge and rank candidates"]
    V --> R
    R --> F["Optional reranker"]
    F --> C["Top relevant chunks"]
    C --> L["LLM answer with source context"]
```

A hybrid system can retrieve exact identifiers using keyword search and paraphrased concepts using vector search. Candidate lists can be combined using reciprocal rank fusion (RRF) or another ranking strategy, then optionally reranked with a cross-encoder.

Do not assume that adding more retrieval methods automatically improves results. Evaluate recall, precision, relevance and answer quality on a representative test set.

---

## 6. End-to-end retrieval example: conceptual Python workflow

The following example shows the main stages without implementing a vector database:

```python
# 1. Prepare source documents.
documents = [
    {"id": "D1", "text": "Use the password reset option in the mobile app."},
    {"id": "D2", "text": "Report a lost debit card using the official helpline."},
    {"id": "D3", "text": "Download loan statements from the official website."}
]

# 2. Generate embeddings for all document texts.
document_texts = [item["text"] for item in documents]

response = client.embeddings.create(
    model="text-embedding-3-small",
    input=document_texts
)

document_vectors = [item.embedding for item in response.data]

# 3. Embed the user's query using the SAME model and dimensions.
query = "I forgot my login password. How can I get back in?"

query_response = client.embeddings.create(
    model="text-embedding-3-small",
    input=query
)
query_vector = query_response.data[0].embedding

# 4. Calculate similarity and rank documents.
import numpy as np

def cosine_similarity(a, b):
    a = np.asarray(a)
    b = np.asarray(b)
    denominator = np.linalg.norm(a) * np.linalg.norm(b)
    if denominator == 0:
        return 0.0
    return float(np.dot(a, b) / denominator)

ranked = []
for document, vector in zip(documents, document_vectors):
    score = cosine_similarity(query_vector, vector)
    ranked.append((score, document))

ranked.sort(key=lambda item: item[0], reverse=True)

for score, document in ranked:
    print(round(score, 4), document["id"], document["text"])
```

This is a small in-memory demonstration. For large collections, use a vector database or search engine rather than comparing every vector in application memory.

**Consistency rule:** Query vectors and document vectors must be generated using compatible embedding model versions and dimensions. If you change the model or dimensions, re-embed the corpus or maintain separate indexes.

---

## 7. Hands-on workshop exercises

### Exercise 1 — Understand vector similarity

1. Create three small vectors using NumPy.
2. Calculate cosine similarity for each pair.
3. Change one vector's magnitude without changing its direction.
4. Observe how cosine similarity changes (or does not change).

**Expected learning:** Cosine similarity measures directional alignment, not raw magnitude.

### Exercise 2 — Generate OpenAI embeddings

1. Install the OpenAI SDK.
2. Configure the API key using an environment variable.
3. Embed five sentences about banking.
4. Print the model name, vector dimension and first five values.
5. Repeat with `text-embedding-3-large`.
6. Compare dimensions and latency; evaluate relevance on a small query set.

### Exercise 3 — Experiment with chunking

1. Prepare a multi-section policy text.
2. Create chunks of 250, 500 and 800 tokens.
3. Try overlap values of 0 and 50 tokens.
4. Embed the chunks.
5. Run the same 10 questions against each configuration.
6. Record whether the correct evidence appears in the top 3 results.

Suggested result table:

| Chunk size | Overlap | Top-3 retrieval success | Duplicate results | Notes |
|---:|---:|---:|---:|---|
| 250 | 0 | | | |
| 250 | 50 | | | |
| 500 | 0 | | | |
| 500 | 50 | | | |
| 800 | 0 | | | |
| 800 | 50 | | | |

### Exercise 4 — Compare keyword and semantic retrieval

Use a small document set with exact identifiers, technical codes and paraphrased questions.

1. Run BM25 or another keyword search.
2. Run embedding-based semantic search.
3. Compare the top 3 results.
4. Identify where each approach wins.
5. Combine the two result lists and evaluate hybrid search.

### Suggested evaluation metrics

- **Recall@k:** Did the relevant document appear in the top `k` results?
- **Precision@k:** How many of the top `k` results were relevant?
- **MRR:** How highly was the first relevant result ranked?
- **Grounded answer quality:** Did the final answer use the retrieved evidence correctly?
- **Latency and cost:** How expensive and slow is the retrieval pipeline?

---

## 8. Production considerations and common mistakes

| Mistake | Why it is a problem | Better practice |
|---|---|---|
| Embedding entire long documents | Mixed topics dilute focused retrieval | Chunk along meaningful boundaries |
| Very small chunks | Context may be incomplete | Test larger chunks or parent retrieval |
| Excessive overlap | Duplicate chunks increase cost and noise | Tune overlap experimentally |
| Mixing embedding models | Vector spaces may be incompatible | Keep model/dimension consistent |
| Treating similarity as confidence | Similarity is not probability or truth | Calibrate using labelled queries |
| No metadata | Sources and permissions become hard to manage | Store document, page, tenant and version metadata |
| No retrieval evaluation | Poor chunking may go unnoticed | Maintain a representative query set |
| Embedding stale documents | Old policy may be retrieved | Track freshness and re-index updated sources |
| Ignoring access control | Search may expose restricted content | Apply permissions before or during retrieval |

### Recommended RAG indexing and query flow

```mermaid
flowchart TD
    subgraph Indexing["Offline indexing pipeline"]
        A["Documents"] --> B["Extract and clean"]
        B --> C["Structure-aware chunking"]
        C --> D["Embedding model"]
        D --> E["Vector database + metadata"]
    end
    subgraph Query["Online retrieval pipeline"]
        Q["User question"] --> QE["Embed query"]
        QE --> VS["Vector search"]
        E --> VS
        VS --> RR["Filter and rerank"]
        RR --> CTX["Relevant chunks"]
        CTX --> GEN["LLM generates grounded response"]
    end
```

---

## 9. Key takeaways

1. An embedding is a learned numerical representation of text.
2. Meaning-related texts tend to have similar vector representations.
3. Cosine similarity measures directional alignment; it is not a probability.
4. OpenAI `text-embedding-3-small` and `text-embedding-3-large` provide 1,536- and 3,072-dimensional vectors by default.
5. The `dimensions` parameter allows smaller vectors, with a possible quality trade-off.
6. Chunking controls the unit of retrieval and strongly affects context quality.
7. Keyword search is strong for exact terms; semantic search is strong for paraphrases.
8. Hybrid search can combine their strengths.
9. Evaluate retrieval with real queries before selecting chunk sizes, thresholds or ranking strategies.
10. Keep embeddings, source text, metadata, model version and permissions aligned.

## Official references

- [OpenAI — Vector embeddings guide](https://developers.openai.com/api/docs/guides/embeddings)
- [OpenAI — Create embeddings API reference](https://developers.openai.com/api/reference/resources/embeddings/methods/create)
- [OpenAI — text-embedding-3-small model](https://developers.openai.com/api/docs/models/text-embedding-3-small)
- [OpenAI — text-embedding-3-large model](https://developers.openai.com/api/docs/models/text-embedding-3-large)

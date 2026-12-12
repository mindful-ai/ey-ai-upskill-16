# Embeddings, Similarity Search and Chunking
## Quick Workshop Notes

## 1. What are embeddings?

An **embedding** is a numerical vector representing text. An embedding model converts a sentence or document into a list of floating-point values.

Texts with related meanings tend to have vectors that are close or point in similar directions.

Example:

- "Reset my banking password."
- "I forgot my login credentials."

These sentences use different words but have a similar intent. Semantic embeddings aim to represent that relationship.

```mermaid
flowchart LR
    A["Text"] --> B["Embedding model"]
    B --> C["Vector"]
    C --> D["Vector database"]
    Q["User query"] --> E["Query vector"]
    E --> F["Similarity search"]
    D --> F
    F --> G["Relevant text chunks"]
```

**Remember:** Embeddings represent learned patterns of relatedness, not truth or factual correctness.

Common uses: semantic search, RAG, clustering, recommendations, classification and duplicate detection.

## 2. Similarity metrics

### Cosine similarity

Measures the angle between two vectors:

$$
\operatorname{cosine}(A,B) =
\frac{A \cdot B}{\|A\|\,\|B\|}
$$

| Score | Intuition |
|---:|---|
| `1` | Same direction |
| `0` | Perpendicular |
| `-1` | Opposite direction |

Higher cosine similarity generally means stronger directional alignment.

### Euclidean distance

Measures straight-line distance:

$$
d(A,B) = \sqrt{\sum_{i=1}^{n}(A_i-B_i)^2}
$$

Lower distance means closer vectors.

| Metric | Better match |
|---|---|
| Cosine similarity | Higher |
| Dot product | Higher |
| Euclidean distance | Lower |

OpenAI states that its embeddings are normalized to length 1. For normalized vectors, dot product equals cosine similarity, and cosine and Euclidean distance give the same ranking.

**Important:** A similarity score of `0.8` is not an 80% probability of correctness.

### Python example

```python
import numpy as np

def cosine_similarity(a, b):
    denominator = np.linalg.norm(a) * np.linalg.norm(b)
    if denominator == 0:
        raise ValueError("Zero vector is not supported.")
    return float(np.dot(a, b) / denominator)

a = np.array([1.0, 2.0])
b = np.array([2.0, 4.0])

print(cosine_similarity(a, b))  # 1.0
```

## 3. OpenAI text-embedding-3 models

| Model | Default dimensions | Typical use |
|---|---:|---|
| `text-embedding-3-small` | 1,536 | Cost-efficient general use |
| `text-embedding-3-large` | 3,072 | Higher-capability and multilingual use |

Both support the optional `dimensions` parameter to reduce vector size. Smaller vectors reduce storage and compute, but retrieval quality should be tested.

Official references:
- [Embeddings guide](https://developers.openai.com/api/docs/guides/embeddings)
- [Create embeddings API](https://developers.openai.com/api/reference/resources/embeddings/methods/create)

### Install and configure

```bash
pip install --upgrade openai python-dotenv
```

Store the API key in `.env`, not in source code:

```text
OPENAI_API_KEY=your_api_key_here
```

```python
from dotenv import load_dotenv
from openai import OpenAI
import os

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

response = client.embeddings.create(
    model="text-embedding-3-small",
    input="How do I reset my banking password?"
)

vector = response.data[0].embedding
print("Dimensions:", len(vector))
print("First values:", vector[:5])
```

### Batch multiple texts

```python
texts = [
    "Report a lost debit card.",
    "Reset mobile banking access.",
    "Download a loan statement."
]

response = client.embeddings.create(
    model="text-embedding-3-small",
    input=texts
)

vectors = [item.embedding for item in response.data]
```

Current API limits documented for these models include 8,192 tokens per input and 300,000 total input tokens per request. Check the API reference when designing batch jobs.

## 4. Chunking intuition

**Chunking** splits a long document into smaller text segments. Each chunk gets its own embedding and becomes a separate retrieval unit.

```mermaid
flowchart TD
    A["Long document"] --> B["Chunking"]
    B --> C["Chunk 1"]
    B --> D["Chunk 2"]
    B --> E["Chunk 3"]
    C --> F["Embed and index"]
    D --> F
    E --> F
```

### Chunk size trade-off

| Chunk size | Advantage | Risk |
|---|---|---|
| Small | Focused retrieval | May lose context |
| Large | More surrounding context | May mix unrelated topics |
| Medium | Useful starting point | Needs evaluation |

### Overlap

Overlap repeats some text between adjacent chunks to preserve context across boundaries.

```text
Chunk 1: [A B C D]
Chunk 2:       [D E F G]
Chunk 3:             [G H]
```

- Too little overlap: important context may be split.
- Too much overlap: duplicate results, storage and cost increase.

**Best practices**
- Split by headings, paragraphs and logical sections.
- Keep tables, code blocks and policy clauses intact where possible.
- Use token-aware chunking in production.
- Store document ID, chunk ID, page, heading and source metadata.
- Test multiple chunk sizes and overlap values.

## 5. Semantic versus keyword search

| Dimension | Keyword search | Semantic search |
|---|---|---|
| Matching | Exact terms / lexical overlap | Meaning represented by vectors |
| Synonyms | Needs expansion | Usually handles better |
| Paraphrases | Often weaker | Usually stronger |
| IDs and codes | Strong | May be weaker |
| Infrastructure | Inverted index / BM25 | Embedding model / vector index |
| Best use | Exact lookup | Natural-language discovery |

Examples:

| Query | Better first approach |
|---|---|
| "Find invoice INV-2026-041" | Keyword |
| "I forgot my login credentials" | Semantic |
| "What does clause 7.2 say?" | Keyword |
| "What happens if payment is late?" | Semantic |
| "Error code ORA-00001" | Keyword |

### Hybrid search

Combine keyword and vector search to benefit from both:

```mermaid
flowchart TD
    Q["User query"] --> K["Keyword / BM25 search"]
    Q --> V["Embedding / vector search"]
    K --> M["Merge and rank"]
    V --> M
    M --> R["Optional reranker"]
    R --> O["Top relevant chunks"]
```

Hybrid search is useful when exact identifiers and natural-language paraphrases both matter. Evaluate it rather than assuming it will always perform better.

## 6. Key takeaways

- Embeddings convert text into vectors that capture learned semantic relationships.
- Cosine similarity compares vector direction; Euclidean distance compares separation.
- `text-embedding-3-small` defaults to 1,536 dimensions; `text-embedding-3-large` defaults to 3,072.
- The `dimensions` parameter trades vector size against retrieval quality.
- Chunking determines the unit of retrieval; size and overlap matter.
- Keyword search excels at exact terms and identifiers.
- Semantic search excels at paraphrases and related meaning.
- Hybrid search combines lexical and semantic retrieval.
- Measure retrieval quality with Recall@k, Precision@k and MRR.

## Official references

- [OpenAI — Vector embeddings guide](https://developers.openai.com/api/docs/guides/embeddings)
- [OpenAI — Create embeddings API reference](https://developers.openai.com/api/reference/resources/embeddings/methods/create)

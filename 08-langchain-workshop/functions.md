# LangChain LLM / Runnable Utility Methods

## 1. invoke()

### Purpose
Executes the model or chain once and returns the final result.

### Use Cases
- Single prompt execution
- Chat completions
- Running an entire LCEL chain

### Example

```python
response = llm.invoke("Explain agentic AI")
print(response.content)
```

### Output

```text
Agentic AI refers to AI systems that can autonomously plan and execute tasks...
```

---

## 2. stream()

### Purpose
Streams tokens/chunks as they are generated instead of waiting for the complete response.

### Use Cases
- Chat applications
- Real-time UI updates
- Long responses

### Example

```python
for chunk in llm.stream("Write a story about Mars"):
    print(chunk.content, end="")
```

### Output

```text
Once upon a time...
```

(token-by-token streaming)

---

## 3. batch()

### Purpose
Runs multiple inputs simultaneously for improved throughput.

### Use Cases
- Bulk inference
- Processing multiple prompts
- Faster parallel execution

### Example

```python
responses = llm.batch([
    "What is AI?",
    "What is ML?",
    "What is GenAI?"
])
```

### Output

```python
[
    AI response,
    ML response,
    GenAI response
]
```

---

# Tool Calling Utilities

## 4. bind_tools()

### Purpose
Attaches tools/functions to an LLM so it can decide when to call them.

### Use Cases
- Agents
- Function Calling
- Retrieval systems
- External API integrations

### Example

```python
llm_with_tools = llm.bind_tools([
    weather_tool,
    search_tool
])

response = llm_with_tools.invoke(
    "What's the weather in Bangalore?"
)
```

### Output

```python
{
    "tool_calls": [
        {
            "name": "weather_tool",
            "args": {
                "city": "Bangalore"
            }
        }
    ]
}
```

---

## 5. with_structured_output()

### Purpose
Forces the model response into a schema.

### Use Cases
- Information extraction
- JSON generation
- Typed outputs
- API integrations

### Example

```python
class Person(BaseModel):
    name: str
    age: int

structured_llm = llm.with_structured_output(Person)

result = structured_llm.invoke(
    "John is 25 years old"
)
```

### Output

```python
Person(
    name="John",
    age=25
)
```

or

```json
{
  "name": "John",
  "age": 25
}
```

---

# Reliability Utilities

## 6. with_retry()

### Purpose
Automatically retries failed model calls.

### Use Cases
- Rate limits
- Temporary API failures
- Network instability

### Example

```python
robust_llm = llm.with_retry(
    stop_after_attempt=3
)

response = robust_llm.invoke(
    "Hello"
)
```

### Output

```text
Successfully retries until response is received.
```

---

## 7. with_fallbacks()

### Purpose
Uses backup models if the primary model fails.

### Use Cases
- High availability
- Multi-model architecture
- Cost optimization

### Example

```python
llm = openai_llm.with_fallbacks([
    anthropic_llm,
    gemini_llm
])
```

### Flow

```text
GPT-4o
   ↓ fails
Claude
   ↓ fails
Gemini
```

### Output

```text
Response returned from the first available model.
```

---

## 8. with_config()

### Purpose
Adds runtime configuration metadata.

### Use Cases
- LangSmith tracing
- Tags
- Callbacks
- Observability

### Example

```python
configured_llm = llm.with_config(
    tags=["production"],
    metadata={"team": "ai"}
)

response = configured_llm.invoke(
    "Hello"
)
```

### Output

```python
{
    "response": "...",
    "metadata": {
        "team": "ai"
    }
}
```

---

# Data Transformation Utilities

## 9. assign()

### Purpose
Adds new fields to an existing Runnable output.

### Use Cases
- Feature engineering
- Enriching responses
- Pipeline transformations

### Example

```python
chain = RunnablePassthrough.assign(
    word_count=lambda x: len(x["text"].split())
)

chain.invoke({
    "text": "Hello World"
})
```

### Output

```python
{
    "text": "Hello World",
    "word_count": 2
}
```

---

## 10. pick()

### Purpose
Selects only specific keys from a Runnable output.

### Use Cases
- Reduce payload size
- Keep only relevant fields
- API response cleanup

### Example

```python
chain = runnable.pick([
    "name",
    "email"
])
```

### Input

```python
{
    "name": "John",
    "age": 25,
    "email": "john@example.com",
    "salary": 100000
}
```

### Output

```python
{
    "name": "John",
    "email": "john@example.com"
}
```

---

# Quick Interview Cheat Sheet

| Method | Primary Use | Typical Output |
|----------|-------------|---------------|
| invoke() | Single execution | Single response |
| stream() | Token streaming | Chunks/tokens |
| batch() | Parallel execution | List of responses |
| bind_tools() | Tool calling | Tool calls + response |
| with_structured_output() | Schema enforcement | Pydantic/JSON object |
| with_retry() | Reliability | Successful retry |
| with_fallbacks() | Backup models | Alternate model response |
| with_config() | Metadata/Tracing | Tagged execution |
| assign() | Add fields | Enriched dictionary |
| pick() | Select fields | Filtered dictionary |

## Recommended Order to Learn

1. invoke()
2. stream()
3. batch()
4. bind_tools()
5. with_structured_output()
6. assign()
7. pick()
8. with_retry()
9. with_fallbacks()
10. with_config()

These 10 methods cover most real-world LangChain agent, RAG, and workflow implementations.
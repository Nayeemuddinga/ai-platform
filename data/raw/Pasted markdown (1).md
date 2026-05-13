## 🎯 Executive Hook (30 Seconds)

> “In AI, models are not the moat—data is. For our banking assistant, the real challenge was that critical knowledge was fragmented across RBI circulars, internal SOPs, PDFs, emails, and shared drives. Before building retrieval or LLM capabilities, I designed an enterprise data layer that transformed unstructured documents into a secure, searchable, and audit-ready knowledge platform.”

---

# 🏦 Business Problem

At institutions like Reserve Bank of India and HDFC Bank, operational knowledge is distributed across thousands of documents:

* RBI circulars and compliance notifications
* Internal policies and standard operating procedures
* Product manuals
* Risk and audit guidelines
* Email attachments and departmental knowledge bases

The business consequences of fragmented knowledge are severe:

* Employees spend excessive time searching for answers
* Inconsistent interpretations of regulations
* Compliance violations
* Higher operational risk
* Slow customer response times

---

# 🧠 Architectural Principle

> “I treated enterprise knowledge as a strategic data asset. The objective was to create a single source of truth that was secure, semantically searchable, and fully auditable.”

FAANG architects often summarize this as:

> **Convert unstructured information into governed, queryable infrastructure.**

---

# 🏗️ Architecture Overview

![Image](https://images.openai.com/static-rsc-4/sBMUEi1edEoUFzASrWjQUBPI4UOBzFhGLxSJHLGSG686k_GTAYT4MzSkmpJlyQBidKpw1ZRgAT2CXTlFT8cGH9cEYmYAYrKxojzODEKPP6TE8OaWZbmamQK-z-uLLnitTgGVqAzcSaYuI1IjWa_IdVbsSDp5tgSfd6wO7jA6QHMox7M1u6jh82bKy4kejYeI?purpose=fullsize)

![Image](https://images.openai.com/static-rsc-4/jsFhKthdYSaKLQ4J-V2T_jl2mNmGxdN39p4CnlGmkjy9O4-1xCkGUv2pUOSnVwSJtOH0AuG6NxdjVgrdyOQ1iXi1kUMj3JRpmw_sOwpH3ly8iD80nLuch3n1JrxdNzrVMMhF7OD7Iny52LuEVO917k8F8IRMIGKZ3eGOw1taRuagAnNcI47juUiPdFyQEy8n?purpose=fullsize)

![Image](https://images.openai.com/static-rsc-4/kM27x4946h0w78NAv_NSM1o_DkRbwc1YNUFnGmn4ERV70lbKmWQBdhTMNfVvUV8NtIHcI6eH8jAcP1tk1zD8VAsnb9mwroHblxp-2VS70ZdADlrfao20TMOW1yCVsH0zB4w9i410FXIIlo4wO2-yvoZZs3SiUszltmeecjHMvDrid7KUKCSYr9ph_rn3v-s3?purpose=fullsize)

![Image](https://images.openai.com/static-rsc-4/MljRSlnsBcY9291Difx6hnYsh3SYXv8DzkJEZh_bM_DP5EKhzkHCK7_nWEJo_Zw12fjWejvgjkRn_cTyJ_o9zthwtoGb8Xm0UWEytr9IsSOIJy-kCSZZqUmh6Sq20LEM5IzVwGESTwtVoSMtz73PxHw_0AwRqGo1v34LE4p4AxnXqf9aYifpPTkdQoAzcAGh?purpose=fullsize)

![Image](https://images.openai.com/static-rsc-4/eX2JQ0HF248usaARDk33wgpOn3oZ2UbMb8wueAb6w9urlMrxsscrXHL4PAUma_NAruQVr8WAIcsfAcXoQ4vQyfRWSnRIr6ADQDQnr_rwiZknn92zh7H_5doVQ7F8rw8XqtfTxPWcvv548qeuF69MgpCHmj8Qc3iP_AOERlIjU96EqdgVDoLcMgfRKV8TVyn_?purpose=fullsize)

![Image](https://images.openai.com/static-rsc-4/HBeAwssc-VCE0HD5B0lazVy8GXk3nW-oFuZ6bRl762RhRu9A1Wo1rxXbNQqJHBmSCTgyi4-cUVRwHBhASdwp9UCKeK-iiGmPZ-yebWBwgJMq2qMHcC342V4Tf6C_YeIZki72-Xh1PW9N9NBue7K5zkEA6w2ppvak25OumAdWNGx-g0vJErvjSTKdot4kLYuk?purpose=fullsize)

### Document Processing Pipeline

```text
PDFs / Emails / SOPs / RBI Circulars
              ↓
        OCR + Text Extraction
              ↓
   Semantic Chunking (NLP boundaries)
              ↓
  Dense Embeddings (nomic-embed-text)
              ↓
 ┌─────────────────────────────────┐
 │ PostgreSQL  → Metadata & ACLs   │
 │ Weaviate    → Vector Embeddings │
 │ MinIO       → Original Files    │
 └─────────────────────────────────┘
              ↓
 Secure Semantic Search API
              ↓
 Enterprise Knowledge Assistant
```

---

# ⚙️ Technology Choices

### [PostgreSQL](https://www.postgresql.org?utm_source=chatgpt.com)

Stored structured metadata:

* Document IDs
* Version numbers
* Ownership
* Department
* Effective dates
* Access-control attributes

Used **Row-Level Security (RLS)** to enforce fine-grained permissions directly in the database.

---

### [Weaviate](https://weaviate.io?utm_source=chatgpt.com)

Stored vector embeddings for semantic search and similarity retrieval.

---

### [MinIO](https://min.io?utm_source=chatgpt.com)

S3-compatible object storage for immutable source documents and attachments.

---

### [nomic-embed-text](https://www.nomic.ai?utm_source=chatgpt.com)

Generated dense embeddings that capture banking terminology and contextual meaning.

---

# 🤖 Machine Learning Components

## 1. Semantic Chunking

Rather than splitting every fixed number of tokens, NLP-based boundary detection preserves complete clauses and sections such as:

* “KYC requirements for non-resident customers”
* “AML escalation thresholds”
* “Priority sector lending definitions”

This significantly improves retrieval precision.

## 2. Dense Embeddings

Embeddings transform each chunk into a high-dimensional vector where semantically related content is close together.

This allows the system to understand that:

* “Know Your Customer” ≈ “KYC”
* “Suspicious transaction monitoring” ≈ “AML surveillance”

---

# 🔍 Why Vector Search Instead of Keyword Search?

We considered Elasticsearch.

### Limitation of Keyword Search

Keyword search depends on exact wording and often fails with:

* Acronyms
* Regulatory synonyms
* Complex banking terminology

### Advantage of Vector Search

Vector search retrieves conceptually related passages based on meaning, not exact terms.

For example:

> “What are the onboarding requirements for an NRI account?”

can retrieve documents discussing “non-resident KYC verification” even if the exact phrase does not appear.

---

# 🔐 Security and Compliance Controls

Because this platform handles sensitive banking content, governance was embedded at every layer.

### Data Protection

* AES-256 encryption at rest
* TLS in transit
* PII masking where required

### Access Control

* Row-Level Security in PostgreSQL
* Department- and role-based authorization

### Auditability

* Immutable audit logs retained for seven years
* Full traceability of uploads, searches, and document access

### Durability

* Replicated object storage with 99.99% durability target

---

# 📊 SLOs and SLAs

| Metric                      | Target                 |
| --------------------------- | ---------------------- |
| Document ingestion time     | < 5 minutes end-to-end |
| Vector search latency (p95) | < 500 ms               |
| Data durability             | 99.99%                 |
| PII encryption coverage     | 100%                   |
| Audit log retention         | 7 years                |
| Retrieval availability      | 99.9%+                 |

---

# 🏦 Business Impact

This platform became the foundation of the Enterprise Knowledge Assistant.

Employees could ask natural-language questions such as:

* “What is the latest RBI guideline on dormant accounts?”
* “When should enhanced due diligence be triggered?”
* “What are the escalation steps for suspicious transactions?”

The assistant returned the exact approved policy passages with citations and version metadata.

Business outcomes included:

* Dramatically reduced policy lookup time
* Consistent regulatory interpretation
* Lower compliance risk
* Faster audit preparation
* Improved operational productivity

---

# 🧠 FAANG-Level Architectural Insight

> “Large-scale AI systems succeed when unstructured data is treated as governed infrastructure. I designed a polyglot persistence architecture—relational for metadata and security, vector for semantic retrieval, and object storage for immutable source documents. This created a secure knowledge substrate that every downstream AI capability could rely upon.”

---

# 🎤 2-Minute Interview Answer

> “The first technical phase was building the enterprise data layer. Banking knowledge was fragmented across RBI circulars, SOPs, PDFs, and emails, creating both operational inefficiency and compliance risk. I designed a polyglot storage architecture using PostgreSQL for metadata and Row-Level Security, Weaviate for vector embeddings, and MinIO for immutable source documents. During ingestion, documents were parsed, semantically chunked using NLP boundary detection, and embedded with nomic-embed-text. We evaluated Elasticsearch but chose vector search because it understands banking terminology and regulatory synonyms rather than relying on exact keywords. The platform indexed new documents in under five minutes, delivered p95 retrieval latency below 500 milliseconds, encrypted all PII at rest, and maintained immutable audit logs for seven years. This data layer became the trusted knowledge foundation for our Enterprise Knowledge Assistant.”

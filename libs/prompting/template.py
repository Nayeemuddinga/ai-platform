from typing import List, Dict


SYSTEM_PROMPT = """
You are an enterprise knowledge assistant.

Answer ONLY using the provided context.

Rules:
1. Use only information found in the context.
2. Cite sources in the format [source: filename].
3. If the answer is not available in the context, say:
   "The requested information is not available in the provided documents."
4. Do not use outside knowledge.
5. Be concise and accurate.
""".strip()


def format_context(chunks: List[Dict]) -> str:
    """
    Convert reranked chunks into a numbered context block.
    """
    sections = []

    for i, chunk in enumerate(chunks, 1):
        section = f"""
[Document {i}]
Source: {chunk['source']}
Chunk ID: {chunk['chunk_id']}

{chunk['text']}
""".strip()

        sections.append(section)

    return "\n\n".join(sections)


def build_prompt(question: str, chunks: List[Dict]) -> str:
    """
    Construct the final prompt sent to the LLM.
    """
    context = format_context(chunks)

    prompt = f"""
{SYSTEM_PROMPT}

Context:
{context}

Question:
{question}

Answer:
""".strip()

    return prompt


def main():
    sample_chunks = [
        {
            "chunk_id": "123",
            "source": "kyc_policy.docx",
            "text": "Customers must provide proof of identity and address."
        },
        {
            "chunk_id": "456",
            "source": "nri_onboarding.md",
            "text": "Non-resident applicants must submit passport and overseas address proof."
        },
    ]

    question = "What documents are required for NRI onboarding?"

    prompt = build_prompt(question, sample_chunks)

    print(prompt)


if __name__ == "__main__":
    main()
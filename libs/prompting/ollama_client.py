import os

from dotenv import load_dotenv
import ollama

load_dotenv()

MODEL_NAME = "mistral:7b-instruct"


class OllamaClient:
    def __init__(self, model_name: str = MODEL_NAME):
        self.model_name = model_name

        # Read host from .env
        self.host = os.getenv("OLLAMA_HOST", "http://192.168.0.100:11434")

        print(f"Connecting to Ollama at: {self.host}")
        print(f"Using model: {self.model_name}")

        # Create client explicitly with host
        self.client = ollama.Client(host=self.host)

    def generate(self, prompt: str) -> str:
        response = self.client.generate(
            model=self.model_name,
            prompt=prompt,
            options={
                "temperature": 0.0,
            },
        )

        return response["response"].strip()


def main():
    prompt = """
Answer the question using only the context.

Context:
KYC requires proof of identity and address.

Question:
What is required for KYC?

Answer:
""".strip()

    client = OllamaClient()
    answer = client.generate(prompt)

    print("\nGenerated Answer:")
    print(answer)


if __name__ == "__main__":
    main()
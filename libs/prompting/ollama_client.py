from libs.config import settings
import ollama
import time
# Load .env and override any shell variables

MODEL_NAME = settings.ollama_model


class OllamaClient:
    def __init__(self, model_name: str = MODEL_NAME):
        self.model_name = model_name

        # Load Ollama host from environment
        self.host = settings.ollama_host

        print(f"Connecting to Ollama at: {self.host}", flush=True)
        print(f"Using model: {self.model_name}", flush=True)

        # Timeout configuration
        self.timeout_seconds = settings.ollama_timeout_seconds

        print(
            f"Ollama timeout: {self.timeout_seconds} seconds",
            flush=True,
        )

        # Create Ollama client
        self.client = ollama.Client(
            host=self.host,
            timeout=self.timeout_seconds,
        )

        # Circuit breaker configuration
        self.failure_threshold = settings.ollama_failure_threshold
        self.cooldown_seconds = settings.ollama_cooldown_seconds

        # Circuit breaker runtime state
        self.consecutive_failures = 0
        self.circuit_open_until = 0.0

        print(
            f"Circuit breaker: "
            f"threshold={self.failure_threshold}, "
            f"cooldown={self.cooldown_seconds}s",
            flush=True,
        )

    def generate(self, prompt: str) -> str:
        """
        Generate text using Ollama with:
        - timeout protection
        - automatic retries
        - circuit breaker
        """

        # Check whether the circuit breaker is open
        now = time.time()

        if now < self.circuit_open_until:
            remaining = int(self.circuit_open_until - now)
            raise RuntimeError(
                f"Ollama circuit breaker is open. "
                f"Retry after {remaining} seconds."
            )

        # Retry configuration
        max_retries = 3
        retry_delay_seconds = 2

        for attempt in range(1, max_retries + 1):
            try:
                print(
                    f"Generating with model '{self.model_name}' "
                    f"(attempt {attempt}/{max_retries})",
                    flush=True,
                )

                response = self.client.generate(
                    model=self.model_name,
                    prompt=prompt,
                    options={
                        "temperature": 0.0,
                    },
                )

                # Reset circuit breaker on success
                self.consecutive_failures = 0
                self.circuit_open_until = 0.0

                return response["response"].strip()

            except Exception as e:
                print(
                    f"Ollama request failed on attempt "
                    f"{attempt}: {e}",
                    flush=True,
                )

                # Track consecutive failures
                self.consecutive_failures += 1

                # Open the circuit if failures exceed threshold
                if self.consecutive_failures >= self.failure_threshold:
                    self.circuit_open_until = (
                        time.time() + self.cooldown_seconds
                    )

                    print(
                        f"Circuit breaker opened for "
                        f"{self.cooldown_seconds} seconds",
                        flush=True,
                    )

                # Re-raise after final retry
                if attempt == max_retries:
                    raise

                # Wait before retrying
                time.sleep(retry_delay_seconds)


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
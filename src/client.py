"""openai>=1.x client against a local Ollama server.

Protocol as in the paper / upstream APIServer.send_chat:
system message "You are a helpful assistant.", everything in one user message
(traditional format), temperature 1.0 (OpenAI default, here explicit),
top_p=0.95, max_tokens=1024 (upstream code values).

Context safety (no tiktoken): the served model has num_ctx=8192 baked in;
after each call we read usage.prompt_tokens and ABORT the run if
prompt_tokens + max_tokens > num_ctx (possible truncation/shifting).
"""
import time

from openai import OpenAI

NUM_CTX = 8192
MAX_TOKENS = 1024


class ContextOverflowError(RuntimeError):
    pass


class LocalChat:
    def __init__(self, model: str, base_url: str = "http://localhost:11434/v1"):
        self.model = model
        self.client = OpenAI(base_url=base_url, api_key="ollama")

    def send(self, workload: str, seed: int):
        messages = [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": workload},
        ]
        t0 = time.time()
        resp = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=1.0,
            top_p=0.95,
            max_tokens=MAX_TOKENS,
            seed=seed,
        )
        duration = time.time() - t0
        usage = resp.usage
        if usage.prompt_tokens + MAX_TOKENS > NUM_CTX:
            raise ContextOverflowError(
                f"prompt_tokens={usage.prompt_tokens} + max_tokens={MAX_TOKENS} "
                f"> num_ctx={NUM_CTX}; aborting to avoid truncated context")
        return {
            "response_text": resp.choices[0].message.content,
            "prompt_tokens": usage.prompt_tokens,
            "completion_tokens": usage.completion_tokens,
            "model": resp.model,
            "duration_s": round(duration, 3),
        }

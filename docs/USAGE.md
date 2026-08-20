# disputeguard — Usage Reference

## Installation

```bash
pip install disputeguard              # rules-only mode works with no extras
pip install disputeguard[openai]      # + OpenAIProvider
pip install disputeguard[anthropic]   # + AnthropicProvider
# OllamaProvider needs no extra — it's a plain HTTP call via httpx (a core dependency)
```

## Library API

### `check_evidence(*, reason_code, deadline, evidence, provider=None) -> DisputeReport`

- `reason_code`: one of `"10.4"`, `"13.1"`, `"13.3"`, `"13.6"`, `"12.6.1"`, `"13.7"`.
- `deadline`: `"YYYY-MM-DD"` representment deadline.
- `evidence`: `dict[str, str]` mapping evidence-slot names to their text
  content (see `criteria.py`'s `required_slot` field for the slot names each
  reason code expects).
- `provider`: `None` for rules-only mode, or an instance of `OpenAIProvider`,
  `AnthropicProvider`, `OllamaProvider`, or your own `Provider` implementation.

Returns a `DisputeReport`:

```python
@dataclass(frozen=True)
class DisputeReport:
    verdict: str          # "ready" | "weak" | "missing-required"
    score: int             # 0-100
    criteria: list[CriterionResult]
    action_items: list[str]
```

### `acheck_evidence(...)` — same signature, `await`-able, uses each
provider's `ajudge()`.

## CLI

```bash
disputeguard check <evidence.json> --reason-code <code> --deadline <YYYY-MM-DD> [--json]
```

- Prints human-readable output when run in a terminal, JSON automatically
  when the output is piped (or with `--json` explicitly).
- The CLI currently runs in rules-only mode only; wire a provider into your
  own script via the library API for LLM-judged results.

## Writing your own Provider

```python
from disputeguard.models import Criterion, JudgeResult

class MyProvider:
    def judge(self, criterion: Criterion, evidence_text: str) -> JudgeResult:
        ...

    async def ajudge(self, criterion: Criterion, evidence_text: str) -> JudgeResult:
        ...
```

Anything implementing both methods satisfies the `Provider` protocol.

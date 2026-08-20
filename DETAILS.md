# disputeguard — Design Details

## Why this exists

Chargeback dispute-evidence quality checking is currently a paid-SaaS-only
space (Stripe Smart Disputes, Chargeflow, Lorikeet, Fini) — verified via
research at design time, no open-source tool does this. Judging whether
evidence *content* is sufficient (not just present) genuinely requires
language understanding, which is why this isn't just a form validator.

## Architecture — three layers, in order

1. **Deterministic gate** (`gate.py`) — no LLM, no network call. Checks the
   reason code is supported, the representment deadline hasn't passed, and
   each required evidence slot has content. Empty slots are reported
   `missing` immediately and never reach the LLM layer.
2. **Criteria checklists** (`criteria.py`) — paraphrased, original summaries
   of what each Visa reason code's evidence should demonstrate, built from
   publicly available dispute-guide descriptions. Not verbatim Visa
   rulebook text.
3. **LLM judgment layer** (`judge.py` + `providers/`) — for every criterion
   that passed the gate, a pluggable `Provider` judges content sufficiency:
   `met`, `partial`, or `missing`, with a one-sentence reasoning. Built-in
   providers: OpenAI, Anthropic, Ollama (free/local), and `FakeProvider`
   (scripted, used throughout the test suite).

## Scoring and verdict

- Score: average of each criterion's status (`met`=1.0, `partial`=0.5,
  `missing`=0.0) as a percentage.
- Verdict: `missing-required` if the deadline has passed or any criterion is
  `missing`; `weak` if any criterion is `partial`; `ready` otherwise.

## Package layout

Uses the standard Python **src-layout**:

```
disputeguard/
  src/disputeguard/   # importable package
  tests/              # test suite (mirrors src/disputeguard structure)
  examples/           # copy-pasteable integration snippets
  docs/               # usage reference
```

## Testing

- `gate.py`/`criteria.py`: pure-function unit tests, no mocking.
- `judge.py`/`core.py`: tested exclusively against `FakeProvider` — fully
  deterministic, no network calls, safe for CI.
- Real provider adapters: covered by `tests/integration/`, skipped unless
  the relevant API key (or a local Ollama instance) is present. Run manually
  before a release, not part of the default CI gate.

## Explicitly out of scope for v0.1

- Mastercard, Amex, Discover.
- Auto-drafting the dispute rebuttal letter itself.
- Any direct network/API integration for auto-submission to Visa.

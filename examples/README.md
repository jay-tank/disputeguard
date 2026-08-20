# disputeguard examples

- `sample_evidence.json` — a sample evidence bundle for reason code `10.4`
  with one missing field, for trying the CLI immediately:

  ```bash
  disputeguard check examples/sample_evidence.json --reason-code 10.4 --deadline 2099-01-01
  ```

- `fastapi_webhook.py` — a FastAPI endpoint that checks evidence quality as
  part of a dispute-intake webhook, before the merchant submits to Visa.
- `django_view.py` — the same pattern as a Django view.

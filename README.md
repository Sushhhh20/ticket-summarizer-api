# Ticket Summarizer

A FastAPI endpoint that turns a support ticket into a one-sentence summary. Pydantic checks the request and the model's JSON separately. The server keeps the original ticket ID and sends only the text to the model.

## Run locally

Use Python 3.10+ in a virtual environment. From the project folder run

```sh
python -m pip install -r requirements.txt
python -m pytest -q
python -m uvicorn main:app --reload
```

Open http://127.0.0.1:8000/docs or send a POST request in Postman to http://127.0.0.1:8000/summarize-ticket with a raw JSON body.

```json
{"ticket_id":"T-101","text":"I paid twice. Please refund the extra charge."}
```

Example model response from the endpoint

```json
{"ticket_id":"T-101","summary":"Customer requests a refund for a duplicate charge.","fallback_used":false}
```

Set OPENAI_API_KEY in your environment before starting the server to enable live summaries. OPENAI_MODEL is optional and defaults to gpt-4o-mini. Keep credentials out of Git. Use synthetic tickets for demos. With no key, a provider failure, or invalid model output, the endpoint returns the first 180 characters or fewer of whitespace-normalized ticket text, including any truncation mark. The fallback is an excerpt and may contain sensitive text.

## Tests

The tests mock the model so they run offline. They check one successful request and three edge cases.

| Edge case | Expected behavior |
| --- | --- |
| Whitespace-only text | HTTP 422 before calling the model |
| Missing ticket_id | HTTP 422 before calling the model |
| Malformed model JSON | HTTP 200 with the original ID, an excerpt and fallback_used set to true |

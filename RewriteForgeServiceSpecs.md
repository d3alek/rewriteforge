# ⭐ “RewriteForge” Service

### Objective

Create a small **RewriteForge** service that turns plain text into a *new* style— for example “pirate”, “haiku”, or “formal”. A lightweight LLM call (or stub) does the rewriting and the service responds with both the original and transformed text.

**Time-box:** about **4 hours**. When the time is up, push what you have and note next steps in the README.

> The idea is to have a practical conversation about your craftsmanship—technological choices, engineering excellence, mindset, and approach.
> 
> 
> **Consider this a pull-request review.**
> 

---

## 1 · Core Requirements

| # | Endpoint | Details |
| --- | --- | --- |
| 1 | **POST `/v1/rewrite`** | { "text": "<string>", "style": "<pirate | haiku | formal>" } |
|  |  | If `style` is missing, default to `"formal"`. Reject unknown styles with **400**. Reject body sizes > 5 000 chars. |
| 2 | **LLM Adapter** | Hide model calls behind an interface so the service can switch between OpenAI, Anthropic, or a local mock. Provide a **local stub** (e.g., wraps text in `[*pirate*] …`) when no API key is set. |
| 3 | **Health Check** | `GET /health` → **200** & `{ "status": "ok" }` for container probes. |

---

## 2 · Quality Baseline (must-haves)

- **Project layout** – separate HTTP layer, business logic, LLM adapter.
- **Config & secrets** – all via environment variables (`PORT`, `LLM_API_KEY`, etc.).
- **Tests** – at least four unit tests (include one cache-hit case) **plus** one integration test for `/v1/rewrite`.
- **Lint / format** – idiomatic tool for your language (e.g., Ruff, ESLint, gofmt).
- **Container** – a Dockerfile that builds and runs the service with one command.

---

## 3 · Stretch Goals (pick **≤ 2**)

1. **Caching** – in-memory or Redis; identical `(text, style)` bypasses another LLM call.
2. **Async Queue Mode** – `POST /v1/rewrite/submit` returns a job ID; `GET /v1/rewrite/result/:id` polls for completion.
3. **Streaming** – return the rewritten text as an SSE or chunked stream as tokens arrive.
4. **Simple E2E Test** – script spins the container, sends a request, asserts the response.
5. **Observability** – request logging plus a counter metric for “cache hit vs. miss”.

---

## 4 · Deliverables

1. **Roadmap e-mail before coding** – send us your solution architecture plans of how you plan to solve this so we sync it. Also any open questions. 
2. **GitHub mono-repository** containing the service.
3. **README** that explains:
    - How to run locally (`docker compose up` or similar)
    - How to run tests and linter
    - Design decisions and what you’d tackle next with more time

> Please e-mail us a link to a GitHub MONOrepository when you feel ready.
> 

---

*Aim for a minimal, production-shaped slice rather than a feature-complete system.*
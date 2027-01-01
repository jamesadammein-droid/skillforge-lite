---
name: api-design-review
description: Review an HTTP or RPC API design before implementation or release — resources and naming, methods and status codes, idempotency, pagination, filtering, error shapes, versioning, compatibility, auth scoping, rate limits, observability, and documentation. Use when designing endpoints, reviewing an OpenAPI diff, or auditing an existing API surface.
---

# API design review

An API is a contract. Review it for clarity, consistency, safety, and how it
will evolve without breaking clients. Prefer boring, predictable conventions
over clever endpoints.

## When to use

- Designing new endpoints, RPC methods, webhooks, or a public SDK surface.
- Reviewing an OpenAPI/proto/schema diff or a PR that changes requests/responses.
- Auditing an existing API for inconsistencies, missing limits, or breaking
  risks.
- Planning a breaking change and its versioning/deprecation path.

For a deep security review, pair with
`skills/engineering/security-basics-review/SKILL.md`. For schema changes behind
the API, use `skills/engineering/db-migration-safety/SKILL.md`. For prose docs,
use `skills/writing/technical-writing/SKILL.md`.

## 1. Model the resource and contract

- Identify the client use cases and the data each needs; avoid exposing raw
  database tables by accident.
- Resources are nouns (`/orders`, `/users/{id}`), collections and members;
  actions that don't fit CRUD can be explicit sub-resources or RPC-style
  endpoints with clear names (`POST /orders/{id}/cancel`), used consistently.
- Consistent naming and casing across paths, query parameters, JSON fields, and
  enums. Choose one convention per API.
- Decide which data is server-generated vs client-supplied (never trust
  client-supplied IDs, prices, roles, timestamps, or ownership fields unless the
  spec explicitly allows them).

## 2. Methods, status codes, and semantics

| Concern | Check |
| --- | --- |
| Methods | `GET` reads without side effects; `POST` creates or acts; `PUT` replaces; `PATCH` partially updates; `DELETE` removes. No state changes on `GET`/`HEAD`. |
| Status codes | `200`/`201`/`204` for success; `400` validation; `401` unauthenticated; `403` forbidden; `404` missing or intentionally hidden; `409` conflict; `412` precondition; `422` semantic validation (if used consistently); `429` throttled; `5xx` only for genuine server faults. |
| Idempotency | `PUT`/`DELETE` idempotent by definition; unsafe retryable `POST` (payments, orders, webhooks) accepts an idempotency key with documented replay behavior and retention. |
| Concurrency | Optimistic concurrency (`ETag`/`If-Match` or version field) for edits that can clobber each other. |
| Async work | Long-running operations return `202` + status resource or job ID; document polling/webhooks and terminal states. |
| Batch operations | Define partial failure semantics explicitly (per-item errors, HTTP status, retry behavior). |

Avoid endpoints that return `200` with `{"success": false}` for errors, or
`404` with a stack trace.

## 3. Collections, pagination, and filtering

- Use one pagination style consistently: cursor-based for large/changing
  collections, offset/limit only for small stable sets or explicit page jumps.
- Return a stable sort order (default and tie-breaker) and tell clients how to
  request another page (`next_cursor` / `Link` header).
- Bound `limit` (default and maximum); reject unreasonable values with a clear
  error.
- Filtering/sorting parameters are documented, validated, and indexed where
  needed; unknown parameters are either rejected or explicitly ignored — choose
  one policy.
- Search/query endpoints state matching behavior and relevance expectations.

## 4. Errors

Use one error envelope across the API (RFC 9457 Problem Details is a good
default):

```json
{
  "type": "https://example.com/problems/validation-error",
  "title": "Validation failed",
  "status": 422,
  "detail": "Field 'email' is not a valid address.",
  "errors": [{"field": "email", "code": "invalid_format", "message": "…"}],
  "request_id": "req_01H…"
}
```

Check:

- Machine-readable stable `code`/`type` plus human-readable message; no secrets,
  stack traces, SQL, or internal identifiers leaked.
- Field-level validation errors identify the field and the rule.
- `request_id`/correlation ID echoed and logged for support.
- Error shapes stay consistent across REST, webhooks, and async jobs.

## 5. Compatibility and versioning

- List every breaking change in the diff: removed/renamed fields, changed types,
  new required request fields, changed defaults, stricter validation, status
  code changes, auth changes.
- Prefer additive evolution: optional request fields, new response fields
  (clients must ignore unknown fields — say so in docs), deprecation before
  removal.
- Have an explicit versioning strategy (URL major version, media type, or
  date-based header) and a deprecation policy with timeline and
  `Deprecation`/`Sunset` headers where applicable.
- Old clients keep working through the transition; don't silently change enum
  meanings.

## 6. Auth, authorization, and abuse limits

- Authentication scheme clear (token/session/API key/mTLS); tokens scoped and
  expiring.
- Authorization checked on every endpoint at resource level (ownership/tenant/
  role), not just route level; return `404` vs `403` consistently to avoid
  leaking resource existence.
- Rate limits documented and enforced per user/API key/IP as appropriate, with
  `429` + `Retry-After`; consider quotas and burst limits.
- CORS, CSRF, and cookie settings appropriate for browser clients.
- Webhooks: signed payloads, timestamp tolerance/replay protection, retry
  schedule, and deduplication guidance.

## 7. Observability and docs

- Request IDs, structured logs, metrics (latency, error rate, saturation), and
  audit logs for sensitive mutations.
- OpenAPI/proto schema is the source of truth or is verified against
  implementation; examples are valid and tested.
- Docs state auth, idempotency, pagination, errors, limits, deprecation policy,
  and a changelog for public APIs.

## Output format

1. **Summary** — what was reviewed and the overall verdict (ready / changes
   needed).
2. **Findings table** — severity (blocking/should/nit), endpoint/field, issue,
   concrete recommendation.
3. **Suggested contract** — corrected endpoint signatures, status codes, error
   envelope examples, or schema diff.
4. **Compatibility notes** — breaking changes, migration/deprecation plan.
5. **Open questions** — product/security decisions the author must confirm.

## Avoid

- Designing endpoints around UI screens instead of resources and use cases.
- Inconsistent naming, pagination, or error shapes between endpoints.
- Exposing internal IDs, stack traces, or raw database errors.
- Unbounded lists, missing rate limits, or unsafe retry semantics.
- Breaking existing clients without a version or migration path.
- Treating OpenAPI docs as optional or letting them drift from behavior.

## Done when

- Every endpoint has clear inputs, outputs, status codes, and error cases.
- Authz, limits, idempotency/concurrency, and pagination are addressed where
  relevant.
- Breaking changes have an explicit compatibility/deprecation plan.
- Findings are prioritized with concrete recommendations.

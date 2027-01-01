---
name: security-basics-review
description: Perform a defensive, code-level security review of a change — secrets handling, authentication and authorization, input validation and injection, output encoding, SSRF, file uploads, session and cookie settings, CORS/CSRF, sensitive data in logs, dependency and supply-chain risks, and safe error responses. Use when reviewing code that touches auth, user data, payments, uploads, external requests, or infrastructure config.
---

# Security basics review

A pragmatic defensive review for everyday application code. You are looking for
realistic ways the change could be abused, then recommending concrete fixes and
tests. This is **not** a penetration test and does not authorize testing systems
you do not own.

## Safety boundaries

- Work only on code, configuration, and test environments you are authorized to
  review. Do not send attacks to live systems, enumerate real users, or access
  data that isn't yours.
- Do not produce weaponized exploit code, malware, or evasion techniques.
  Demonstrate impact with a minimal, safe proof of concept (for example a
  failing test with a dummy payload) when needed.
- If you find a credible vulnerability, report it privately to the maintainers
  first. Do not paste secrets, tokens, or personal data into issues, chat, or
  commits. If a secret is exposed, treat it as compromised and recommend
  rotation — not just deletion from the diff.
- When unsure whether an action is safe, choose the read-only path and ask.

## When to use

- A PR changes authentication, authorization, sessions, passwords, or tokens.
- Code accepts user input and builds queries, commands, HTML, URLs, file paths,
  templates, or headers.
- A change adds uploads, webhooks, external HTTP calls, redirects, or
  integrations.
- Configuration changes affect CORS, cookies, CSP, TLS, IAM, storage buckets,
  or secrets.
- You want a routine security pass before release.

For general review use `skills/engineering/code-review-checklist/SKILL.md`. For
API contract design use `skills/engineering/api-design-review/SKILL.md`. For
dependencies as the main subject use
`skills/engineering/dependency-upgrade/SKILL.md`.

## Review workflow

1. **Map the trust boundary.** What input crosses from untrusted to trusted
   (HTTP params/headers/body, files, webhooks, third-party APIs, LLM output,
   uploaded data, queue messages)? Who is the actor, and what are they allowed
   to do?
2. **Trace the data flow.** For each untrusted input, follow it to every sink:
   database, shell, filesystem, HTML/attribute/URL, template, HTTP client,
   redirect, log, email, queue. Check the control at each sink.
3. **Check authn/authz on every path.** Verify a route is not just logged-in
   but allowed to act on *this* resource (object-level/tenant-level checks).
   Look for IDOR patterns: client-supplied IDs used directly in lookups or
   updates without ownership verification. Check admin/internal endpoints,
   background jobs, GraphQL resolvers, and bulk operations too.
4. **Check secrets and config.** No hardcoded keys, tokens, passwords, private
   URLs, or real user data in source, tests, fixtures, logs, or CI config.
   Secrets come from an approved secret store/env var, are scoped, rotated, and
   never exposed to the client bundle. Debug flags and verbose errors are off in
   production.
5. **Check input handling and injection.** Validate input at the boundary using
   allowlists for shape, type, length, range, and encoding. Use parameterized
   queries/ORM bindings for SQL/NoSQL; avoid string-built queries and dangerous
   operators (`$where`, raw fragments). Never pass untrusted data to a shell,
   `eval`, dynamic `require`/import, template engines without escaping, or
   deserializers that allow arbitrary classes/objects.
6. **Check output and browser boundaries.** Escape contextual to output type
   (HTML text, attribute, JS, CSS, URL). Prefer frameworks' safe APIs over
   `innerHTML`/`dangerouslySetInnerHTML`; sanitize any required rich HTML with
   a maintained allowlist sanitizer. Set a restrictive CSP where practical.
   Validate redirect targets against an allowlist to prevent open redirects.
7. **Check SSRF and outbound requests.** Any user-controlled URL host, port, or
   scheme is suspect. Restrict to allowed schemes/hosts where possible; block
   link-local, loopback, and cloud metadata addresses; disable automatic
   redirects or re-validate each hop; apply timeouts and response size limits.
8. **Check uploads and file handling.** Validate content type by sniffing, not
   by extension/header alone; enforce size limits; generate safe stored
   filenames; store outside the web root or in object storage; serve with safe
   `Content-Type`/`Content-Disposition`; never execute uploaded content; scan
   or sandbox where appropriate.
9. **Check sessions, cookies, CSRF, and CORS.** Cookies use `HttpOnly`,
   `Secure`, `SameSite` where appropriate; session IDs rotate on login/privilege
   change and invalidate on logout. State-changing browser requests have CSRF
   protection (SameSite + token/fetch-metadata checks). CORS allows only known
   origins with needed methods/headers — never reflect arbitrary origins with
   credentials. Auth tokens are not put in URLs or logs.
10. **Check error handling and logging.** Responses do not leak stack traces,
    SQL, internal hostnames, file paths, or whether a user exists. Logs capture
    security events (login failures, permission denials) without passwords,
    tokens, full card numbers, or unnecessary PII. Log injection is prevented
    (structured logging).
11. **Check dependencies and supply chain.** New packages are justified,
    maintained, pinned/locked, and free of suspicious install scripts. Don't
    pipe remote installer scripts into a shell unverified. Check for known
    advisories in the lockfile.
12. **Check abuse controls.** Rate limits on login, password reset, OTP, signup,
    search, and expensive endpoints; generic responses to prevent account
    enumeration; account lockout/backoff designed to resist abuse without
    enabling lockout DoS.

## Quick reference: risky sink → safe pattern

| Sink | Risk | Safe pattern |
| --- | --- | --- |
| SQL/NoSQL query | Injection | Parameterized queries/bindings; allowlist columns/operators |
| HTML rendering | XSS | Auto-escaping templates; sanitize rich HTML; CSP |
| OS command | Command injection | Avoid shell; use `execFile`/argument arrays; allowlist |
| Filesystem path | Path traversal | Resolve + verify inside allowed base dir; no user path segments |
| Outbound HTTP | SSRF | Allowlist hosts/schemes; block internal IP ranges; no auto-redirect |
| Template/render | SSTI | Do not compile user input as templates; sandbox + allowlist |
| Redirect/return URL | Open redirect | Relative paths only or allowlisted hosts |
| File upload | RCE/hosting abuse | Content sniffing, size limits, random names, non-executable storage |

## Finding format

Report each finding with:

- **Title** — e.g. "Order lookup trusts client-supplied `userId`".
- **Severity** — Critical (direct takeover/data breach), High (auth bypass,
  injection, exposed secrets), Medium (needs conditions/preconditions),
  Low (hardening/info).
- **Location** — file:line or endpoint/handler.
- **Scenario** — who could do what, with preconditions; minimal safe proof of
  concept if useful.
- **Fix** — the concrete code/pattern change, including tests to add.
- **Verification** — how to confirm the fix (test case with benign payload,
  config check).

Order by severity. Include a short "checked and found fine" list and state
what you did not review.

## Common false confidence

- "We use an ORM" — raw fragments and unsafe operators still inject.
- "It's an internal endpoint" — internal networks and metadata services are
  high-value SSRF targets.
- "The frontend hides the button" — authorization must be enforced server-side.
- "The token is in a cookie" — check `HttpOnly`/`Secure`/`SameSite`, CSRF, and
  session rotation.
- "We escape it" — verify escaping matches the exact sink context.
- "It's just a log line" — logs leak secrets and PII and are often widely
  readable.

## Done when

- Trust boundaries and each untrusted input → sink path are reviewed.
- Authz, secrets, injection, browser boundaries, SSRF/uploads, session/CORS/CSRF,
  errors/logs, dependencies, and abuse controls are covered where relevant.
- Findings have severity, location, scenario, concrete fix, and verification.
- No secrets or exploit code are exposed in the report.

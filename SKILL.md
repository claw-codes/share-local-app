---
name: share-local-app
description: Turn any local HTTP web app or API into a verified, beginner-friendly sharing link, explaining NATAPP and Cloudflare Quick Tunnel tradeoffs and helping the user choose the right provider. Use when a user asks to share localhost, create an external preview link, configure NATAPP or cloudflared, troubleshoot tunnel errors such as 403/502/1033, or verify that another network can reach a local project.
---

# Share Local App

Create a working public link with minimal user effort. Prefer evidence over configuration assumptions and never report success until the local service, tunnel connector, public page, and important API paths have all been checked.

## User experience rules

- Reply in the user's language and explain choices without tunnel jargon.
- Assume the user has never heard of tunneling, ports, proxies, hosts, DNS, tokens, or HTTPS certificates. Use everyday language first; put the technical term in parentheses only when it helps the user recognize a label on a website.
- Do not use words such as "expose", "public entrypoint", "connector", "reverse proxy", or "public tunnel" in user-facing guidance without immediately explaining what they mean.
- Prefer "make a temporary sharing link so other people can open the website running on your computer" over "expose the local service".
- Explain every value the user must provide: for example, describe a NATAPP `Authtoken` as "the connection code shown in NATAPP's My Tunnels page" before showing the technical name.
- Discover facts from the project and runtime before asking questions.
- Ask one short group of only the missing, blocking questions.
- When the user has not named a provider, show both supported choices and get their selection before installing or starting a tunnel.
- Change the smallest possible amount of application configuration.
- Keep credentials and downloaded binaries out of version control.
- Prefer reversible changes, captured logs, PID files, and explicit stop/restart commands.
- Never claim worldwide or mainland-China reachability from a same-machine test alone.

## Collect the minimum required state

Determine these values, automatically where possible:

1. Local entry URL, such as `http://127.0.0.1:5173`.
2. Expected public paths, especially `/`, `/api/health`, or the app's primary API route.
3. Visitor region: mainly mainland China or elsewhere.
4. Whether HTTPS is mandatory.
5. Whether the user already has a NATAPP `Authtoken`.
6. Whether exposing the service is safe: no private admin panel, shell, database, secrets, or unauthenticated sensitive data.

Inspect manifests, framework configs, running processes, listening ports, and existing logs. Use:

```text
python scripts/tunnel_helper.py discover
```

If multiple candidates work, show their page titles/statuses and ask which one to expose. For a frontend that already proxies `/api` to a backend, expose only the frontend entrypoint.

## Select the provider

Do not silently choose Cloudflare, NATAPP, or switch between them. If the user has not explicitly selected a provider in the current request, present this compact comparison and ask them to choose before downloading or launching anything:

| Choice | Best for | Advantages | Tradeoffs / requirements |
| --- | --- | --- | --- |
| **NATAPP** | Recipients mainly in mainland China | Usually better domestic reachability; can provide a more suitable domestic route | Requires a NATAPP account, a Web tunnel, and an `Authtoken`; free tunnels may be HTTP-only; HTTPS commonly requires `VIP_1` or higher |
| **Cloudflare Quick Tunnel** | Fast temporary previews, especially outside mainland China | Free temporary HTTPS; no account, token, or custom domain | Random URL changes after restart; no availability guarantee; mainland-China access may fail or show Error 1033; not for production |

Give a recommendation after the table, but keep it distinct from the choice:

- Recommend **NATAPP** when visitors are mainly in mainland China or the user already has a NATAPP tunnel/token.
- Recommend **Cloudflare Quick Tunnel** when zero-account setup and free temporary HTTPS matter most, especially for visitors outside mainland China.
- If HTTPS and mainland-China reliability are both mandatory, explain that free NATAPP may not satisfy HTTPS and Cloudflare may not satisfy domestic reliability; ask whether the user accepts paid NATAPP or the Cloudflare reliability tradeoff.

End with one direct prompt in the user's language, for example: `Choose: 1) NATAPP; 2) Cloudflare Quick Tunnel.`

If the user already named a provider, do not ask again. Briefly restate its decisive tradeoff and proceed. Never infer consent merely because one client is already installed or easier to launch.

### Beginner-facing choice message

Before showing provider names, explain the goal in one plain sentence: the website currently works only on this computer, so a sharing service is needed to create a link that other phones and computers can open. Also say that the computer, local app, and sharing program must stay running while the link is in use.

Use a message shaped like this, translated naturally into the user's language and filled with discovered values:

```text
I found your app and confirmed that it opens normally on this computer:

- Page: http://127.0.0.1:5173 (working)
- Data service: http://127.0.0.1:8000 (working)

The page already knows how to reach the data service, so you only need to share one link.

Right now, these addresses work only on your own computer. To let another person open the app on their phone or computer, I can use a temporary sharing service. It will give you a new link such as https://example.com. Your computer and this project must remain running while others use it.

Choose one:

1. NATAPP - recommended when the people opening the link are mainly in mainland China.
   - Advantage: usually easier to open from mainland China.
   - You need: a NATAPP account and the connection code from its "My Tunnels" page (called Authtoken).
   - Note: the free plan may provide only an http:// link. HTTPS usually costs money.

2. Cloudflare Quick Tunnel - recommended when you want the quickest free HTTPS link.
   - Advantage: no account or connection code is needed, and the link starts with https://.
   - Note: it may be unreliable in mainland China, and restarting it creates a different link.

Safety reminder: anyone who gets this link can [plain description of actual actions]. Do not post it publicly unless that is acceptable.

Reply with 1 or 2. If you are unsure, tell me where the visitors are located and whether the link must start with https://.
```

Do not show HTTP status codes such as `200`, framework internals such as "the frontend proxies `/api`", or phrases such as "only expose the frontend entrypoint" in the initial choice message. Convert them to outcomes such as "working" and "you only need to share one link." Keep technical evidence for a short optional details section or troubleshooting.

### HTTPS decision

- NATAPP free Web tunnels may be HTTP-only. If NATAPP HTTPS is mandatory, guide the user to a `VIP_1` or higher tunnel and its HTTPS switch.
- Cloudflare Quick Tunnel supplies HTTPS without an account, but its URL is temporary and mainland-China access can be unreliable.
- Never imply that adding a local certificate fixes missing provider-side HTTPS.

Read [references/natapp.md](references/natapp.md) before configuring NATAPP. Read [references/cloudflare.md](references/cloudflare.md) before configuring Cloudflare.

## Execute the workflow

### 1. Prove the local service

Request the local root and every decisive API/health path. Fix local failures before installing tunnel software. Record exact URLs and status codes.

From a developer perspective, expose the layer that owns the complete user flow. A browser frontend normally needs relative API requests or a functioning local reverse proxy; do not expose a backend alone when the requested experience is the frontend.

### 2. Check exposure risk

Explain concretely what recipients will be able to do. For an unauthenticated CRUD app, state that anyone with the link can read and modify shared data. Require explicit confirmation before exposing admin consoles, private files, or other sensitive surfaces. Do not expose shell, database, RDP, or similar non-HTTP services with this skill.

### 3. Install only from official sources

Detect OS and CPU architecture. Reuse a suitable installed client. Otherwise download from the official provider reference, verify that the artifact matches the platform, and avoid uninspected `curl | sh` or `irm | iex` execution.

### 4. Protect runtime state

Create a project-local ignored runtime directory such as `.share-local-app/` containing logs, PID files, downloaded clients, and secret config. Add it to `.gitignore` before writing secrets.

Never include a token in:

- tracked files;
- generated documentation;
- assistant summaries;
- reusable scripts/assets;
- debug output when redaction is possible.

### 5. Start a persistent connector

Do not leave the connector attached only to a bounded tool call. Prefer a user-visible terminal for an interactive preview, an OS service when requested, or the bundled detached runner:

```text
python scripts/run_detached.py start \
  --pid-file .share-local-app/tunnel.pid \
  --log-file .share-local-app/tunnel.log \
  --cwd <project> -- <provider command...>
```

Check it afterward:

```text
python scripts/run_detached.py status --pid-file .share-local-app/tunnel.pid
```

### 6. Extract the current URL

- NATAPP: read the local port-4040 inspection page and its `PublicUrl`/`Forwarding` value.
- Cloudflare: parse the client log after the Quick Tunnel creation banner.

Use `scripts/tunnel_helper.py extract` when useful. Never reuse a stale random URL after a connector restart.

### 7. Apply scoped application fixes

Test first, then change one variable at a time. Read [references/troubleshooting.md](references/troubleshooting.md) for framework-specific fixes and the error matrix.

Common examples:

- Vite `403`: allow only `.natappfree.cc`, `.mynatapp.cc`, or `.trycloudflare.com` as applicable.
- Frontend `/api` `502`: verify the backend, port, proxy target, and IPv4/IPv6 address family.
- Cross-origin API failure: prefer same-origin frontend proxying; otherwise add the exact public origin to backend CORS.

### 8. Verify in layers

Require all applicable layers:

1. Local root works.
2. Local API/health path works.
3. Connector process persists.
4. Provider logs show ready/registered state.
5. Public DNS resolves after a bounded 30-90 second retry window.
6. Public root works.
7. Public API/health path works.
8. A second network/region test supports the target audience claim.

Run:

```text
python scripts/tunnel_helper.py verify \
  --url <public-url> --path /api/health
```

The helper labels its result `current_machine_only`; do not overstate that evidence. Detect suspicious public-host answers in private, loopback, CGNAT, or `198.18.0.0/15` ranges and compare with public DNS before trusting them.

## Recover without loops

Read [references/troubleshooting.md](references/troubleshooting.md). Keep a short tried/ruled-out list.

- After two meaningful failures on the same path, reassess architecture and provider suitability.
- For Cloudflare QUIC timeouts, try HTTP/2 once. If HTTP/2 produces TLS EOF, revert and report network incompatibility instead of alternating forever.
- For a mainland-China audience, treat repeated Cloudflare 1033 outages as a provider/network mismatch and recommend NATAPP rather than presenting repeated restarts as a fix.

## Finish with a beginner-friendly result

Report in this order:

1. **The link to send to other people**, with a plain statement that it is ready.
2. **What was checked**, using results such as "the page opens" and "adding and reading data works"; place raw HTTP statuses under optional technical details only.
3. **What must stay open**, naming the user's app and the sharing program rather than saying only "process" or "connector".
4. **How to start sharing again** and **how to stop sharing**, with copyable commands and a one-line explanation of each.
5. **Important limits**, in everyday language: whether the address changes, whether mainland-China access may fail, and exactly what a person with the link can see or change.

Do not finish with only a URL or raw command output. Explicitly say that closing the computer, stopping the local app, or stopping the sharing program will make the link unavailable.

If blocked on information, say exactly where the user can find it and provide the expected shape without requesting unrelated account details.

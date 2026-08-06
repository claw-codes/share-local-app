# Troubleshooting matrix

## Public errors

| Symptom | Likely cause | Action |
|---|---|---|
| `403` and `This host is not allowed` | Dev-server Host validation | Add only the provider suffix/hostname to the framework allowlist and restart it. |
| `502 Bad Gateway` | Frontend proxy cannot reach backend | Replace ambiguous `localhost` with the matching `127.0.0.1`/`::1`, verify backend port, then retry `/api`. |
| NATAPP `Tunnel ... not found` | Client stopped or URL is stale | Restart detached, re-read port 4040, and share the current URL. |
| Cloudflare `Error 1033` | No registered connector | Confirm the process, inspect connector logs at the Ray timestamp, and wait for `Registered tunnel connection`. |
| `NXDOMAIN` immediately after Quick Tunnel creation | DNS propagation delay | Retry for 30-90 seconds before declaring failure. |
| HTTP works but browser upgrades to HTTPS and fails | Provider tunnel has no HTTPS route | For NATAPP, enable supported paid HTTPS or choose Cloudflare; local TLS changes cannot create provider-side HTTPS. |
| Link works only on the creator's machine | DNS interception, loopback-only test, or non-public relay | Resolve through a public DNS service and test from a second network/region. |

## Framework adjustments

Make the smallest change supported by the detected framework. Never disable all host checks unless there is no scoped alternative.

### Vite

Allow only the chosen provider suffix:

```js
server: {
  allowedHosts: ['.natappfree.cc', '.mynatapp.cc', '.trycloudflare.com']
}
```

If Vite proxies `/api`, expose only Vite. Keep API calls same-origin and verify the proxy target uses the correct address family.

### Backend CORS

No new CORS origin is normally needed when the browser calls a relative `/api` path through the exposed frontend. If the frontend calls a separately exposed API origin, add the exact public origin; do not use `*` with credentials.

### WebSockets

Vite HMR uses WebSockets and is not necessary for a simple shared preview. A production preview build is more stable than exposing a hot-reload development server. Quick Tunnels do not support SSE.

## Suspicious DNS

Treat loopback, RFC1918, carrier-grade NAT, and `198.18.0.0/15` answers for a public provider hostname as possible interception or sandbox/VPN rewriting. Do not claim external success from that route alone. Compare against a public DNS-over-HTTPS answer, preserving TLS hostname verification when testing a resolved public IP.

## Process lifetime

A tunnel that works only while the agent's foreground command is active is not complete. Use an OS service, an explicit user-visible terminal, or `scripts/run_detached.py`; record a PID and log path. Verify the process after the launcher exits. Always provide stop and restart commands.


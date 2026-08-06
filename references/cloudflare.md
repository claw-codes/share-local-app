# Cloudflare Quick Tunnel provider guide

Offer this provider when the user values accountless temporary HTTPS, especially for recipients outside mainland China. If the user has not selected a provider yet, show the comparison in `SKILL.md` and wait for their choice before configuring it.

## Properties to explain

- No Cloudflare account, token, custom domain, inbound port, or public IP is required.
- `cloudflared tunnel --url http://127.0.0.1:PORT` generates a random `https://*.trycloudflare.com` URL.
- The URL changes whenever the process restarts.
- Quick Tunnels are for testing only: no uptime guarantee, a 200 in-flight request limit, and no SSE support.
- Mainland-China reachability can be slow or intermittent. Do not promise domestic availability based on one successful test.

Official references:

- Quick Tunnels: `https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/do-more-with-tunnels/trycloudflare/`
- Downloads: `https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/`

## Install and start

1. Detect an existing `cloudflared` first.
2. Otherwise install from the official Cloudflare package/release for the detected OS and architecture.
3. Ensure no `config.yml` or `config.yaml` in the user's Cloudflare config directory interferes with Quick Tunnel mode. Do not rename an existing config without permission; pass an isolated config path or ask.
4. Start the client as a detached process with captured logs:

```text
cloudflared tunnel --no-autoupdate --url http://127.0.0.1:PORT
```

Use `scripts/run_detached.py` when the environment lacks a reliable background-process primitive. Parse the URL with `scripts/tunnel_helper.py extract --provider cloudflare`.

## Connection protocol

- Start with automatic/default protocol selection.
- If logs repeatedly show `failed to dial to edge with quic` or `timeout: no recent network activity`, try `--protocol http2` once.
- If HTTP/2 shows `TLS handshake with edge error: EOF`, restore QUIC and classify the network as incompatible/unstable rather than looping.
- Error 1033 means Cloudflare cannot reach a registered connector. Correlate its UTC timestamp with local logs. It is not an application or Vite error.

## Verification timing

The hostname can take 30-90 seconds to appear in public DNS. Retry with bounded backoff. Check that the process is still alive and logs contain `Registered tunnel connection` before testing the URL.

Use `scripts/tunnel_helper.py verify`. Its success proves only the current machine's network path. For a mainland-China audience, obtain a second-region test or ask the user to test from a domestic mobile network. Do not label the tunnel globally reachable without this evidence.

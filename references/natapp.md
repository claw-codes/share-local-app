# NATAPP provider guide

Offer NATAPP as the recommended choice when visitors are mainly in mainland China. If the user has not selected a provider yet, show the comparison in `SKILL.md` and wait for their choice before configuring it.

## Required information

- A locally working HTTP URL and port.
- Whether HTTPS is mandatory.
- A NATAPP tunnel `Authtoken`.

If the token is missing, guide the user through these exact UI concepts rather than asking them to understand tunneling:

1. Register or sign in at `https://natapp.cn`.
2. Create a **Web** tunnel for a website/API. Use TCP only for a true non-HTTP service.
3. Set the local address to `127.0.0.1` and the detected local port.
4. Copy `Authtoken` from **My Tunnels** and provide it when ready.

Do not fabricate a token or reuse a token from examples.

## HTTPS decision

- A free Web tunnel can be HTTP-only.
- NATAPP documents HTTPS enablement for `VIP_1` or higher paid tunnels.
- NATAPP terminates public TLS and forwards ordinary HTTP to the local service. Do not configure local port 443 or a local certificate just to enable the public HTTPS option.
- If HTTPS is mandatory and the user will not upgrade, offer Cloudflare Quick Tunnel and disclose its mainland-China reliability tradeoff.

Official references:

- New-user flow: `https://natapp.cn/article/natapp_newbie`
- Downloads: `https://natapp.cn/download`
- HTTPS: `https://natapp.cn/article/https`
- Local config: `https://natapp.cn/article/config_ini`

## Install safely

1. Detect OS and CPU architecture.
2. Prefer the official NATAPP download page or its generated installer command.
3. Do not pipe a remote script directly into a shell without inspecting it first. Download it, inspect it, then execute or reproduce its bounded download steps.
4. Store the executable outside tracked source when practical.

## Protect the token

- Never add the token to a tracked file, README, final response, command transcript, or reusable skill asset.
- Add the runtime directory/config to `.gitignore` before writing the token.
- Prefer a local ignored `config.ini` over placing the token in a shell script.
- Restrict file permissions to the current user where the OS supports it.

Example ignored config shape (confirm against the installed client version):

```ini
[default]
authtoken=USER_VALUE
```

Start with `natapp -config=<ignored-config-path>`. If that version requires `-authtoken`, warn that the token can appear in process listings and avoid echoing the command.

## Determine readiness

NATAPP normally exposes a local inspection UI at `http://127.0.0.1:4040`. Read it locally and extract the `PublicUrl`/`Forwarding` value. Treat the tunnel as ready only when:

1. The NATAPP process remains alive after the launching command returns.
2. A forwarding URL is present.
3. The public root URL returns a successful response.
4. Expected API/health paths also work.

If the public page says `Tunnel <host> not found`, the client stopped, the free URL changed, or the tunnel is offline. Restart it as a detached process, extract the current URL again, and discard the stale URL.

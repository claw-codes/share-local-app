# Cloudflare Quick Tunnel 使用指南

当用户看重无需账号的临时 HTTPS，尤其是访问者主要在中国大陆以外时，可推荐此方案。如果用户尚未选择服务商，先展示 `SKILL.md` 中的对比并等待用户选择。

## 需要向用户说明的特点

- 无需 Cloudflare 账号、Token、自定义域名、入站端口或公网 IP。
- `cloudflared tunnel --url http://127.0.0.1:PORT` 会生成随机的 `https://*.trycloudflare.com` 地址。
- 程序每次重启后，地址都会改变。
- Quick Tunnel 仅用于测试：不保证持续可用，最多允许 200 个进行中的请求，而且不支持 SSE。
- 中国大陆访问可能缓慢或时断时续。不能根据一次成功测试承诺国内可用。

官方资料：

- Quick Tunnel：`https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/do-more-with-tunnels/trycloudflare/`
- 下载：`https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/`

## 安装和启动

1. 先检查是否已安装 `cloudflared`。
2. 如果没有，根据操作系统和 CPU 架构，从 Cloudflare 官方软件包或发布页面安装。
3. 检查用户的 Cloudflare 配置目录中是否存在会干扰 Quick Tunnel 的 `config.yml` 或 `config.yaml`。未经允许不得重命名已有配置；可以传入独立配置路径，或询问用户。
4. 使用后台进程启动并保存日志：

```text
cloudflared tunnel --no-autoupdate --url http://127.0.0.1:PORT
```

如果当前环境没有可靠的后台运行方式，使用 `scripts/run_detached.py`。通过 `scripts/tunnel_helper.py extract --provider cloudflare` 提取地址。

## 连接协议

- 首先使用自动或默认协议。
- 如果日志反复出现 `failed to dial to edge with quic` 或 `timeout: no recent network activity`，只尝试一次 `--protocol http2`。
- 如果 HTTP/2 出现 `TLS handshake with edge error: EOF`，恢复 QUIC，并判断当前网络不兼容或不稳定，不要来回循环切换。
- Error 1033 表示 Cloudflare 无法连接到已注册的分享程序。将错误中的 UTC 时间与本地日志对照；这不是应用或 Vite 错误。

## 验证等待时间

新域名可能需要 30～90 秒才会出现在公共 DNS 中。使用有限次数的递增等待重试。测试地址前，确认进程仍在运行，且日志包含 `Registered tunnel connection`。

使用 `scripts/tunnel_helper.py verify` 进行验证。成功只代表当前电脑所在网络可访问。若访问者主要在中国大陆，应从第二个地区测试，或让用户用国内手机流量测试。没有这些证据时，不得声称全球可访问。

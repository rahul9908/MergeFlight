# Hosted beta deployment

MergeFlight now has a hosted gateway in addition to its local workstation mode. The gateway is intended for a controlled beta with operator-assigned workers. It must sit behind HTTPS. Deployment requires an actual domain, GitHub App registration and dedicated Linux worker VMs.

## GitHub App

Register a GitHub App with User authorization callback URL `https://review.your-domain.example/auth/callback`, replacing the domain with your real HTTPS origin. Set expiring authorization tokens, grant repository **Contents: read-only**, **Pull requests: read-only**, and mandatory Metadata read access. Disable unnecessary webhooks and permissions. Install the app on the repositories that users should be permitted to inspect. Copy the client ID and create a client secret, stored in your secret manager. The gateway uses the GitHub App user authorization flow with state and PKCE, and accepts only expiring in-memory sessions. See the [GitHub App registration guide](https://docs.github.com/en/apps/creating-github-apps/registering-a-github-app/registering-a-github-app).

## Workers

Provision a separate disposable or dedicated Linux VM for each admitted GitHub account. Run Docker Engine on each worker and configure SSH host-key verification and an operator SSH key. The gateway account needs Git, GitHub CLI, Python and Docker CLI. Do not expose the Docker API directly over an unauthenticated TCP port.

Create a Docker context for each worker:

```bash
docker context create worker-user-123 --docker "host=ssh://runner@worker-123.example.net"
docker --context worker-user-123 info
```

Prepare the public runtime images on each remote worker using the project Dockerfiles:

```bash
docker --context worker-user-123 build -t mergeproof-python:3 -f runtime/Python.Alpine.Dockerfile runtime
docker --context worker-user-123 build -t mergeproof-py:3 -f runtime/Pytest.Alpine.Dockerfile runtime
docker --context worker-user-123 build -t mergeproof-node:4 -f runtime/Node.Alpine.Dockerfile runtime
docker --context worker-user-123 build -t mergeflight-browser:3 -f runtime/Browser.Alpine.Dockerfile runtime
python3 audit_runtimes.py --context worker-user-123
```

The audit tool saves the selected trusted built-in images locally for Docker Scout, which queries its vulnerability database. The gateway accepts only a matching exact image ID with zero detected high/critical findings and an audit no more than seven days old. Do not use custom images containing credentials. A gateway can support operator-defined audited profiles via profiles.local.json; arbitrary user image or command selection is disabled in hosted mode.

## Gateway and HTTPS

Copy the project to the gateway server. Configure the dedicated service account and directory permissions. Populate the variables in hosted.env.template from a secret manager. Map GitHub numeric account IDs (obtain from GitHub's authenticated user endpoint) to their unique Docker context names.

Run:

```bash
python3 hosted.py --port 8080 --data-dir /var/lib/mergeflight/reviews
```

The service refuses to start without a canonical HTTPS origin, GitHub App credentials and separate SSH contexts. It listens on loopback. Use the supplied Caddyfile with Caddy, substituting your actual domain, so the proxy manages TLS and sends the original Host header to loopback port 8080. The systemd unit is an example for Linux operators; update its paths, user, secret-file locations and permissions. Only expose the HTTPS proxy to the network.

Each account's records are isolated by GitHub numeric identity. A single worker slot per account limits concurrent jobs. Users sign in through GitHub; the gateway uses short-lived user tokens in memory. The local GitHub CLI account is never used as a hosted-user fallback.

## Launch checklist

Before inviting external users, verify a real GitHub App authorization and installation with the intended read-only permissions; verify two genuine users against separate worker VMs; test TLS, rate limiting, logging, database retention and backups, token expiry, worker teardown, and image audit renewal. Configure worker and gateway monitoring. The gateway's unit/integration tests cover the HTTP tenant boundary and session controls using local fixtures. A public domain, actual OAuth exchange and cloud worker provisioning have not been exercised in this workspace. Automated self-service VM creation and independent penetration testing remain separate release work.

References: [GitHub App authorization](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-a-user-access-token-for-a-github-app), [Docker remote access protection](https://docs.docker.com/engine/security/protect-access/), [Docker Scout CVE scanner](https://docs.docker.com/reference/cli/docker/scout/cves/).

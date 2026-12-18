# Security and supported scope

ARC is an administrator tool. Restrict access to trusted administrators; all allowed identities can manage connected services. Bind to loopback or a trusted LAN and use HTTPS at the reverse proxy for remote access. Keep administrator confirmation enabled. SSO confirmations require a fresh sign-in by the same allowed identity and are bound to one reviewed operation; they expire and cannot be replayed.

Connection tests and previews do not require confirmation. Saving settings and committing provider changes do. Preview identifiers are short-lived and one-use. A preview is not a provider transaction or an automatic rollback guarantee.

Credentials are stored server-side in installation-local files with restricted permissions. ARC does not claim application-level encryption of these files. Protect Docker host access, Compose environment files, volumes and backups. Use scoped provider credentials and a dedicated non-admin NPM account. The DDNS helper key must be restricted to its intended operation.

Health checks run from ARC and intentionally access configured internal services. They do not prove independent internet accessibility. Image URL imports reject private destinations and active image formats. Do not grant untrusted users administrator access or let them supply arbitrary provider endpoints.

The default Pi-hole/Cloudflare/NPM/DDNS workflow has live test evidence. AdGuard Home, Caddy and deSEC remain experimental and require real-deployment validation. Report security issues privately to the maintainer; do not post tokens, passwords, state backups or private network inventories in public issues.

## Dependency review

The readiness audit found GHSA-45c3-73f7-pv4m and GHSA-vvf4-9x63-8xvv in dnspython 2.7.0. The pin was raised to 2.9.2. See the [name-decompression advisory](https://github.com/advisories/GHSA-45c3-73f7-pv4m) and [WKS parsing advisory](https://github.com/advisories/GHSA-vvf4-9x63-8xvv). Audit results are point-in-time findings; an empty result is not proof of absence of security defects.

![ARC DEV — Address & Record Console, by SysAdDad](assets/brand/arc-dev-header.svg)

# ARC DEV — Address & Record Console

**1.20.0-dev.12 · development beta**

Manage internal DNS, public DNS, dynamic DNS tracking, and reverse proxy routes from a guided workspace. Advanced inventory views remain available.

## Install

1. Clone this repository and enter its directory.
2. Copy `.env.example` to `.env` and set your own `ARC_ADMIN_PASSWORD`.
3. Choose `ARC_TEST_BIND_IP`: loopback is the default; use your Docker host's LAN address for trusted network access.
4. Run `docker compose up -d --build`.
5. Open `http://YOUR_DOCKER_HOST:8006` and sign in with username `admin` and your configured password.
6. Follow the setup wizard to connect the services you already run. Test each connection before saving it.

Arcane Git Sync must synchronize the complete source tree, including Dockerfile and application files. Use `compose.yaml` from this branch. See [deployment options](DEPLOYMENT-OPTIONS.md) for other managers.

New installations include no saved connections, API tokens, DNS records, or customer-uploaded images. Live writes start disabled. Administrator password confirmation is required by default. Enable writes only after reviewing your connections. Updating an existing volume preserves its configuration and setup progress.

This repository is the development channel. The root `compose.yaml` and manager-specific recipes install the development beta on port **8006**. This is a beta build; review the limitations below before connecting live services. Production deployment is maintained separately.

## Features

- Guided service creation with previews and explicit commits.
- Pi-hole local A/AAAA and CNAME records, comparisons, and manually selected synchronization.
- Public DNS record types supported by the selected provider, including A, AAAA, CNAME, MX, and TXT.
- Optional DDNS enrollment, reverse proxy routes, certificate selection, and supported administration-path restrictions.
- Service health dashboard separated from DNS-only records, optional SMTP alerts, and custom branding and icons.
- Local administrator login and optional [OIDC SSO](docs/SSO.md).

DNS records alone do not make a backend reachable. Routing, firewall rules, certificates, and service availability remain relevant. ARC does not automatically synchronize your internal DNS servers or publish private hostnames.

## Providers and beta status

Defaults are Pi-hole, Cloudflare, Nginx Proxy Manager, DDNS Updater, and Arcane. You can choose compatible providers independently; ARC connects to services you already run.

**AdGuard Home, Caddy, and deSEC adapters are experimental and have not been validated against real deployments.** Automated adapter checks are not a substitute for live-service testing. Feedback is encouraged through [GitHub issues](https://github.com/SysAdDad/ARC-DEV/issues). See [provider strategy](PROVIDER-STRATEGY.md) and [beta feedback](BETA-FEEDBACK.md).

For resources, see [resource requirements](RESOURCE-REQUIREMENTS.md). For candidate changes, see [release notes](RELEASE-NOTES.md).

## Create and manage services

Choose **What are you configuring?**: a public web service, local hostname only, private service through a proxy, public DNS record, or custom combination. Related modules appear only when needed. Review all destinations before applying changes.

Use the Dashboard module buttons or health indicators to open ARC’s existing management tools in a popup. Connections includes links to native service interfaces. Read-only connection tests and health checks do not require the administrator password; saving and provider changes do.

Under **Create / manage → Manage existing**, inspect an exact hostname across configured services. Select individual entries or preview **Remove all**. A complete removal requires readable inventories and no shared/uneditable entries. Tracking is stopped before a tracked address is deleted. The preview lists effects on DNS, proxy routes, mail, aliases and DDNS; applying it requires the exact hostname, acknowledgement and administrator confirmation. A failed step stops later steps; already confirmed changes remain.

NPM routes can be disabled or re-enabled; DNS entries have no native pause switch in these adapters. Stopping DDNS freezes updates but does not remove the DNS record or block access. Shared certificates, access lists, containers, backend applications and audit history are never deleted by this workflow. Caddy coordinated lifecycle actions remain unsupported.

Proxy editing preserves assigned certificates/access policies by default. Privileged admin-path rules must be edited by an NPM administrator; ARC shows detected rules and links to that interface.

## Dynamic DNS tracking setup

DDNS status monitoring and permission to change tracked records are separate connections. Use a dedicated SSH key restricted to ARC’s enrollment helper on the updater host; never use a general-purpose administrator key. Verify the host-key fingerprint and import the private key and trusted host keys through ARC’s DDNS connection settings. Test without saving, then save the connection with administrator confirmation.

The helper implementation is [ddns-enroll.py](ddns-enroll.py). Restricted helper installation is an administrator task on the updater host; a status URL alone does not enable tracking changes. Until that connection is installed and validated, use status-only monitoring and do not select automatic enrollment.

DNS inventory Edit/Delete actions and Add DNS record open a popup. Preview the change, then use Save changes, Create record or Delete record as appropriate. Close, Cancel and Escape discard the draft without changing the provider. Administrator confirmation remains required for saves.

Management dialogs use a consistent action row: Preview or Test, Cancel, then Save or Create on the right. Close remains in the dialog heading where provided. Successfully removed services retain a paused historical entry until archived; unexpectedly missing services still report a failure.

## Operations and license

See [operations and recovery](docs/OPERATIONS.md) and [security scope](SECURITY.md). ARC source is licensed under the [MIT License](LICENSE).

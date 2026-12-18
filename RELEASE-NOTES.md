# 1.20.0-dev.12

- Refresh the dashboard at both the root URL and its explicit dashboard URL.
- Prevent phone-width header artwork from overlapping account controls.
- Add the owner-selected MIT license and tested recovery guidance.

# 1.20.0-dev.11

- Keep table Actions at the right and use consistent dialog Close, Cancel and Save locations.
- Show intentionally removed services distinctly and prevent stale discovery from reviving their configuration.
- Preserve confirmed commit results when an inventory refresh fails; restore wizard navigation after apply.
- Keep administrator confirmation mandatory; no automatic provider synchronization.

# 1.20.0-dev.10 — lifecycle confirmation choices

Reviewed lifecycle actions now show the configured SSO confirmation option alongside the local ARC administrator password. Every action still requires fresh confirmation; the server retains its unconditional lifecycle guard, CSRF checks, exact-hostname acknowledgement, one-use approval and preview expiration. No authentication setting or saved connection is changed.

# 1.20.0-dev.8 — DNS editor popups

DNS record Edit and Delete actions now open the selected record in a modal, including provider-specific DNS inventories. Add DNS record uses the same popup. Close, Cancel and Escape discard unsaved changes. Save/Create/Delete stays unavailable until a preview succeeds, and saving retains the existing administrator confirmation. Successful changes refresh the inventory and close the editor; failures keep the draft visible. Pending operations cannot be dismissed or submitted twice. Existing local/public A-record dialogs also include an explicit Close control and clearer action labels.

Development branch only. No production or test deployment is included in this update.

# ARC 1.20.0-dev.7 — simpler service workspace and lifecycle review

- Replaced the overlapping template cards/purpose selector with one conditional outcome question. Local-only setup omits web protocol/port fields; related DNS is optional for proxy routes.
- Dashboard module controls and clickable health indicators open the existing ARC interfaces in a modal. Advanced navigation remains available.
- Exact-hostname lifecycle inspection, per-entry selection, complete-scope removal, and NPM enable/disable previews include impact warnings, stale-state checks, typed hostname, acknowledgement, and mandatory administrator confirmation. Shared routes and unavailable inventories block Remove all. Certificates, access lists, backend apps and containers are retained.
- Proxy editing shows and preserves its assigned certificate/access list, offers supported TLS/access/WebSocket controls, and displays current admin-path protection. Privileged Nginx rules remain managed by an NPM administrator.
- Native service interface links are available in Connections. Read-only connection checks, health refresh and explicit SMTP test do not ask for the administrator password; saving configuration and provider changes retain confirmation.
- Unneeded DDNS checks no longer make local-only DNS fail. Monitoring expectations distinguish intentionally disabled routes; stronger green/red badges improve contrast.
- Alternative adapters remain beta. Coordinated Caddy removal/disable is not supported and blocks a complete-scope removal.
- Development branch only; no production or public release changes.

# ARC 1.20.0-dev.6 — modular workflows

- Choose Complete service setup, Local DNS records, Public DNS records, Reverse proxy route, Dynamic DNS tracking or Custom setup from the landing page.
- Manage individual modules without enabling Advanced view. DNS record templates open the matching local/public module.
- Custom workflows explicitly select local DNS, public DNS and reverse proxy independently. DDNS remains an optional compatible public A-record action. Private proxy access still requires an existing access list.
- Templates do not save connections or apply changes. Every workflow retains a destination-by-destination preview and the existing administrator confirmation control.
- Missing connections show a setup prompt. Unused integrations are optional; alternative-provider beta disclosures remain in place.
- No public release or production/test deployment is included in this development change.

# ARC 1.20.0-dev.5 — development candidate

- Preserve the guided-view preference throughout first-run setup.
- Validate backend addresses, ports, provider prerequisites, and destination selection before advancing service wizard steps.
- Disable DNS-only editing until a provider is connected, with a direct setup link and refreshed provider choices after setup.
- Collapse alternative-service forms and optional monitoring/email/branding; keep selected-service setup first.
- Return actionable dashboard errors for unreadable settings without exposing private file details.

Administrator password confirmation remains required. This candidate is for development validation before public promotion.

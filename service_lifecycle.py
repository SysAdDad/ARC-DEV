"""Explicit, expiring lifecycle plans for one exact hostname; no cascade discovery writes."""
import secrets
import time
import dns_records
import providers
import service_workflow

INSPECTIONS = {}
PLANS = {}
LIMIT = 100
TTL = 300


def keep(store, value):
    for token, row in list(store.items()):
        if time.time() - row['created'] > TTL:
            store.pop(token, None)
    if len(store) >= LIMIT:
        raise ValueError('Too many pending reviews. Wait for an earlier review to expire.')
    token = secrets.token_urlsafe(24)
    store[token] = dict(value, created=time.time())
    return token


def valid(store, token):
    row = store.get(token)
    if not row or time.time() - row['created'] > TTL:
        raise ValueError('Review expired or already used. Inspect the hostname again.')
    return row


def snapshot(ctx, name):
    entries, revisions, errors, dependencies = [], {}, [], []
    def add(module, target, label, row, detail, removable=True, reason='', pausable=False):
        key = providers.fingerprint([module, target, row])
        entries.append(dict(key=key, module=module, target=target, label=label, row=row,
                            detail=detail, removable=removable, reason=reason, pausable=pausable))
    for dest in dns_records.capabilities(ctx)['destinations']:
        # A zone can only own its own names; do not contact unrelated public zones.
        if dest.get('zone') and name != dest['zone'] and not name.endswith('.' + dest['zone']):
            continue
        try:
            state = dns_records.inventory(ctx, dest['id'])
            revisions['dns:' + dest['id']] = state['revision']
            for row in state['rows']:
                if row['name'].lower().rstrip('.') == name:
                    add('dns', dest['id'], dest['name'], row, row['type'] + ' → ' + row['value'],
                        row.get('editable', False), 'Shared or provider-managed record; edit it in its provider.' if not row.get('editable') else '')
                elif row.get('type') in ('CNAME', 'MX', 'NS', 'SRV') and name in row.get('value', '').lower().rstrip('.').split():
                    dependencies.append(dest['name'] + ': ' + row['name'] + ' (' + row['type'] + ') refers to this hostname.')
        except Exception:
            errors.append(dest['name'] + ': inventory unavailable; its entries cannot be included.')
    if ctx['npm_configured']():
        try:
            state = ctx['npm_routes']()
            if state.get('error'):
                raise ValueError('Unavailable')
            matches = [r for r in state['rows'] if name in [n.lower().rstrip('.') for n in r['names']]]
            raw = []
            for row in matches:
                route = ctx['request'](ctx['npm_api']() + '/' + str(row['id']), ctx['npm_headers']())
                raw.append(route)
                shared = len(route['domain_names']) != 1
                add('npm', 'npm', 'Nginx Proxy Manager', route,
                    'Proxy route · ' + ('enabled' if route.get('enabled') else 'disabled'), not shared,
                    'Shared route: other hostnames use it. Remove this hostname in Proxy routes first.' if shared else '', not shared)
            revisions['npm'] = providers.fingerprint(raw)
        except Exception:
            errors.append('Nginx Proxy Manager: inventory unavailable; routes cannot be included.')
    # Caddy's shared configuration cannot be treated as an individual NPM host.
    for conn in providers.list_configs():
        if conn['provider'] == 'caddy':
            errors.append(conn['name'] + ': coordinated route removal/disable is not supported; review its proxy inventory separately.')
    if ctx['ddns_connection_info']().get('status_url'):
        try:
            state = ctx['ddns_status']()
            if state.get('error'):
                raise ValueError('Unavailable')
            rows = [r for r in state.get('rows', []) if r.get('name', '').lower().rstrip('.') == name]
            # Ignore volatile last-update/status timestamps in revision checks.
            stable = [{k: r.get(k) for k in ('name', 'provider', 'version')} for r in rows]
            revisions['ddns'] = providers.fingerprint(stable)
            if rows:
                supported = len(rows) == 1 and rows[0].get('provider', '').lower() == 'cloudflare' and rows[0].get('version') == 'ipv4' and ctx['ddns_write_enabled']()
                add('ddns', 'ddns', 'DDNS Updater', stable, 'Dynamic IP tracking', supported,
                    '' if supported else 'Tracking changes require a supported Cloudflare IPv4 entry and the restricted helper.')
        except Exception:
            errors.append('DDNS Updater: tracking status unavailable; verify it before deleting address records.')
    return dict(name=name, entries=entries, revisions=revisions, errors=errors,
                dependencies=dependencies, config=service_workflow.configuration_revision(ctx))


def inspect(ctx, data):
    if ctx.get('DEMO'):
        raise ValueError('Lifecycle actions are unavailable in the sample environment.')
    name = providers.hostname(data.get('name'), ctx['PROTECTED_DOMAINS'] + tuple(ctx['PROTECTED']), record_name=True)
    if '.' not in name:
        raise ValueError('Enter the full hostname.')
    state = snapshot(ctx, name)
    token = keep(INSPECTIONS, state)
    public = [{k: r[k] for k in ('key', 'module', 'label', 'detail', 'removable', 'reason', 'pausable')} for r in state['entries']]
    return dict(inspection_id=token, name=name, entries=public, errors=state['errors'], dependencies=state['dependencies'],
                notice='Only exact-name entries in configured services are included. Shared certificates, access lists, backend apps and containers are never deleted. DNS records have no native disable switch in these adapters. Audit history is retained; removed services may appear as missing until refreshed or archived.')


def preview(ctx, data):
    state = valid(INSPECTIONS, data.get('inspection_id'))
    action = data.get('action')
    if action not in ('delete', 'disable', 'enable'):
        raise ValueError('Choose delete, disable proxy, or enable proxy.')
    keys = data.get('selected')
    if not isinstance(keys, list) or not keys or len(keys) > 500 or len(set(keys)) != len(keys):
        raise ValueError('Select each intended entry once.')
    by_key = {r['key']: r for r in state['entries']}
    if any(k not in by_key for k in keys):
        raise ValueError('An entry changed. Inspect again.')
    selected = [by_key[k] for k in keys]
    if data.get('all'):
        if action != 'delete' or state['errors'] or set(keys) != set(by_key) or any(not r['removable'] for r in selected):
            raise ValueError('Remove all requires complete inventories and every exact-name entry to be removable. Resolve unavailable or shared entries first, or choose individual entries.')
    if any(not (r['removable'] if action == 'delete' else r['pausable']) for r in selected):
        raise ValueError('One selected entry does not support this action. Review the reason beside it.')
    ddns = [r for r in state['entries'] if r['module'] == 'ddns']
    deleting_addresses = any(r['module'] == 'dns' and r['target'].startswith('cloudflare:') and r['row']['type'] in ('A', 'AAAA') for r in selected)
    if action == 'delete' and deleting_addresses and (any('DDNS' in e for e in state['errors']) or ddns and not any(r['module'] == 'ddns' for r in selected)):
        raise ValueError('Select DDNS tracking removal with these public address records, or stop tracking first. ARC cannot verify safe deletion while DDNS status is unavailable.')
    warnings = list(state['dependencies'])
    for r in selected:
        if r['module'] == 'ddns':
            warnings.append('Stopping DDNS leaves DNS and routes in place. Their public IP may become stale when your internet address changes.')
        elif r['module'] == 'npm':
            warnings.append(('Enabling' if action == 'enable' else 'Disabling' if action == 'disable' else 'Deleting') + ' the proxy route changes access for this hostname. DNS and direct backend access are unaffected; check access lists and admin-path protection before enabling.')
        elif r['module'] == 'dns':
            typ = r['row']['type']
            warnings.append('Deleting ' + typ + ' in ' + r['label'] + ' stops that DNS answer after caches expire. Existing proxy routes are left in place unless selected.')
            if typ in ('MX', 'TXT', 'NS', 'SRV', 'CAA'):
                warnings.append(typ + ' records may control mail, domain verification, service discovery, delegation or certificate issuance. Confirm its purpose before deleting.')
    warnings += state['errors']
    steps = sorted(selected, key=lambda r: {'ddns': 0, 'npm': 1, 'dns': 2}[r['module']])
    token = keep(PLANS, dict(state=state, steps=steps, action=action, warnings=list(dict.fromkeys(warnings))))
    return dict(plan_id=token, name=state['name'], writable=ctx['LIVE_WRITE'], warnings=list(dict.fromkeys(warnings)),
                steps=[dict(destination=r['label'], detail=r['detail'], action='Stop tracking' if r['module'] == 'ddns' else action.title()) for r in steps],
                notice='Confirm the exact hostname and acknowledge the impact warnings. Entries are processed in order; a failure stops later steps. Earlier confirmed changes remain. Preview expires in five minutes.')


def commit(ctx, data):
    plan = valid(PLANS, data.get('plan_id'))
    if not ctx['LIVE_WRITE']:
        raise ValueError('Writes are disabled.')
    if data.get('confirm_name') != plan['state']['name'] or data.get('acknowledge') is not True:
        raise ValueError('Type the exact hostname and acknowledge the impact warnings.')
    current = snapshot(ctx, plan['state']['name'])
    if current != {k: v for k, v in plan['state'].items() if k != 'created'}:
        raise ValueError('Configuration or inventories changed. Inspect and preview again.')
    PLANS.pop(data['plan_id'])
    results = []
    for index, step in enumerate(plan['steps']):
        try:
            row, action, name = step['row'], plan['action'], current['name']
            if step['module'] == 'ddns':
                outcome = ctx['remove_ddns'](name)
                if not outcome.get('verified'):
                    raise ValueError('Tracking removal was not verified')
            elif step['module'] == 'dns':
                prepared = dns_records.prepare(ctx, dict(destination=step['target'], action='delete', name=name,
                    type=row['type'], value=row['value'], original_value=row['value'], record_id=row.get('id')))
                outcome = dns_records.commit(ctx, prepared['plan_id'])
                if not outcome.get('verified'):
                    raise ValueError('DNS deletion not verified')
            elif action == 'delete':
                ctx['npm_delete'](dict(id=row['id'], names=row['domain_names'], revision=row['modified_on']))
                matches = ctx['npm_routes']()
                if matches.get('error') or any(r['id'] == row['id'] for r in matches['rows']):
                    raise ValueError('Proxy deletion not verified')
            else:
                endpoint = ctx['npm_api']() + '/' + str(row['id'])
                actual = ctx['request'](endpoint, ctx['npm_headers']())
                if providers.fingerprint(actual) != providers.fingerprint(row):
                    raise ValueError('Proxy changed')
                ctx['request'](endpoint + '/' + action, ctx['npm_headers'](), data={}, method='POST')
                after = ctx['request'](endpoint, ctx['npm_headers']())
                if bool(after.get('enabled')) != (action == 'enable'):
                    raise ValueError('Proxy state not verified')
            if step['module']=='npm' and action in ('disable','enable') and ctx.get('monitoring'):
                ctx['monitoring'].set_expected(name,'proxy_expected',action=='enable')
            results.append(dict(destination=step['label'], ok=True, detail='Confirmed: ' + step['detail']))
        except Exception:
            results.append(dict(destination=step['label'], ok=False, detail='Not confirmed. Refresh its inventory before retrying; earlier confirmed changes remain.'))
            results.extend(dict(destination=r['label'], ok=False, detail='Not attempted after the previous failure.') for r in plan['steps'][index + 1:])
            break
    ok=all(r['ok'] for r in results)
    if ok and plan['action']=='delete' and ctx.get('monitoring'):
        after=snapshot(ctx,current['name'])
        if not after['errors'] and not after['entries']:
            ctx['monitoring'].mark_removed(current['name'])
    return dict(ok=ok, results=results, name=current['name'])

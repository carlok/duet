"""RunPod REST API v2 client for the pair census (standard library only; runs in a container).

The key is read from /secrets/runpod (a read-only mount of the user's key file) and sent only in the Authorization
header. Nothing here prints it, and no URL carries it.

    podman run --rm -v <keyfile>:/secrets/runpod:ro -v "$PWD/soup:/app/soup:ro" -e PYTHONPATH=/app soup:fn \
        python3 -m soup.pairs_gpu.pod gpu "NVIDIA GeForce RTX 4090"
    ... pod create --pubkey <file> [--image ...]     ... pod get <id>     ... pod delete <id>     ... pod list
"""
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE = 'https://api.runpod.io/v2'
IMAGE = 'runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404'
GPU = 'NVIDIA GeForce RTX 4090'


def _key():
    return open('/secrets/runpod').read().strip()


def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method,
                                 headers={'Authorization': 'Bearer ' + _key(), 'Content-Type': 'application/json',
                                          'User-Agent': 'soup-pairs/1.0'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            txt = r.read().decode()
            return r.status, (json.loads(txt) if txt.strip() else None)
    except urllib.error.HTTPError as e:
        txt = e.read().decode(errors='replace')
        try:
            return e.code, json.loads(txt)
        except Exception:
            return e.code, {'error': txt[:2000]}


def brief(p):
    """The fields of a pod worth printing (no env: it carries the SSH public key only, but keep output short)."""
    if not isinstance(p, dict):
        return p
    keep = ('id', 'name', 'status', 'cost', 'costPerHr', 'image', 'gpu', 'cloud', 'ssh', 'ports', 'mounts',
            'machine', 'createdAt', 'lastStartedAt', 'disk', 'publicIp', 'dataCenterId', 'location')
    return {k: p[k] for k in keep if k in p}


def main(argv):
    cmd = argv[0]
    if cmd == 'gpu':
        q = urllib.parse.quote(argv[1] if len(argv) > 1 else GPU, safe='')
        st, r = call('GET', f'/catalog/gpus/{q}?include=AVAILABILITY&product=POD')
        print(st, json.dumps(r, indent=1)[:4000])
    elif cmd == 'gpus':
        st, r = call('GET', '/catalog/gpus?include=AVAILABILITY&product=POD')
        items = next((v for v in r.values() if isinstance(v, list)), []) if isinstance(r, dict) else r
        rows = []
        for g in items or []:
            p = g.get('price') or {}
            rows.append((g.get('id'), g.get('memory'), p.get('community'), p.get('secure'), g.get('availability'),
                         [d['id'] for d in g.get('dataCenters', []) if d.get('availability') not in (None, 'NONE')]))
        for row in sorted(rows, key=lambda x: (x[2] is None, x[2] or 0)):
            print(row)
    elif cmd == 'schema':
        st, r = call('GET', '/openapi.json')
        comps = r.get('components', {}).get('schemas', {}) if isinstance(r, dict) else {}
        for name in argv[1:]:
            print(name, json.dumps(comps.get(name), indent=1)[:3000])
    elif cmd == 'create':
        pub = open(argv[argv.index('--pubkey') + 1]).read().strip()
        image = argv[argv.index('--image') + 1] if '--image' in argv else IMAGE
        cloud = argv[argv.index('--cloud') + 1] if '--cloud' in argv else 'COMMUNITY'
        gpu = argv[argv.index('--gpu') + 1] if '--gpu' in argv else GPU
        body = {'name': 'duet-pairs-census', 'image': image, 'cloud': cloud,
                'gpu': {'id': gpu, 'count': 1, 'minCudaVersion': '12.8'},
                'disk': int(argv[argv.index('--disk') + 1]) if '--disk' in argv else 60,
                'ports': ['22/tcp'], 'env': {'PUBLIC_KEY': pub}}
        if '--dc' in argv:
            body['dataCenterIds'] = argv[argv.index('--dc') + 1].split(',')
        if '--stop-hours' in argv:          # the API stops the pod at this time (a cost cap if the driver loses it)
            import datetime
            t = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(
                hours=float(argv[argv.index('--stop-hours') + 1]))
            body['stopAt'] = t.strftime('%Y-%m-%dT%H:%M:%SZ')
        st, r = call('POST', '/pods', body)
        print(st, json.dumps(brief(r) if st < 300 else r, indent=1))
    elif cmd == 'get':
        st, r = call('GET', f'/pods/{argv[1]}')
        print(st, json.dumps(brief(r), indent=1))
    elif cmd == 'wait':
        import time
        t0 = time.time()
        while time.time() - t0 < 900:
            st, r = call('GET', f'/pods/{argv[1]}')
            d = (r or {}).get('ssh', {}).get('direct') if isinstance(r, dict) else None
            if st == 200 and r.get('status') == 'RUNNING' and d:
                print(json.dumps({'host': d['host'], 'port': d['port'], 'secs': round(time.time() - t0)}))
                return
            time.sleep(15)
        print(json.dumps({'timeout': True, 'status': st, 'pod': brief(r)}))
    elif cmd == 'list':
        st, r = call('GET', '/pods')
        items = r.get('pods', r.get('data', [])) if isinstance(r, dict) else r
        print(st, len(items or []), 'pods', json.dumps([brief(p) for p in (items or [])], indent=1)[:4000])
    elif cmd == 'delete':
        st, r = call('DELETE', f'/pods/{argv[1]}')
        print(st, json.dumps(r))
    else:
        raise SystemExit('unknown command')


if __name__ == '__main__':
    main(sys.argv[1:])

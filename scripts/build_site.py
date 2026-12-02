#!/usr/bin/env python3
"""Build the static site for Cloudflare Pages (or any static host).

    python3 scripts/build_site.py <flow-source.json> <images-dir> [out-dir]

<flow-source.json>  either the shared-store document ({"flow": "<json string>", ...})
                    or a plain flow export ({"blocks": [...], ...}, e.g. Export JSON).
<images-dir>        folder of uploaded images named <asset-id>.<ext> (from the artifact's file storage).
out-dir             defaults to ./site

Produces:
    site/index.html   the app (network-upgrade-ni.html)
    site/flow.json    {"snapshotId", "builtAt", "flow"} with /_blob/<id> links rewritten to ./assets/<id>.<ext>
    site/assets/      only the images the flow uses
    site/_headers     Cloudflare Pages caching rules
"""
import hashlib, json, os, re, shutil, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src, img_dir = sys.argv[1], sys.argv[2]
out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(ROOT, 'site')

raw = json.load(open(src, encoding='utf-8'))
flow = json.loads(raw['flow']) if isinstance(raw.get('flow'), str) else raw.get('flow', raw)
if not isinstance(flow.get('blocks'), list):
    sys.exit('not a flow file')

files = {os.path.splitext(f)[0]: f for f in os.listdir(img_dir)}
text = json.dumps(flow, ensure_ascii=False)
used = sorted(set(re.findall(r'/_blob/([0-9a-f]{32})', text)))
missing = [i for i in used if i not in files]
if missing:
    sys.exit('missing images: ' + ', '.join(missing))
for i in used:
    text = text.replace('/_blob/' + i, './assets/' + files[i])
flow = json.loads(text)

if os.path.isdir(out):
    shutil.rmtree(out)
os.makedirs(os.path.join(out, 'assets'))
shutil.copyfile(os.path.join(ROOT, 'network-upgrade-ni.html'), os.path.join(out, 'index.html'))
for i in used:
    shutil.copyfile(os.path.join(img_dir, files[i]), os.path.join(out, 'assets', files[i]))
snap_id = hashlib.sha256(json.dumps(flow, sort_keys=True).encode()).hexdigest()[:16]
json.dump({'snapshotId': snap_id, 'builtAt': int(time.time()), 'flow': flow},
          open(os.path.join(out, 'flow.json'), 'w', encoding='utf-8'), ensure_ascii=False)
open(os.path.join(out, '_headers'), 'w').write(
    "/flow.json\n  Cache-Control: no-cache\n"
    "/\n  Cache-Control: no-cache\n"
    "/index.html\n  Cache-Control: no-cache\n"
    "/assets/*\n  Cache-Control: public, max-age=31536000, immutable\n"
    "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n")
print(f'built {out}: {len(flow["blocks"])} blocks, {len(used)} images, snapshot {snap_id}')

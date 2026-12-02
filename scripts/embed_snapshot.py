#!/usr/bin/env python3
"""Bake a flow snapshot into a copy of the page (for the published claude.ai link).

    python3 scripts/embed_snapshot.py <flow-source.json> <out.html>

<flow-source.json> is the shared-store document ({"flow": "<json string>", ...}) or a plain flow export.
The repository copy of network-upgrade-ni.html keeps an empty slot; only the output file carries data.
"""
import hashlib, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src, out = sys.argv[1], sys.argv[2]
raw = json.load(open(src, encoding='utf-8'))
flow = json.loads(raw['flow']) if isinstance(raw.get('flow'), str) else raw.get('flow', raw)
if not isinstance(flow.get('blocks'), list):
    sys.exit('not a flow file')
snap_id = hashlib.sha256(json.dumps(flow, sort_keys=True).encode()).hexdigest()[:16]
payload = json.dumps({'snapshotId': snap_id, 'flow': flow}, ensure_ascii=False, separators=(',', ':'))
payload = payload.replace('<', '\\u003c')            # never closes the <script> tag
page = open(os.path.join(ROOT, 'network-upgrade-ni.html'), encoding='utf-8').read()
slot = '<script type="application/json" id="flowSnapshot"></script>'
assert page.count(slot) == 1, 'snapshot slot not found'
page = page.replace(slot, f'<script type="application/json" id="flowSnapshot">{payload}</script>')
# build stamp: when it was built + which flow it carries (shown in Settings → Version and on hover of the title)
import datetime
stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%d %b %Y %H:%M UTC') + ' · ' + snap_id[:8]
meta = '<meta name="build" id="buildStamp" content="">'
assert page.count(meta) == 1, 'build stamp slot not found'
page = page.replace(meta, f'<meta name="build" id="buildStamp" content="{stamp}">')
open(out, 'w', encoding='utf-8').write(page)
print(f'embedded snapshot {snap_id} ({len(payload) // 1024} KB), build "{stamp}" into {out}')

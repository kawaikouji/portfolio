#!/usr/bin/env python3
"""Fetch latest update timestamps from Google Play for all apps in assets/apps.json,
sort apps newest-updated-first, and regenerate assets/data.js + static app pages.
"""

import concurrent.futures
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path('/Users/kawai/python/bunyan_portfolio_lp')
APPS_JSON = ROOT / 'assets' / 'apps.json'
DATA_JS = ROOT / 'assets' / 'data.js'
GEN_SCRIPT = ROOT / 'scripts' / 'generate_app_pages.py'


def fetch_update_info(app: dict) -> dict:
    app_id = app['id']
    url = f'https://play.google.com/store/apps/details?id={app_id}&hl=ja&gl=jp'
    req = urllib.request.Request(
        url,
        headers={
            'User-Agent': (
                'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
                'AppleWebKit/537.36 (KHTML, like Gecko) '
                'Chrome/120.0.0.0 Safari/537.36'
            )
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            html = resp.read().decode('utf-8', errors='ignore')
        m = re.search(r"AF_initDataCallback\(\{key:\s*'ds:5'.*?data:(.*?), sideChannel:", html, re.S)
        if not m:
            return app
        data = json.loads(m.group(1))
        d = data[1][2]

        # Extract latest update date & timestamp (d[145] if present, else d[10])
        date_block = None
        if len(d) > 145 and isinstance(d[145], list) and d[145] and isinstance(d[145][0], list):
            date_block = d[145][0]
        elif len(d) > 10 and isinstance(d[10], list) and d[10]:
            date_block = d[10]

        if date_block and len(date_block) >= 2 and isinstance(date_block[0], str):
            norm_date = date_block[0].replace('/', '-')
            app['updated_at'] = norm_date
            app.pop('updated_date', None)
            if isinstance(date_block[1], list) and date_block[1] and date_block[1][0] is not None:
                app['updated_ts'] = int(date_block[1][0])
            else:
                parts = norm_date.split('-')
                if len(parts) == 3 and all(p.isdigit() for p in parts):
                    from datetime import datetime, timezone
                    app['updated_ts'] = int(datetime(int(parts[0]), int(parts[1]), int(parts[2]), tzinfo=timezone.utc).timestamp())
        elif date_block and isinstance(date_block[0], str):
            app['updated_at'] = date_block[0].replace('/', '-')
            app.pop('updated_date', None)

        # Refresh title, summary, icon, screenshots if available
        if d[0] and d[0][0]:
            app['title'] = d[0][0]
        if len(d) > 73 and d[73] and d[73][0] and d[73][0][1]:
            app['catchphrase'] = d[73][0][1]
        if len(d) > 72 and d[72] and d[72][0] and d[72][0][1]:
            app['description'] = d[72][0][1].replace('\n', '<br>')
        if len(d) > 95 and d[95] and d[95][0] and d[95][0][3] and d[95][0][3][2]:
            app['icon'] = d[95][0][3][2]
        if len(d) > 78 and d[78] and d[78][0]:
            screens = [s[3][2] for s in d[78][0] if s and len(s) > 3 and s[3] and len(s[3]) > 2]
            if screens:
                app['screenshots'] = screens
    except Exception as exc:
        print(f'Warn: failed to fetch {app_id}: {exc}', file=sys.stderr)
    return app


def main() -> None:
    apps = json.loads(APPS_JSON.read_text(encoding='utf-8'))
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
        updated = list(ex.map(fetch_update_info, apps))

    # Sort newest updated first (descending updated_at YYYY-MM-DD, then updated_ts)
    updated.sort(
        key=lambda a: (str(a.get('updated_at') or ''), int(a.get('updated_ts') or 0)),
        reverse=True,
    )

    APPS_JSON.write_text(json.dumps(updated, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    DATA_JS.write_text(
        'window.APPS_DATA = ' + json.dumps(updated, ensure_ascii=False, indent=2) + ';\n',
        encoding='utf-8',
    )

    subprocess.run([sys.executable, str(GEN_SCRIPT)], check=True)

    print(f'Synced {len(updated)} apps. Top 10 newest:')
    for i, a in enumerate(updated[:10], 1):
        print(f"  {i}. {a.get('updated_at', '?')} | {a['id']} | {a['title']}")


if __name__ == '__main__':
    main()

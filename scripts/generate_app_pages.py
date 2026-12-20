#!/usr/bin/env python3
"""Generate static SEO/OGP detail pages for every app in assets/apps.json."""

from datetime import date
import html
import json
from pathlib import Path
from urllib.parse import quote

ROOT = Path('/Users/kawai/python/bunyan_portfolio_lp')
APPS_JSON = ROOT / 'assets' / 'apps.json'
APPS_DIR = ROOT / 'apps'
SITEMAP_PATH = ROOT / 'sitemap.xml'
BASE_URL = 'https://kawaikouji.github.io/portfolio'


def esc(value: str) -> str:
    return html.escape(value or '', quote=True)


def render_app_page(app: dict, related: list[dict]) -> str:
    app_id = app['id']
    title = app.get('title', app_id)
    catchphrase = app.get('catchphrase', '')
    category_label = app.get('category_label', '')
    badge = app.get('badge', '')
    icon = app.get('icon', '')
    screenshots = app.get('screenshots') or []
    og_image = screenshots[0] if screenshots else icon
    play_url = app.get('url') or app.get('play_url') or ''
    ios_url = app.get('ios_url') or ''
    updated_at = app.get('updated_at') or ''
    canonical = f'{BASE_URL}/apps/{app_id}/'

    page_title = f'{title} | bu-nyan Apps'
    meta_desc = (catchphrase or f'{title}のアプリ紹介ページ。').strip()
    if len(meta_desc) > 155:
        meta_desc = meta_desc[:152] + '...'

    share_text = f'{title} - {catchphrase}'
    x_share = f'https://twitter.com/intent/tweet?text={quote(share_text)}&url={quote(canonical)}'
    line_share = f'https://social-plugins.line.me/lineit/share?url={quote(canonical)}'

    ld_data = {
        '@context': 'https://schema.org',
        '@type': 'SoftwareApplication',
        'name': title,
        'description': catchphrase,
        'operatingSystem': 'Android, iOS' if ios_url else 'Android',
        'applicationCategory': category_label,
        'url': canonical,
        'image': icon or og_image,
        'downloadUrl': play_url,
        'author': {
            '@type': 'Person',
            'name': '川合孝次 (bu-nyan)',
        },
        'offers': {
            '@type': 'Offer',
            'price': '0',
            'priceCurrency': 'JPY',
        },
    }
    if updated_at:
        ld_data['dateModified'] = updated_at
    ld_json = json.dumps(ld_data, ensure_ascii=False, indent=2)

    highlights_html = '\n'.join(
        f'          <li class="highlight-item"><span class="highlight-bullet">★</span><span>{esc(h)}</span></li>'
        for h in (app.get('highlights') or [])
    )
    tags_html = '\n'.join(
        f'          <span class="tag-pill">#{esc(t)}</span>'
        for t in (app.get('tags') or [])
    )
    screens_html = '\n'.join(
        f'          <img src="{esc(s)}" alt="{esc(title)} スクリーンショット {i + 1}" loading="lazy">'
        for i, s in enumerate(screenshots)
    )
    desc_html = app.get('description') or esc(catchphrase)

    related_html = '\n'.join(
        f'''          <a href="../{esc(r['id'])}/" class="related-app-card">
            <img src="{esc(r.get('icon', ''))}" alt="{esc(r.get('title', ''))}" loading="lazy">
            <div>
              <div style="font-weight:700;font-size:0.95rem;">{esc(r.get('title', ''))}</div>
              <div style="font-size:0.8rem;color:var(--text-secondary,#94a3b8);">{esc(r.get('category_label', ''))}</div>
            </div>
          </a>'''
        for r in related
    )

    ios_btn = ''
    if ios_url:
        ios_btn = f'''
            <a href="{esc(ios_url)}" target="_blank" rel="noopener noreferrer" class="btn-app-store" style="padding: 12px 24px; font-size: 0.95rem;">
              App Store で入手
            </a>'''

    ios_pill = '<span class="platform-pill ios">iOS</span>' if ios_url else ''
    updated_at = app.get('updated_at') or ''
    updated_pill = f'<span class="app-updated-at">更新: {esc(updated_at.replace("-", "/"))}</span>' if updated_at else ''

    return f'''<!DOCTYPE html>
<html lang="ja" data-theme="dark">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(page_title)}</title>
  <meta name="description" content="{esc(meta_desc)}">
  <link rel="canonical" href="{esc(canonical)}">

  <!-- Open Graph / SNS Share -->
  <meta property="og:title" content="{esc(page_title)}">
  <meta property="og:description" content="{esc(meta_desc)}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="bu-nyan Apps">
  <meta property="og:locale" content="ja_JP">
  <meta property="og:url" content="{esc(canonical)}">
  <meta property="og:image" content="{esc(og_image)}">

  <!-- Twitter Card -->
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(page_title)}">
  <meta name="twitter:description" content="{esc(meta_desc)}">
  <meta name="twitter:image" content="{esc(og_image)}">

  <script type="application/ld+json">
{ld_json}
  </script>

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=BIZ+UDPGothic:wght@400;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../../css/style.css?v=10">
  <link rel="icon" type="image/png" href="{esc(icon)}">
</head>
<body>
  <nav class="app-page-nav">
    <div class="container app-page-nav-inner">
      <a href="../../" class="btn-back-home">← アプリ一覧へ戻る</a>
      <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;">
        <a href="https://docs.google.com/forms/d/e/1FAIpQLScV5E5QGL61s8zZIvySKyfEcLAcTuBazLTQgSUdK3nuDfld-w/viewform?usp=dialog" target="_blank" rel="noopener noreferrer" class="btn-header-contact">お仕事の依頼はこちら</a>
        <a href="https://forms.gle/MFsZmNkRYdaiN6ff9" target="_blank" rel="noopener noreferrer" class="btn-header-inquiry">お問い合わせ</a>
      </div>
    </div>
  </nav>

  <main class="container app-detail-main">
    <article class="app-detail-card">
      <div class="app-detail-hero">
        <img src="{esc(icon)}" alt="{esc(title)} アイコン" class="app-detail-icon">
        <div style="flex:1;min-width:240px;">
          <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
            <span class="card-badge">{esc(badge or category_label)}</span>
            <span class="platform-pill android">Android</span>
            {ios_pill}
            {updated_pill}
          </div>
          <h1 class="app-detail-title">{esc(title)}</h1>
          <p class="app-detail-catchphrase">{esc(catchphrase)}</p>
          <div class="app-tags">
{tags_html}
          </div>
          <div style="display:flex;gap:12px;flex-wrap:wrap;margin-top:18px;">
            <a href="{esc(play_url)}" target="_blank" rel="noopener noreferrer" class="btn-play-store" style="padding: 12px 24px; font-size: 0.95rem;">
              Google Play で入手
            </a>{ios_btn}
          </div>
        </div>
      </div>

      <div class="modal-share-bar">
        <span class="modal-share-label">このアプリをシェア:</span>
        <a href="{esc(x_share)}" target="_blank" rel="noopener noreferrer" class="btn-share btn-share-x">𝕏 でシェア</a>
        <a href="{esc(line_share)}" target="_blank" rel="noopener noreferrer" class="btn-share btn-share-line">LINE で送る</a>
        <button type="button" class="btn-share btn-share-copy" onclick="navigator.clipboard&&navigator.clipboard.writeText('{esc(canonical)}').then(()=>{{this.textContent='コピーしました！';setTimeout(()=>{{this.textContent='URLをコピー';}},1800);}})">URLをコピー</button>
      </div>

      <section class="app-detail-section">
        <h2>主な特徴</h2>
        <ul class="app-highlights">
{highlights_html}
        </ul>
      </section>

      <section class="app-detail-section">
        <h2>スクリーンショット</h2>
        <div class="app-detail-screens">
{screens_html}
        </div>
      </section>

      <section class="app-detail-section">
        <h2>アプリ詳細</h2>
        <div class="app-detail-description">{desc_html}</div>
      </section>

      <section class="app-detail-section">
        <h2>同じカテゴリのアプリ</h2>
        <div class="related-apps-grid">
{related_html}
        </div>
      </section>
    </article>
  </main>
</body>
</html>
'''


def main() -> None:
    apps = json.loads(APPS_JSON.read_text(encoding='utf-8'))
    APPS_DIR.mkdir(exist_ok=True)

    for app in apps:
        app_id = app['id']
        cat = app.get('category')
        related = [a for a in apps if a['id'] != app_id and a.get('category') == cat][:4]
        out_dir = APPS_DIR / app_id
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / 'index.html').write_text(render_app_page(app, related), encoding='utf-8')

    today = date.today().isoformat()
    sitemap_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
        '  <url>',
        f'    <loc>{BASE_URL}/</loc>',
        f'    <lastmod>{today}</lastmod>',
        '    <changefreq>weekly</changefreq>',
        '    <priority>1.0</priority>',
        '  </url>',
    ]
    for app in apps:
        sitemap_lines.extend([
            '  <url>',
            f'    <loc>{BASE_URL}/apps/{app["id"]}/</loc>',
            f'    <lastmod>{today}</lastmod>',
            '    <changefreq>monthly</changefreq>',
            '    <priority>0.8</priority>',
            '  </url>',
        ])
    sitemap_lines.append('</urlset>')
    SITEMAP_PATH.write_text('\n'.join(sitemap_lines) + '\n', encoding='utf-8')
    print(f'Generated {len(apps)} static app pages and sitemap.xml ({len(apps) + 1} URLs).')


if __name__ == '__main__':
    main()

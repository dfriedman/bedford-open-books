import json
import os
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOCS_DIR = os.path.join(BASE_DIR, 'docs')
os.makedirs(DOCS_DIR, exist_ok=True)

with open(os.path.join(BASE_DIR, 'manifest.json'), 'r', encoding='utf-8') as f:
    docs = json.load(f)

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

def slugify(s):
    s = re.sub(r'[^\w\s-]', '', s).strip()
    s = re.sub(r'[\s_-]+', '_', s)
    return s[:90]

def detect_ext(resp, first_bytes):
    ct = (resp.headers.get('Content-Type') or '').lower()
    cd = resp.headers.get('Content-Disposition') or ''
    m = re.search(r'filename="?([^";]+)"?', cd, re.I)
    if m:
        _, ext = os.path.splitext(m.group(1).strip())
        if ext and len(ext) <= 6:
            return ext.lower()
    if first_bytes.startswith(b'%PDF'):
        return '.pdf'
    if first_bytes.startswith(b'PK\x03\x04'):
        if 'presentation' in ct or 'powerpoint' in ct:
            return '.pptx'
        if 'spreadsheet' in ct or 'excel' in ct:
            return '.xlsx'
        if 'word' in ct:
            return '.docx'
        return '.zip'
    if 'pdf' in ct:
        return '.pdf'
    if 'powerpoint' in ct or 'presentation' in ct:
        return '.pptx'
    if 'msword' in ct:
        return '.doc'
    if 'excel' in ct:
        return '.xls'
    return '.bin'

def download_one(item):
    sec_dir = os.path.join(DOCS_DIR, slugify(item['section']))
    os.makedirs(sec_dir, exist_ok=True)
    doc_id = re.search(r'/View/(\d+)/', item['href'])
    prefix = doc_id.group(1) + '_' if doc_id else ''
    base_name = prefix + slugify(item['title'])
    url = item['url']
    for attempt in range(2):
        try:
            r = requests.get(url, headers=HEADERS, timeout=60, allow_redirects=True)
            r.raise_for_status()
            data = r.content
            ext = detect_ext(r, data[:16])
            # Avoid double extension like _PDF.pdf
            if base_name.lower().endswith('_pdf') and ext == '.pdf':
                base_name = base_name[:-4]
            elif base_name.lower().endswith('_ppt') and ext in ('.ppt', '.pptx'):
                base_name = base_name[:-4]
            out_path = os.path.join(sec_dir, base_name + ext)
            with open(out_path, 'wb') as f:
                f.write(data)
            return {
                'section': item['section'],
                'title': item['title'],
                'url': url,
                'path': out_path,
                'size': len(data),
                'content_type': r.headers.get('Content-Type', ''),
                'status': 'ok'
            }
        except Exception as e:
            err = str(e)
    return {
        'section': item['section'],
        'title': item['title'],
        'url': url,
        'path': None,
        'size': 0,
        'status': f'error: {err}'
    }

results = []
with ThreadPoolExecutor(max_workers=5) as ex:
    futs = [ex.submit(download_one, d) for d in docs]
    for fut in as_completed(futs):
        res = fut.result()
        results.append(res)
        print(f"[{res['status']}] {res['size']:>10,} bytes | {res['section']} | {res['title']} -> {os.path.basename(res['path']) if res['path'] else 'NONE'}")

results.sort(key=lambda x: (x['section'], x['title']))
with open(os.path.join(BASE_DIR, 'download_log.json'), 'w', encoding='utf-8') as f:
    json.dump(results, f, indent=2)

ok = sum(1 for r in results if r['status'] == 'ok')
total_mb = sum(r['size'] for r in results) / (1024 * 1024)
print(f"\nDownloaded {ok}/{len(results)} files ({total_mb:.2f} MB total).")

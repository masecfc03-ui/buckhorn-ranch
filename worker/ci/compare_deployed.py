"""Compare the Worker code that is live on Cloudflare with worker/index.js in this repo.
Prints sizes, hashes and a count of differing lines only. Never prints code."""
import difflib, email, hashlib, sys

headers_path, body_path, repo_path = sys.argv[1:4]
ctype = ''
for line in open(headers_path, encoding='latin-1'):
    if line.lower().startswith('content-type:'):
        ctype = line.split(':', 1)[1].strip()
raw = open(body_path, 'rb').read()
parts = []
if ctype.lower().startswith('multipart/'):
    msg = email.message_from_bytes(b'Content-Type: ' + ctype.encode() + b'\r\n\r\n' + raw)
    for p in msg.walk():
        if p.is_multipart():
            continue
        name = p.get_param('name', header='content-disposition') or p.get_filename() or '?'
        parts.append((name, p.get_payload(decode=True) or b''))
else:
    parts.append(('body', raw))
print('response content-type:', ctype.split(';')[0] or '(none)', '| parts:', [(n, len(b)) for n, b in parts])
deployed = max(parts, key=lambda t: len(t[1]))[1]
repo = open(repo_path, 'rb').read()
norm = lambda b: b.replace(b'\r\n', b'\n').strip()
d, r = norm(deployed), norm(repo)
print('deployed bytes:', len(d), 'sha256:', hashlib.sha256(d).hexdigest()[:16])
print('repo bytes:    ', len(r), 'sha256:', hashlib.sha256(r).hexdigest()[:16])
if d == r:
    print('RESULT: IDENTICAL')
else:
    dl, rl = d.decode('utf-8', 'replace').split('\n'), r.decode('utf-8', 'replace').split('\n')
    changed = sum(1 for l in difflib.unified_diff(dl, rl, lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---'))
    print('RESULT: DIFFERENT | deployed lines:', len(dl), '| repo lines:', len(rl), '| changed lines:', changed)

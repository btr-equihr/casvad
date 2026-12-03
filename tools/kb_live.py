"""Point every Knowledge Bank menu link at the live svad.org.in page. usage: kb_live.py <site_dir> <live_home.html>"""
import os, re, sys, posixpath
SITE, LIVE = sys.argv[1], sys.argv[2]
A = re.compile(r'(<a\b[^>]*?\bhref=")([^"]*)(")', re.S)
def block(s):
    i = s.find('Knowledge Bank&nbsp;')
    if i < 0: return None
    j = s.find('>Query</a>', i)
    return (i, j) if j > 0 else None
def hrefs(s, i, j): return [m.group(2) for m in A.finditer(s[i:j])]
live = open(LIVE, encoding='utf-8', errors='ignore').read()
li, lj = block(live)
lh = hrefs(live, li, lj)
home = open(os.path.join(SITE, 'index.html'), encoding='utf-8').read()
hi, hj = block(home)
hh = hrefs(home, hi, hj)
print('live links', len(lh), 'local links', len(hh))
assert len(lh) == len(hh), 'menu shapes differ'
mp = {}
for l, h in zip(lh, hh):
    if h != '#' and l != '#':
        mp[posixpath.normpath(h)] = 'https://svad.org.in' + l
print('mapped', len(mp))
n = bad = 0
for root, _, files in os.walk(SITE):
    for f in files:
        if not f.endswith('.html'): continue
        fp = os.path.join(root, f)
        s = open(fp, encoding='utf-8', errors='surrogateescape').read()
        b = block(s)
        if not b: continue
        i, j = b
        d = posixpath.dirname(os.path.relpath(fp, SITE).replace(os.sep, '/'))
        def sub(m):
            global bad
            h = m.group(2)
            if h == '#' or h.startswith('http'): return m.group(0)
            r = posixpath.normpath(posixpath.join(d, h))
            if r in mp: return m.group(1) + mp[r] + m.group(3)
            bad += 1; return m.group(0)
        seg = A.sub(sub, s[i:j])
        if seg != s[i:j]:
            s = s[:i] + seg + s[j:]
            open(fp, 'w', encoding='utf-8', errors='surrogateescape', newline='').write(s); n += 1
print('pages rewritten', n, 'unmapped links', bad)

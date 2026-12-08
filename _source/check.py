import re, os, io, sys, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
OUT = 'site'
bad = []
for f in glob.glob(os.path.join(OUT, '*.html')):
    s = io.open(f, encoding='utf-8').read()
    refs = re.findall(r'(?:href|src)="([^"#][^"]*)"', s)
    for r in refs:
        if r.startswith(('http', 'mailto:', 'tel:', 'viber:', 'data:', '//')):
            continue
        p = os.path.join(OUT, r.split('#')[0].split('?')[0])
        if not os.path.exists(p):
            bad.append((os.path.basename(f), r))
    # sanity: unbalanced quotes in attrs / stray template artifacts
    for marker in ['{', '}']:
        pass
if bad:
    for b in bad: print('BROKEN', b[0], '->', b[1])
else:
    print('OK: all internal links + assets resolve')

# check every downloaded image is actually used
used = set()
for f in glob.glob(os.path.join(OUT, '*.html')):
    s = io.open(f, encoding='utf-8').read()
    used |= set(re.findall(r'assets/images/([^"\')]+)', s))
allimg = set(os.listdir(os.path.join(OUT, 'assets', 'images')))
print('\nimages used: %d / %d' % (len(used & allimg), len(allimg)))
unused = sorted(allimg - used)
if unused: print('unused:', ', '.join(unused))

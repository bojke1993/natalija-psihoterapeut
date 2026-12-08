import re, html, sys, io, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
for f in sys.argv[1:]:
    s = open(f, encoding='utf-8').read()
    s = re.sub(r'(?is)<(script|style|head).*?</\1>', ' ', s)
    s = re.sub(r'(?is)<br\s*/?>', '\n', s)
    s = re.sub(r'(?is)</(p|div|h[1-6]|li|section|td)>', '\n', s)
    s = re.sub(r'(?is)<[^>]+>', ' ', s)
    s = html.unescape(s)
    s = re.sub(r'[ \t\xa0]+', ' ', s)
    s = re.sub(r'\n *\n+', '\n', s)
    print('===== ' + f)
    print(s.strip())

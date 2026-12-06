import json, re, sys
B = '/home/claude/fil/build/'
K = json.load(open(B + 'konspekt.json', encoding='utf8'))

# ---------- tests ----------
T = {}
for fn in ['tests1.txt', 'tests2.txt', 'tests3.txt', 'tests4.txt', 'tests5.txt']:
    q = None
    for ln, line in enumerate(open(B + fn, encoding='utf8'), 1):
        line = line.rstrip('\n')
        if not line.strip(): continue
        if line.startswith('@'):
            q = int(line[1:]); T.setdefault(q, []); continue
        f = line.split('|'); t = f[0]
        where = f'{fn}:{ln}'
        if t == 'c':
            assert len(f) >= 5, where
            item = {'t': 'c', 'q': f[1], 'o': f[2:-1], 'e': f[-1]}
        elif t == 'e':
            st = f[1:-1]; wrong = [i for i, s in enumerate(st) if s.startswith('!')]
            assert len(wrong) == 1 and len(st) >= 3, where
            item = {'t': 'e', 'o': [s.lstrip('!') for s in st], 'a': wrong[0], 'e': f[-1]}
        elif t == 'm':
            pairs = [p.split('=', 1) for p in f[2:-1]]
            assert all(len(p) == 2 for p in pairs) and len(pairs) >= 2, where
            item = {'t': 'm', 'q': f[1], 'p': pairs, 'e': f[-1]}
        elif t == 'o':
            assert len(f) >= 4, where
            item = {'t': 'o', 'q': f[1], 'i': f[2:-1], 'e': f[-1]}
        else:
            raise SystemExit('bad type ' + where)
        T[q].append(item)
missing = [n for n in range(1, 91) if n not in T]
assert not missing, missing

# ---------- inserts ----------
INS = []
raw = open(B + 'inserts.txt', encoding='utf8').read().split('### ')[1:]
for chunk in raw:
    head, *body = chunk.strip('\n').split('\n')
    qs, kind, author, work = [h.strip() for h in head.split('|', 3)]
    note = ''; paras = []; cur = []; read = None
    for l in body:
        if l.startswith('>>'): note = l[2:].strip(); continue
        if l.startswith('@@'):
            t, _, u = l[2:].partition('||'); read = {'t': t.strip(), 'u': u.strip() or None}; continue
        if not l.strip():
            if cur: paras.append(' '.join(cur)); cur = []
        else: cur.append(l.strip())
    if cur: paras.append(' '.join(cur))
    INS.append({'q': [int(v) for v in qs.split(',')], 'k': kind, 'a': author, 'w': work, 'p': paras, 'n': note, 'r': read})

# ---------- references ----------
REF = {'N': [], 'T': [], 'D': []}
for line in open(B + 'refs.txt', encoding='utf8'):
    if not line.strip(): continue
    k, a, b, c = line.rstrip('\n').split('|')
    REF[k].append({'h': a, 'd': b, 'q': [int(v) for v in c.split(',')]})

# ---------- assemble ----------
Q = []
for item in K:
    n = item['n']
    blocks = item['blocks']
    plan = next((b['t'] for b in blocks if b['l'].startswith('План устного')), '')
    thesis = next((b['t'] for b in blocks if b['l'] == 'Тезис.'), '')
    Q.append({'n': n, 'title': item['title'], 'thesis': thesis, 'plan': plan,
              'blocks': [b for b in blocks if b['l'] not in ('Тезис.', 'План устного ответа.')],
              'src': item['src'], 'tests': T[n]})

ver = sys.argv[1] if len(sys.argv) > 1 else 'dev'
data = {'version': ver, 'questions': Q, 'inserts': INS, 'refs': REF}
js = 'window.PHIL=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n'
open('/home/claude/fil/app/data.js', 'w', encoding='utf8').write(js)
nt = sum(len(v) for v in T.values())
print('questions', len(Q), 'tests', nt, 'inserts', len(INS), 'refs', {k: len(v) for k, v in REF.items()}, 'bytes', len(js.encode()))
print('min tests per q', min(len(v) for v in T.values()), 'questions with inserts', len({q for i in INS for q in i['q']}))

import re, json, html
D='/home/claude/w2/word/'
x=open(D+'document.xml',encoding='utf8').read()
rels=open(D+'_rels/document.xml.rels',encoding='utf8').read()
R={}
for m in re.finditer(r'<Relationship ([^>]*)/>',rels):
    a=m.group(1); i=re.search(r'Id="([^"]+)"',a).group(1); t=re.search(r'Target="([^"]+)"',a).group(1); R[i]=html.unescape(t)
def para_parts(p):
    """return list of (kind,text,url,bold)"""
    out=[]
    for m in re.finditer(r'<w:hyperlink r:id="([^"]+)">(.*?)</w:hyperlink>|<w:r>(.*?)</w:r>|<w:r/>',p):
        if m.group(1):
            t=''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>',m.group(2)))
            out.append(('link',html.unescape(t),R.get(m.group(1)),False))
        elif m.group(3) is not None:
            r=m.group(3); t=''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>',r))
            out.append(('text',html.unescape(t),None,'<w:b/>' in r))
    return out
Q=[]
for q in range(1,91):
    a=x.find(f'w:name="Q{q}"'); b=x.find('w:name="Q',a+10)
    seg=x[a:b]
    paras=re.findall(r'<w:p>.*?</w:p>',x[x.rfind('<w:p>',0,a):x.rfind('<w:p>',0,b)])
    title=None; blocks=[]; sources=[]; insrc=False
    for p in paras:
        parts=para_parts(p)
        txt=''.join(t for k,t,u,bd in parts)
        if 'Heading1' in p: title=txt.strip(); continue
        if not txt.strip(): continue
        if txt.strip()=='Источники к ответу': insrc=True; continue
        if insrc:
            m=re.match(r'\s*(\d+)\.\s*(.*)',txt)
            url=next((u for k,t,u,bd in parts if k=='link'),None)
            sources.append({'n':int(m.group(1)),'t':m.group(2).strip(),'u':url}); continue
        label=''
        if parts and parts[0][0]=='text' and parts[0][3]:
            label=parts[0][1].strip(); rest=parts[1:]
        else: rest=parts
        body=''.join(t for k,t,u,bd in rest).strip()
        blocks.append({'l':label,'t':body})
    m=re.match(r'(\d+)\.\s*(.*)',title)
    Q.append({'n':q,'title':m.group(2).strip().rstrip('.:').strip(),'blocks':blocks,'src':sources})
json.dump(Q,open('konspekt.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
labels={}
for qq in Q:
    for b in qq['blocks']: labels[b['l']]=labels.get(b['l'],0)+1
print(sorted(labels.items(),key=lambda z:-z[1])[:40])
print(Q[13]['title'], [b['l'] for b in Q[13]['blocks']])
print(sum(len(json.dumps(q,ensure_ascii=False)) for q in Q))

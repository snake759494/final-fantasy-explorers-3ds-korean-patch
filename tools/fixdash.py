import sys,re;sys.path.insert(0,'tools')
from msg import parse,build
D='――'
def fix(s):
    o=s
    s=s.replace('무서―― 아니','무서…… 아니')
    s=re.sub(r'(^|\n|\r\n|：)――(?!―) ?',r'\1',s)          # leading pause dash
    s=re.sub(r'([.!?。！？…]) ――',r'\1 ',s)                  # after sentence end
    s=re.sub(r'――(?=$|\r?\n)','……',s)                       # trailing
    s=re.sub(r'(?<=[가-힣])――(?=[가-힣])',', ',s)          # apposition
    return s
tot=0;out={}
for n in ('0641427059','3985733386'):
    b=open(f'ko/out/{n}.raw','rb').read()
    e,o=parse(b);ne=[]
    for i,(h,s) in enumerate(e):
        t=fix(s)
        if t!=s: tot+=1
        ne.append((h,t))
    out[n]=build(ne)+b[o:]
    left=[t for h,t in ne if D in t]
    print(n,'remaining',len(left),[l[:40] for l in left])
print('changed',tot)
import pickle;pickle.dump(out,open('msgfix.pkl','wb'))

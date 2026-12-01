import sys,struct,re;sys.path.insert(0,'tools')
from darc import parse as dparse
JP=re.compile(r'[\u3040-\u30ff\u3400-\u9fff]')
def txts(b):
    out=[]
    for i,isdir,name,a,c in dparse(bytes(b)):
        if isdir or not name.endswith('.bclyt'): continue
        hs=struct.unpack_from('<H',b,a+6)[0];nb=struct.unpack_from('<I',b,a+0x10)[0];o=a+hs
        for k in range(nb):
            m=bytes(b[o:o+4]);sz=struct.unpack_from('<I',b,o+4)[0]
            if m==b'txt1':
                ln,rl=struct.unpack_from('<HH',b,o+0x4c);to=struct.unpack_from('<I',b,o+0x58)[0]
                if ln: out.append((name,bytes(b[o+0x14:o+0x2c]).rstrip(b'\0').decode('ascii','replace'),o,to,ln,bytes(b[o+to:o+to+ln]).decode('utf-16le').rstrip('\0')))
            o+=sz
    return out
if __name__=='__main__':
    for n in sys.argv[1:]:
        j=txts(open('jp/dec/'+n,'rb').read());k=txts(open('ko/dec/'+n,'rb').read());u=txts(open('upd/udec/'+n,'rb').read())
        print(n,len(j),len(k),len(u))
        mp={}
        for a,b in zip(j,k):
            assert a[:2]==b[:2]
            if JP.search(a[5]): mp[(a[0],a[1],a[5])]=b[5]
        mt={}
        for a,b in zip(j,k):
            if JP.search(a[5]): mt.setdefault(a[5],b[5])
        miss=[x for x in u if JP.search(x[5]) and (x[0],x[1],x[5]) not in mp]
        for x in miss: print('  MISS',x[0],x[1],repr(x[5]),'->',repr(mt.get(x[5])))

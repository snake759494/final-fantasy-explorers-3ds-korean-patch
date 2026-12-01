import struct,sys
def al(x): return (x+63)//64*64
def info(p):
    f=open(p,'rb').read()
    hs,typ,ver,cs,tks,tmds,ms,cons=struct.unpack_from('<IHHIIIIQ',f,0)
    o=al(hs);co=al(o+cs);to=al(co+tks);mo=al(to+tmds);c0=al(mo+ms)
    tik=f[co:co+tks];tmd=f[to:to+tmds]
    sig=struct.unpack('>I',tmd[:4])[0];sl={0x10003:0x240,0x10004:0x140,0x10005:0x80}[sig]
    tsig=struct.unpack('>I',tik[:4])[0];tsl={0x10003:0x240,0x10004:0x140,0x10005:0x80}[tsig]
    tk=tik[tsl+0x7f:tsl+0x8f];kx=tik[tsl+0xb1]
    h=sl;tid=tmd[h+0x4c:h+0x54].hex();n=struct.unpack('>H',tmd[h+0x9e:h+0xa0])[0]
    cr=h+0xc4+64*36;out=[];off=c0
    for i in range(n):
        cid,idx,ty,sz=struct.unpack_from('>IHHQ',tmd,cr+i*48);out.append((cid,idx,ty,sz,off));off+=sz
    return dict(tid=tid,titlekey=tk.hex(),kyidx=kx,contents=out,data=f)
if __name__=='__main__':
    for p in sys.argv[1:]:
        d=info(p);print(d['tid'],d['titlekey'],d['kyidx'],[(hex(a),b,hex(c),s,o) for a,b,c,s,o in d['contents']])
        for a,b,c,s,o in d['contents']: print('  ',d['data'][o+0x100:o+0x104])

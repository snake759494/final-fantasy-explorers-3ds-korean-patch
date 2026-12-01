import sys,os;sys.path.insert(0,'tools')
from ctr import *
p,out=sys.argv[1],sys.argv[2]
f=open(p,'rb');i=ncch_info(f,0);os.makedirs(out,exist_ok=True)
print(hex(i['h'][0x18f]),i['exefs'],i['romfs'])
if i['exefs'][1]: exefs_extract(f,i['exefs'][0],out+'/exefs')
if i['romfs'][1]: romfs_extract(f,i['romfs'][0],out+'/romfs')

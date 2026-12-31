"""Read-only Windows PE layout viewer. Input is never loaded as executable code."""
from pathlib import Path
import hashlib
import os
import stat
import struct

LIMIT = 16*1024*1024

def read_local(path):
    p=Path(path)
    if not p.is_absolute() or str(p).startswith(("\\\\","//")) or p.suffix.lower() not in {".exe",".dll"}:
        raise ValueError("Choose a local .exe or .dll.")
    if os.name=="nt" and (":" in str(p)[2:] or os.path.isreserved(p)):
        raise ValueError("Only ordinary local files are supported.")
    if any(x.is_symlink() or getattr(x,"is_junction",lambda:False)() for x in (p,*p.parents)):
        raise ValueError("Linked paths are not supported.")
    before=p.stat()
    if not stat.S_ISREG(before.st_mode) or before.st_nlink!=1 or not 0<before.st_size<=LIMIT:
        raise ValueError("Choose a single regular file up to 16 MiB.")
    with p.open("rb") as stream:
        data=stream.read(LIMIT+1)
        after=os.fstat(stream.fileno())
    if len(data)!=before.st_size or after.st_mtime_ns!=before.st_mtime_ns or not os.path.samestat(before,after):
        raise ValueError("File changed while reading. Try again.")
    return data

def inspect(data):
    if not 64<=len(data)<=LIMIT or data[:2]!=b'MZ':
        raise ValueError("Expected a Windows PE image.")
    off=struct.unpack_from('<I',data,60)[0]
    if off<64 or off+26>len(data) or data[off:off+4]!=b'PE\0\0':
        raise ValueError("Missing PE header.")
    machine,count,_,_,_,size,flags,magic=struct.unpack_from('<HHIIIHHH',data,off+4)
    base=off+24+size
    end=base+count*40
    if not 1<=count<=96 or end>len(data) or size<{267:96,523:112}.get(magic,65536):
        raise ValueError("Unsupported or incomplete section table.")
    cpu={0x14c:'x86',0x8664:'x64',0xaa64:'ARM64',0x1c4:'ARM'}.get(machine,hex(machine))
    rows=[]
    for i in range(count):
        at=base+40*i
        raw,offset=struct.unpack_from('<II',data,at+16)
        if raw and (offset<end or raw+offset>len(data)):
            raise ValueError("Section extends outside the available file layout.")
        name=''.join(chr(c) if 32<=c<127 else '?' for c in data[at:at+8].split(b'\0')[0])
        rows.append((name or '(empty)',raw))
    return {'Type':'DLL' if flags&0x2000 else 'EXE','CPU':cpu,'Format':'PE32+' if magic==523 else 'PE32',
            'Bytes':len(data),'SHA256':hashlib.sha256(data).hexdigest(),'Sections':tuple(rows)}

def describe(result,prior=None):
    lines=[f"{result['Type']}   /   {result['Format']}   /   {result['CPU']}   /   {result['Bytes']:,} bytes",
           "SHA-256",result['SHA256']]
    if prior:
        lines+=["","Compared with first file"]
        lines+=["Identical SHA-256" if prior['SHA256']==result['SHA256'] else "Different SHA-256"]
        for k in ('Type','CPU','Format','Bytes'):
            if prior[k]!=result[k]:lines.append(f"{k}   {prior[k]} -> {result[k]}")
        lines.append("Section layout "+("unchanged" if prior['Sections']==result['Sections'] else "changed"))
    lines+=["",f"Sections   {len(result['Sections'])}    /    raw sizes"]
    lines.extend(f"{i:02}   {name:10} {raw:>12,} bytes" for i,(name,raw) in enumerate(result['Sections'],1))
    lines+=["","Header metadata only. No malware or trust verdict."]
    return "\n".join(lines)

def sample():
    # Fictional metadata, no machine instructions.
    data=bytearray(1024)
    data[:2]=b'MZ'
    struct.pack_into('<I',data,60,128)
    data[128:132]=b'PE\0\0'
    struct.pack_into('<HHIIIHHH',data,132,0x8664,1,0,0,0,240,0x2000,523)
    data[392:397]=b'.demo'
    struct.pack_into('<II',data,408,512,512)
    return bytes(data)


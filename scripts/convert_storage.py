"""Lossless chunked SIFT uint8 representation conversion; one explicit output at a time."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import struct
import numpy as np
from data_io import digest, write_json

DTYPES={'u8':'u1','u16':'<u2','f16':'<f2','f32':'<f4','f64':'<f8'}


def convert(source, output, n, dtype, layout, chunk=32768):
    if chunk < 32 or chunk % 32:
        raise ValueError("chunk must be a positive multiple of 32")
    if output.exists() or output.with_suffix(output.suffix+'.part').exists():
        raise ValueError('output exists; preserve and use a new path')
    with source.open('rb') as stream:
        rows,d=struct.unpack('<II',stream.read(8))
    if not 0<n<=rows or not d or source.stat().st_size != 8+rows*d:
        raise ValueError('source shape/size mismatch')
    padded=(n+31)//32*32 if layout=='aosoa' else n
    bytes_needed=padded*d*np.dtype(DTYPES[dtype]).itemsize
    output.parent.mkdir(parents=True,exist_ok=True)
    if shutil.disk_usage(output.parent).free<bytes_needed+(256<<20):
        raise ValueError('insufficient disk reserve for requested representation')
    raw=np.memmap(source,dtype='u1',mode='r',offset=8,shape=(rows,d))
    temporary=output.with_suffix(output.suffix+'.part')
    shape=(d,n) if layout=='soa' else (padded//32,d,32) if layout=='aosoa' else (n,d)
    dest=np.memmap(temporary,dtype=DTYPES[dtype],mode='w+',shape=shape)
    logical=hashlib.sha256()
    for start in range(0,n,chunk):
        end=min(n,start+chunk)
        block=raw[start:end]
        converted=block.astype(DTYPES[dtype])
        if not np.array_equal(converted.astype('u1'),block):
            raise ValueError('representation is not lossless')
        logical.update(block.tobytes())
        if layout=='aos': dest[start:end]=converted
        elif layout=='soa': dest[:,start:end]=converted.T
        else:
            for b in range(start,end,32):
                count=min(32,end-b)
                dest[b//32,:,:]=0
                dest[b//32,:,:count]=converted[b-start:b-start+count].T
    dest.flush()
    # Verify logical readback in bounded chunks, independently of write layout.
    verified=hashlib.sha256()
    for start in range(0,n,chunk):
        end=min(n,start+chunk)
        block=(dest[start:end] if layout=='aos' else dest[:,start:end].T if layout=='soa'
               else dest[start//32:(end+31)//32].transpose(0,2,1).reshape(-1,d)[:end-start])
        if not np.array_equal(block,raw[start:end]): raise ValueError('readback mismatch')
        verified.update(block.astype('u1').tobytes())
    if logical.hexdigest()!=verified.hexdigest(): raise ValueError('logical checksum mismatch')
    del dest,raw
    temporary.rename(output)
    info=dict(schema_version=1,N=n,D=d,dtype=dtype,layout=layout,format='raw',block=32,
              bytes=bytes_needed,sha256=digest(output),logical_u8_sha256=logical.hexdigest(),
              source_sha256=digest(source),file=output.name)
    write_json(output.with_suffix(output.suffix+'.json'),info)
    return info


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--n',type=int,required=True)
    parser.add_argument('--dtype',choices=DTYPES,required=True)
    parser.add_argument('--layout',choices=['aos','soa','aosoa'],required=True)
    args=parser.parse_args()
    try: print(json.dumps(convert(args.source,args.output,args.n,args.dtype,args.layout),indent=2))
    except (OSError,ValueError) as error: parser.exit(2,f'BLOCKED: {error}\n')

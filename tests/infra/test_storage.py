import struct
import numpy as np
import pytest
from convert_storage import convert


@pytest.mark.parametrize('dtype',['u8','u16','f16','f32','f64'])
@pytest.mark.parametrize('layout',['aos','soa','aosoa'])
def test_lossless_storage(tmp_path,dtype,layout):
    source=tmp_path/'source.u8bin'
    source.write_bytes(struct.pack('<II',37,3)+bytes(range(111)))
    output=tmp_path/'representation.raw'
    info=convert(source,output,35,dtype,layout,chunk=32)
    assert info['N']==35 and info['D']==3
    assert output.stat().st_size==info['bytes']
    with pytest.raises(ValueError): convert(source,output,35,dtype,layout)


def test_u8_manifest_logical_prefix(tmp_path):
    from data_io import digest, verify_manifest, write_json
    source=tmp_path/'points.u8bin'
    source.write_bytes(struct.pack('<II',37,3)+bytes(range(111)))
    manifest=tmp_path/'manifest.json'
    write_json(manifest,dict(schema_version=1,algorithm='kmeans',dataset_id='prefix',N=5,D=3,K_reference=2,
               inputs=dict(points=dict(file=source.name,shape=[5,3],dtype='|u1',format='u8bin',
                                       bytes=source.stat().st_size,sha256=digest(source)))))
    assert verify_manifest(manifest,scan_arrays=True)['N']==5
    source.write_bytes(struct.pack('<II',4,3)+bytes(range(111)))
    with pytest.raises(ValueError,match='header/view'): verify_manifest(manifest)

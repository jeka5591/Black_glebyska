"""Read the glTF JSON chunks and verify the character's key material assignments."""
import json, struct, sys
from pathlib import Path
def check(path):
    with open(path, 'rb') as f:
        tag, version, size, length, kind = struct.unpack('<4sIII4s', f.read(20))
        assert (tag, version, size, kind) == (b'glTF', 2, Path(path).stat().st_size, b'JSON')
        doc = json.loads(f.read(length))
    assert len(doc['meshes']) == 7
    assert not doc.get('cameras') and not doc.get('animations')
    assert all('bufferView' in img for img in doc['images'])
    def source(slot):
        return doc['textures'][slot['index']]['source']
    faces = 0
    used = {}
    for mesh in doc['meshes']:
        for p in mesh['primitives']:
            faces += doc['accessors'][p['indices']]['count'] // 3
            mat = doc['materials'][p['material']]
            base = mat.get('pbrMetallicRoughness', {}).get('baseColorTexture')
            if base is None:
                continue
            assert 'TEXCOORD_0' in p['attributes']
            if 'normalTexture' in mat:
                assert source(base) != source(mat['normalTexture']), mat['name']
            used[mat['name']] = doc['images'][source(base)]['name']
    assert used['Skin / cheek and nose'] == 'cheeks'
    assert used['Eye / patterned iris and sclera'] == 'iris'
    assert used['Wool / slate marl'] == 'knit'
    assert used['Bag / storm print'] == 'pack_camo'
    assert used['Bag / goal print'] == 'pack_net'
    print(path, faces, 'triangles,', len(used), 'mapped materials')
if __name__ == '__main__':
    for filename in sys.argv[1:] or ['output/Frost.glb', 'output/Frost_Lite.glb']:
        check(filename)

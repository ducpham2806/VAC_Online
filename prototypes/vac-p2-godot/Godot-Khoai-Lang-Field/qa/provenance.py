from pathlib import Path
from hashlib import sha1, sha256
from PIL import Image
base=Path(__file__).resolve().parent.parent
for line in (base/'qa/pinned-git-objects.txt').read_text().splitlines():
    expected, path = line.split('  ',1)
    data=(base/path).read_bytes()
    actual=sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()
    assert actual==expected,(path,actual,expected)
    print('GIT exact:',path,actual)
for line in (base/'qa/draft-sha256.txt').read_text().splitlines():
    expected, path = line.split('  ',1)
    actual=sha256((base/path).read_bytes()).hexdigest()
    assert actual==expected,(path,actual,expected)
    im=Image.open(base/path).convert('RGBA')
    assert im.size == (32,48) and set(im.getchannel('A').get_flattened_data()) == {0,255}
    print('CANDIDATE unchanged:',path,actual)

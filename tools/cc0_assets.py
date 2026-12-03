#!/usr/bin/env python3
"""Free CC0 assets for the 3D films: Poly Haven (HDRI skies, textures, models) and ambientCG (materials).

Both libraries are CC0: free for any use, no credit required. We credit them anyway in each film's
CREDITS.md (Poly Haven's API terms ask that people can tell the content comes from Poly Haven).
Assets are downloaded on the machine that builds the film (Kaggle or a GitHub runner) into a cache
folder, never committed to git. Standard library only.

  python3 tools/cc0_assets.py hdri kloofendal_48d_partly_cloudy_puresky --res 2k
  python3 tools/cc0_assets.py texture aerial_grass_rock --res 1k
  python3 tools/cc0_assets.py model tree_small_02 --res 1k
  python3 tools/cc0_assets.py material Grass004 --res 1K       (ambientCG)
  python3 tools/cc0_assets.py list hdris --category outdoor    (Poly Haven ids to pick from)

Each command prints JSON with the local file paths. From Python: import cc0_assets; cc0_assets.hdri(...).
Env: CC0_CACHE (default ~/.cache/cc0), CC0_CREDITS (file that gets one line per asset used).
"""
import argparse, io, json, os, sys, urllib.parse, urllib.request, zipfile

UA = 'GlowFilms-kids-video-jobs/1.0 (CC0 asset fetch for animated shorts)'
PH = 'https://api.polyhaven.com'
ACG = 'https://ambientcg.com/api/v2/full_json'


def cache_dir(*parts):
    d = os.path.join(os.environ.get('CC0_CACHE', os.path.expanduser('~/.cache/cc0')), *parts)
    os.makedirs(d, exist_ok=True)
    return d


def get(url, binary=False):
    r = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=300)
    data = r.read()
    return data if binary else json.loads(data)


def save(url, path):
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        data = get(url, binary=True)
        with open(path + '.part', 'wb') as f:
            f.write(data)
        os.replace(path + '.part', path)
    return path


def credit(line):
    p = os.environ.get('CC0_CREDITS')
    if p:
        have = open(p).read().splitlines() if os.path.exists(p) else []
        if line not in have:
            with open(p, 'a') as f:
                f.write(line + '\n')


def ph_info(asset):
    return get(f'{PH}/info/{urllib.parse.quote(asset)}')


def ph_credit(asset):
    info = ph_info(asset)
    who = ', '.join(info.get('authors', {}).keys())
    credit(f'"{info.get("name", asset)}" by {who}, Poly Haven (polyhaven.com), CC0')


def pick(d, res):
    """Poly Haven lists files by resolution ('1k', '2k', ...); fall back to the nearest one available."""
    if res in d:
        return d[res]
    order = ['1k', '2k', '4k', '8k', '16k']
    have = [r for r in order if r in d]
    if not have:
        raise SystemExit(f'no resolutions in {list(d)}')
    want = order.index(res) if res in order else 1
    return min(((abs(order.index(r) - want), d[r]) for r in have), key=lambda x: x[0])[1]


def hdri(asset, res='2k', fmt='hdr'):
    """An HDRI sky: one .hdr file (good for world lighting)."""
    files = get(f'{PH}/files/{asset}')['hdri']
    f = pick(files, res)[fmt]
    path = save(f['url'], os.path.join(cache_dir('polyhaven', 'hdris'), os.path.basename(f['url'])))
    ph_credit(asset)
    return {'asset': asset, 'kind': 'hdri', 'path': path}


MAP_KEYS = {'diffuse': ['Diffuse', 'diff'], 'normal': ['nor_gl', 'Normal'], 'rough': ['Rough', 'rough'],
            'displacement': ['Displacement', 'disp'], 'ao': ['AO', 'ao'], 'arm': ['arm']}


def texture(asset, res='1k', fmt='jpg'):
    """A tiling PBR texture: diffuse, normal (OpenGL), roughness, displacement, AO when available."""
    files = get(f'{PH}/files/{asset}')
    maps = {}
    for name, keys in MAP_KEYS.items():
        for k in keys:
            if k in files:
                entry = pick(files[k], res)
                f = entry.get(fmt) or entry.get('png') or next(iter(entry.values()))
                maps[name] = save(f['url'], os.path.join(cache_dir('polyhaven', 'textures', asset), os.path.basename(f['url'])))
                break
    ph_credit(asset)
    return {'asset': asset, 'kind': 'texture', 'maps': maps}


def model(asset, res='1k'):
    """A model as glTF with its textures (import in Blender with bpy.ops.import_scene.gltf)."""
    files = get(f'{PH}/files/{asset}')
    g = pick(files['gltf'], res)['gltf']
    root = cache_dir('polyhaven', 'models', asset, res)
    path = save(g['url'], os.path.join(root, os.path.basename(g['url'])))
    for rel, inc in g.get('include', {}).items():
        save(inc['url'], os.path.join(root, rel))
    ph_credit(asset)
    return {'asset': asset, 'kind': 'model', 'path': path}


def material(asset, res='1K', fmt='JPG'):
    """An ambientCG material (zip of PBR maps), unpacked: color, normal (OpenGL), roughness, displacement, AO."""
    q = urllib.parse.urlencode({'id': asset, 'include': 'downloadData'})
    found = get(f'{ACG}?{q}').get('foundAssets', [])
    if not found:
        raise SystemExit(f'ambientCG has no asset {asset}')
    downloads = found[0]['downloadFolders']['default']['downloadFiletypeCategories']['zip']['downloads']
    want = f'{res}-{fmt}'
    d = next((x for x in downloads if x['attribute'] == want), None) or downloads[0]
    root = cache_dir('ambientcg', asset, d['attribute'])
    if not any(n.lower().endswith(('.jpg', '.png')) for n in os.listdir(root)):
        zipfile.ZipFile(io.BytesIO(get(d['downloadLink'], binary=True))).extractall(root)
    maps = {}
    for n in sorted(os.listdir(root)):
        low = n.lower()
        for name, key in (('diffuse', '_color.'), ('normal', '_normalgl.'), ('rough', '_roughness.'),
                          ('displacement', '_displacement.'), ('ao', '_ambientocclusion.')):
            if key in low:
                maps[name] = os.path.join(root, n)
    credit(f'"{asset}" from ambientCG (ambientcg.com), CC0')
    return {'asset': asset, 'kind': 'material', 'maps': maps}


def listing(kind, category=None):
    q = {'t': kind}
    if category:
        q['c'] = category
    d = get(f'{PH}/assets?{urllib.parse.urlencode(q)}')
    return sorted(((v.get('download_count', 0), k, v.get('name', k)) for k, v in d.items()), reverse=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('kind', choices=['hdri', 'texture', 'model', 'material', 'list'])
    p.add_argument('asset', help="asset id, or for 'list' one of hdris, textures, models")
    p.add_argument('--res', default=None)
    p.add_argument('--category')
    a = p.parse_args()
    if a.kind == 'list':
        for n, k, name in listing(a.asset, a.category)[:60]:
            print(f'{k:40s} {name} ({n} downloads)')
        return
    fn = {'hdri': hdri, 'texture': texture, 'model': model, 'material': material}[a.kind]
    out = fn(a.asset, a.res) if a.res else fn(a.asset)
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    sys.exit(main())

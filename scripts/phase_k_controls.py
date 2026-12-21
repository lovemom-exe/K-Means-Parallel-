"""Build one-factor P12 controls against the verified, frozen native objects."""
from pathlib import Path
import json, shlex, subprocess as sp, os, sys
from phase_k import B, CONTROLS, sha, require, immutable


def flags(tag):
    if tag=='base':return []
    if tag.startswith('tile'):return ['-DK89_TILE='+str(int(tag[4:]))]
    return ['-DK89_'+{'notile':'TILE=1','nosimd':'NO_SIMD','unfused':'UNFUSED',
        'fresh':'FRESH','unaligned':'UNALIGNED','serialmerge':'SERIALMERGE','generic':'GENERIC'}[tag]]


def build(tag):
    folder=(B/'controls'/tag).resolve();folder.mkdir(parents=True,exist_ok=True)
    target=folder/'kmeans';source=Path('src/kmeans/parallel/hybrid.cpp').resolve()
    native=(B/'frozen/build-native').resolve()
    spec,=[x for x in json.loads((native/'compile_commands.json').read_text()) if x['file'].endswith('/hybrid.cpp')]
    compiler=shlex.split(spec['command']); link=shlex.split((native/'CMakeFiles/kmeans.dir/link.txt').read_text())
    obj=str(folder/'hybrid.cpp.o');compiler[compiler.index('-o')+1]=obj;compiler[compiler.index('-c')+1]=str(source)
    compiler+=flags(tag);link[link.index(spec['output'])]=obj;link[link.index('-o')+1]=str(target)
    link=[x for x in link if not x.startswith('-Wl,--dependency-file=')]
    immutable(folder/'recipe.json',dict(cc=compiler,link=link,source=sha(source),diff=flags(tag)))
    if (folder/'PASS').is_file():
        require((folder/'PASS').read_text().split()[0]==sha(target),'stale gate');return
    sp.run(compiler,cwd=native,check=True);sp.run(link,cwd=native,check=True)
    print(tag,sha(target),'same_as_old',sha(target)==sha(native/'kmeans'),flush=True)
    for schedule in ['static','guided,4']:
        sp.run([sys.executable,'tests/correctness/check_parallel.py',target,'hybrid'],check=True,
               env=dict(os.environ,OMP_SCHEDULE=schedule),timeout=100)
    (folder/'PASS').write_text(sha(target)+'  kmeans\n')


if __name__=='__main__':
    for tag in CONTROLS:build(tag)

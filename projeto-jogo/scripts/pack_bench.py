"""Package the current source tree, three built firmwares and local bench evidence.

Uses the current files, including uncommitted additions; requires Git only when
creating the package. Extracting/flashing prebuilt firmware needs no Python/Git.
"""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile

root = Path(__file__).resolve().parents[1]
repo = Path(subprocess.check_output(['git','rev-parse','--show-toplevel'],cwd=root,text=True).strip())
prefix = root.relative_to(repo).as_posix()
output = root/'build/entrega'
output.mkdir(parents=True,exist_ok=True)
archive = output/'MIC2-bancada-2026-12-01.zip'
files = {}
tracked = subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--',prefix],cwd=repo)
for name in set(tracked.decode('utf-8').split('\0')):
    if not name: continue
    path = repo/name
    if path.is_file(): files[path.relative_to(root).as_posix()] = path
# Teaching sources remain available in an extracted standalone package.
for name in ['01-tecnicas-de-programacao.pdf', '02-arm-cortex-m3-m4.pdf', '04-rtos.pdf']:
    path = repo/'materiais/slides'/name
    if not path.is_file(): raise FileNotFoundError(path)
    files['referencias/disciplina/'+name] = path
files['referencias/disciplina/laboratorio-freertos.md'] = repo/'laboratorios/freertos/README.md'
firmwares = []
for folder,stem in [('campanha','labirinto-campanha'),('campanha-audio','labirinto-campanha'),('diagnostico','diagnostico-spi1')]:
    for extension in ['elf','hex','bin']:
        rel = f'build/{folder}/{stem}.{extension}'
        path = root/rel
        data = path.read_bytes()
        files[rel] = path
        firmwares.append({'path':rel,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)})
manifest_path = root/'build/firmware-manifest.json'
status = subprocess.check_output(['git','status','--short','--',prefix],cwd=repo,text=True)
manifest = {'generated_utc':datetime.now(timezone.utc).isoformat(),
            'base_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip(),
            'working_tree_changes_included':bool(status.strip()),
            'local_board_backup_included':(root/'build/bancada/2026-12-01-01/firmware-anterior.bin').is_file(),
            'files':firmwares}
manifest_path.write_text(json.dumps(manifest,indent=2),encoding='utf-8')
files['build/firmware-manifest.json'] = manifest_path
bench = root/'build/bancada/2026-12-01-01'
for path in bench.rglob('*'):
    if path.is_file() and path.suffix not in ['.py','.zip']:
        files[path.relative_to(root).as_posix()] = path
checksums = {}
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as bundle:
    for rel,path in sorted(files.items()):
        data=path.read_bytes()
        if rel == 'docs/APRESENTACAO_E_PERGUNTAS.md':
            data = data.decode('utf-8').replace('../../materiais/slides/', '../referencias/disciplina/').replace(
                '../../laboratorios/freertos/README.md', '../referencias/disciplina/laboratorio-freertos.md').encode('utf-8')
        bundle.writestr('MIC2-bancada/'+rel,data)
        checksums[rel]=hashlib.sha256(data).hexdigest()
    bundle.writestr('MIC2-bancada/STATUS_GIT.txt',status)
    bundle.writestr('MIC2-bancada/MANIFESTO_PACOTE.json',json.dumps(checksums,indent=2))
with zipfile.ZipFile(archive) as bundle:
    assert bundle.testzip() is None, 'ZIP CRC verification failed'
    for rel,digest in checksums.items():
        assert hashlib.sha256(bundle.read('MIC2-bancada/'+rel)).hexdigest()==digest,rel
digest=hashlib.sha256(archive.read_bytes()).hexdigest()
archive.with_suffix('.zip.sha256').write_text(f'{digest}  {archive.name}\n',encoding='ascii')
print(f'Verified package: {archive}\nFiles: {len(files)}\nBytes: {archive.stat().st_size}\nSHA256: {digest}')

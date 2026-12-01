"""Maintain GitHub-native documentation navigation and validate local links.

python3 scripts/docs_navigation.py          # update navigation blocks
python3 scripts/docs_navigation.py --check  # fail on stale navigation/broken links
Generated comparison inventories are indexed, not rewritten by this tool.
"""
import argparse
import html
import os
from pathlib import Path
import re
import unicodedata
from urllib.parse import unquote, urlsplit

ROOT=Path(__file__).resolve().parents[1]
PAGES=[
 ('README.md','Visão geral'),('docs/INDEX.md','Índice'),
 ('analise.md','Análise'),('projeto.md','Projeto'),('implementacao.md','Implementação'),
 ('testes.md','Testes'),('docs/GUIA_ARQUIVOS.md','Guia dos arquivos'),
 ('docs/FLUXO_E_CONCEITOS.md','Fluxo e conceitos'),('docs/HARDWARE.md','Hardware'),
 ('docs/AUDIO.md','Áudio'),('docs/CAMPANHA.md','Campanha'),
 ('COMECE_AQUI_BANCADA.md','Outra bancada'),('docs/ENSAIO_FINAL.md','Ensaio'),
 ('docs/BANCADA_2026-12-01.md','Resultados físicos'),('docs/RELATORIO.md','Relatório'),
 ('docs/APRESENTACAO_E_PERGUNTAS.md','Apresentação'),('docs/ENTREGA.md','Entrega'),
 ('docs/ESCOPO.md','Escopo'),('docs/PLANO_FECHAMENTO.md','Fechamento'),
 ('docs/REGENERACAO.md','Regeneração'),('docs/MIDIA_LINKEDIN.md','Vídeo e LinkedIn'),
 ('docs/BASE_PROFESSOR.md','Base do professor'),('docs/PRIMEIRO_MAPA.md','Primeiro mapa'),
 ('docs/TESTE_BANCADA.md','Diagnóstico'),('docs/PLANO_LABIRINTO.md','Plano histórico'),
 ('docs/PLANO_VISUAL.md','Plano visual'),('docs/COMPARACAO_PROFESSOR.md','Comparação'),
 ('docs/VALIDACAO_REFATORACAO.md','Validação histórica'),('referencias/ORIGEM.md','Créditos')]
PATTERN=re.compile(r'<!-- docnav:start -->.*?<!-- docnav:end -->\s*',re.S)
def relative(source,target): return Path(os.path.relpath(ROOT/target,(ROOT/source).parent)).as_posix()
def block(index):
    path,title=PAGES[index]
    links=[]
    if index: links.append(f'[← {PAGES[index-1][1]}]({relative(path,PAGES[index-1][0])})')
    links.append(f'[Índice]({relative(path,"docs/INDEX.md")})')
    if index+1<len(PAGES): links.append(f'[{PAGES[index+1][1]} →]({relative(path,PAGES[index+1][0])})')
    menu=' · '.join(f'[{label}]({relative(path,target)})' for target,label in [
        ('README.md','Início'),('docs/GUIA_ARQUIVOS.md','Código'),('docs/HARDWARE.md','Montagem'),
        ('docs/APRESENTACAO_E_PERGUNTAS.md','Apresentação'),('docs/MIDIA_LINKEDIN.md','Vídeo')])
    return '<!-- docnav:start -->\n'+menu+'\n\n'+' · '.join(links)+'\n<!-- docnav:end -->\n'
def expected(index,text):
    body=PATTERN.sub('',text).strip()
    nav=block(index)
    # Keep the title as the first heading, then show a compact native link menu.
    match=re.search(r'^# .+$',body,re.M)
    assert match,PAGES[index][0]
    position=match.end()
    return body[:position]+'\n\n'+nav+'\n'+body[position:].lstrip()+'\n\n'+nav
def slug(value):
    value=re.sub(r'!?\[([^\]]+)\]\([^)]*\)',r'\1',value)
    value=re.sub(r'<[^>]+>','',value).replace('`','').replace('*','').replace('_','')
    value=html.unescape(value).lower().strip()
    return ''.join(c for c in value if c in '- ' or unicodedata.category(c)[0] in 'LN').replace(' ','-')
def anchors(path):
    found=set();seen={};fenced=False
    for line in path.read_text(encoding='utf-8').splitlines():
        if line.startswith('```'):fenced=not fenced
        if fenced:continue
        match=re.match(r'^#{1,6}\s+(.+?)\s*#*$',line)
        if match:
            base=slug(match[1]);count=seen.get(base,0);seen[base]=count+1
            found.add(base+(f'-{count}' if count else ''))
        found.update(re.findall(r'(?:id|name)="([^"]+)"',line))
    return found
def links(path):
    text=re.sub(r'```.*?```','',path.read_text(encoding='utf-8'),flags=re.S)
    return re.findall(r'!?\[[^\]]*\]\(([^\s)]+)(?:\s+"[^"]*")?\)',text)+re.findall(r'(?:src|href)="([^"]+)"',text)

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--check',action='store_true')
args=parser.parse_args()
errors=[]
for i,(name,_) in enumerate(PAGES):
    path=ROOT/name;text=path.read_text(encoding='utf-8');updated=expected(i,text)
    if text!=updated:
        if args.check: errors.append(f'Stale navigation: {name}')
        else:path.write_text(updated,encoding='utf-8')
for name,_ in PAGES:
    path=ROOT/name
    for link in links(path):
        parsed=urlsplit(html.unescape(link))
        if parsed.scheme or parsed.netloc:continue
        target=(path.parent/unquote(parsed.path)).resolve() if parsed.path else path
        if not target.exists():errors.append(f'{name}: missing {link}')
        elif parsed.fragment and target.suffix=='.md' and unquote(parsed.fragment) not in anchors(target):
            errors.append(f'{name}: missing anchor {link}')
if errors:raise SystemExit('\n'.join(errors))
print(f'Navigation and local links/anchors checked: {len(PAGES)} pages.')

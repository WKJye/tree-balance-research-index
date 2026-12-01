#!/usr/bin/env python3
"""Rebuild the source-to-release inventory from pinned Git trees and a Lean kernel listing."""
import argparse
import csv
import hashlib
import io
import json
import posixpath
import re
import subprocess
import zipfile
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath
from urllib.parse import quote, unquote

SOURCE = 'd351da7e89af23a164b573d0624170869d1a4b00'
HERE = Path(__file__).resolve().parents[1]
CAT = HERE / 'catalog'


def git(repo, *args, data=None):
    return subprocess.check_output(['git', '-C', str(repo), *args], input=data)


def tree(repo, sha):
    return {p: m.split()[2] for line in git(repo, 'ls-tree', '-rz', sha).decode().split('\0') if line
            for m, p in [line.split('\t', 1)]}


def read_blobs(repo, blobs):
    ids = sorted(set(blobs))
    stream = io.BytesIO(git(repo, 'cat-file', '--batch', data=('\n'.join(ids)+'\n').encode()))
    ans = {}
    for key in ids:
        observed, kind, size = stream.readline().decode().split()
        assert observed == key and kind == 'blob'
        ans[key] = stream.read(int(size))
        assert stream.read(1) == b'\n'
    return ans


def read_tsv(path):
    with path.open(encoding='utf-8') as fin:
        return list(csv.DictReader(fin, delimiter='\t'))


def write(name, columns, rows):
    with (CAT / name).open('w', encoding='utf-8', newline='') as dest:
        out = csv.writer(dest, delimiter='\t', lineterminator='\n')
        out.writerow(columns.split())
        out.writerows(rows)


def public(p, path, line=None):
    return (f"https://github.com/WKJye/{p['repository']}/blob/{p['version_commit']}/{quote(path)}"
            + (f'#L{line}' if line else ''))


def title(text):
    # Keep headings and opaque locators only, never copy proof paragraphs.
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    return ' '.join(text.strip('# *。').split())[:105]


def markers(src):
    pattern = re.compile(r'^(?:[-*+]\s+|\d+[.)、]\s*)?\*\*(.+?)\*\*')
    out = []
    fence = None
    for lineno, line in enumerate(src.splitlines(),1):
        s=line.strip()
        if s.startswith(('~~~','```')):
            fence=None if fence else s[:3]
            continue
        if fence:
            continue
        h = re.match(r'^#{1,6}\s+(.+)',s)
        bold = pattern.match(s)
        plain = re.match(r'^((?:定理|引理|推论|命题|猜想|反例|算法|恒等式|结论)\s*[一二三四五六七八九十0-9A-Z]*(?:[.。:：、．（(]|\s\S{1,32}?[。:：]))',s)
        if h:
            out.append((lineno, 'heading', title(h[1])))
        elif bold:
            out.append((lineno, 'labelled passage', title(bold[1])))
        elif plain:
            out.append((lineno, 'labelled passage', title(plain[1])))
        elif s.startswith('|') and s.count('|') >= 3 and not re.match(r'^[| :\-]+$',s):
            cell=s.split('|',2)[1].strip()
            short=title(cell) if len(cell)<=40 else f'Table row at line {lineno}'
            out.append((lineno,'table row',short))
        elif re.match(r'^([-*+]\s+|\d+[.)、]\s*)',s):
            out.append((lineno,'list item',f'List item at line {lineno}'))

    return out


def historical(st, data):
    lookup = defaultdict(list)
    for p, blob in st.items():
        lookup[blob].append(p)
    out = []
    for path in sorted(p for p in st if p.endswith('.zip')):
        with zipfile.ZipFile(io.BytesIO(data[st[path]])) as z:
            for m in sorted(z.infolist(),key=lambda m:m.filename):
                if m.is_dir():
                    continue
                name=m.filename
                if not m.flag_bits & 0x800:
                    try:
                        name=name.encode('cp437').decode('utf8')
                    except UnicodeError:
                        pass
                contents=z.read(m)
                blob=hashlib.sha1(f'blob {len(contents)}\0'.encode()+contents).hexdigest()
                same=lookup.get(blob,[])
                if '/__MACOSX/' in '/'+name or PurePosixPath(name).name.startswith(('._','.DS_Store')):
                    status='packaging metadata'
                elif same:
                    status='identical tracked content'
                elif name.endswith(('.md','.lean','.txt','.pdf','.tex')):
                    status='historical text or verification utility'
                else:
                    status='historical computational or packaging artifact'
                out.append((path,name,status,' | '.join(sorted(same)),hashlib.sha256(contents).hexdigest()))
    write('historical.tsv','archive member disposition identical_source_paths sha256',out)
    return out


def decl_line(s):
    return re.match(r"^\s*(?:@\[[^]]*\]\s*|(?:private|protected|noncomputable|local)\s+)*(theorem|lemma)\s+([\w'.«»₀-₉]+)",s)


def formal(source, st, data, copies, papers, kernel, ileans):
    modules={p[5:-5].replace('/','.'):p for p in st if p.startswith('Lean/') and p.endswith('.lean')}
    ks=defaultdict(set)
    for line in kernel.read_text().splitlines():
        mod, name=line.split('\t')
        if mod in modules:
            ks[mod].add(name)
    audit={r['模块']:r for r in csv.DictReader(io.StringIO(data[st['核验/本次内核重放.tsv']].decode()),delimiter='\t')}
    rows,files=[],[]
    for mod,path in sorted(modules.items()):
        oid=st[path]
        bs=data[oid]
        lines=bs.decode().splitlines()
        srcdecls={i:m for i,s in enumerate(lines,1) if (m:=decl_line(s)) and not s.lstrip().startswith(('--','/-','*'))}
        pub=[(p,f) for p,f in copies[oid] if f.endswith('.lean')]
        digest=hashlib.sha256(bs).hexdigest()
        if mod in audit:
            assert audit[mod]['Lean 源码 SHA-256']==digest
            reported=audit[mod]['扩展公理审计的定理数']
            if reported:
                assert int(reported)==len(ks[mod]), mod
        used=set()
        metadata=ileans / (mod.replace('.','/')+'.ilean')
        defs={}
        if ks[mod] and not metadata.is_file():
            raise ValueError(f'Missing {metadata}. Build the pinned project with lake build first.')
        if metadata.exists():
            for k,v in json.loads(metadata.read_bytes())['references'].items():
                decl=json.loads(k).get('c',{})
                if decl.get('m')==mod and v.get('definition'):
                    defs[decl['n']]=v['definition'][0]+1
        if mod.startswith(('Chain','Gaussian','TwoParticles')):
            status='separate particle-chain research'
        elif mod in ('Audit','AuditExtensions','KernelReplay','Proofs','ResearchExtensions'):
            status='project-wide import or verification driver'
        else:
            status='no byte-identical version 0.1 copy'
        if pub:
            status=('byte-identical version 0.1 source' if any(p.startswith('P') for p,f in pub)
                    else 'first byte-identical source in a supplement')
        reserved={}
        for name,lineno in defs.items():
            m=srcdecls.get(lineno)
            if m and name in ks[mod] and (name==m[2] or name.endswith('.'+m[2])):
                reserved[lineno]=name
        for name in sorted(ks[mod]):
            n=defs.get(name)
            # Private-name values may be indexed by their user name in Lean source info.
            if not n and name.startswith('_private.'):
                n=defs.get(re.sub(r'^_private\..*?\.\d+\.','',name))
            match=srcdecls.get(n)
            if match and not (name==match[2] or name.endswith('.'+match[2])):
                match=None
            if not match:
                candidates=[i for i,m in srcdecls.items() if (name==m[2] or name.endswith('.'+m[2]))
                            and reserved.get(i,name)==name]
                if len(candidates)==1:
                    n=candidates[0]
                    match=srcdecls[n]
            if match:
                used.add(n)
            rows.append((mod,name,match[1] if match else 'generated theorem constant',path,n or '',
                         status,
                         ' | '.join(p for p,f in pub),' | '.join(public(papers[p],f,n) for p,f in pub)))
        unmatched=set(srcdecls)-used
        # A source declaration belonging to this project must not silently disappear.
        if unmatched:
            raise AssertionError(f'Unmatched written declaration at {path} lines {sorted(unmatched)}')
        files.append((mod,path,len(ks[mod]),len(used),len(unmatched),digest,status,
                      ' | '.join(p for p,f in pub),' | '.join(public(papers[p],f) for p,f in pub)))
    write('formal.tsv','module kernel_name kind source_path source_line disposition papers public_evidence',rows)
    write('formal-modules.tsv','module source_path kernel_theorems explicit_declarations unmatched_lexical_candidates sha256 disposition papers public_evidence',files)
    return rows


def manuscript(p, files):
    rows=[]
    section=count=0
    def parse(path):
        nonlocal section,count
        for i,line in enumerate(files[path].decode().splitlines(),1):
            line=line.partition('%')[0]
            for part in re.finditer(r'\\(section|input|begin)\{([^{}]+)\}',line):
                typ,key=part.groups()
                if typ=='input':
                    child='manuscript/'+key.removesuffix('.tex')+'.tex'
                    if child in files:
                        parse(child)
                elif typ=='section':
                    section+=1
                    count=0
                    rows.append((p['paper'],str(section),'section',key,public(p,path,i)))
                elif typ=='begin' and key in ('theorem','lemma','corollary','proposition','definition','remark','conjecture'):
                    count+=1
                    label=re.search(r'\\label\{([^}]+)\}',line)
                    caption=re.search(r'\\begin\{[^}]+\}\[([^]]+)\]',line)
                    rows.append((p['paper'],f'{section}.{count}',key,label[1] if label else (caption[1] if caption else ''),public(p,path,i)))
    parse('manuscript/main.tex')
    return rows


def mapping(p,files,paths):
    matched=defaultdict(list)
    for fname,bs in files.items():
        if not re.search(r'verification/(?:theorem_mapping|map-global|map-phase)\.md$',fname):
            continue
        last=[]
        for i,s in enumerate(bs.decode().splitlines(),1):
            if not s.startswith('|') or len(s.split('|'))<4:
                continue
            cols=s.split('|')[1:-1]
            left=cols[0].strip()
            orig=(cols[0] if p['paper']=='P06' else cols[1]).strip()
            found=[q for q in paths if q in orig]
            if not found and ('Same' in orig or 'same source' in orig):
                found=last
            if fname.endswith('map-phase.md'):
                ids={'05–06':[5,6],'07,':[7],'07–09':[7,8,9],'08;':[8],'09':[9],'10':[10],'11':[11]}
                for prefix,nums in ids.items():
                    if orig.startswith(prefix):
                        found=[q for q in paths if q.startswith(tuple(f'证明/{n:02d}_' for n in nums))]
                if orig=='Finite-phase appendix':
                    found=[q for q in paths if q.startswith('证明/附表')]
            if found:
                last=found
            for q in found:
                matched[q].append((p['paper'],i,title(left),public(p,fname,i)))
    return matched

# Source lines are the start of a topic; the next breakpoint ends it. Article
# references give a line at which to begin comparing the mathematical claim.
# A version may present a stronger theorem or choose different proof details.
ROUTES = """
E01/README.md|1 P01 introduction 58;16 E01;54 P01 global 3;60 E01;76 P01 heterogeneous 17;82 P01 heterogeneous 61;97 E01
E01/任意正叶权|1 P01 global 3;7 P01 global 22;97 P01 global 3;109 P01 computation 1;117 E01
E01/单大权|1 P01 heterogeneous 17;71 P01 heterogeneous 55;81 E01
E01/算法|1 E01
证明/01|1 P01 @Broom 23;2 P01 @Broom/Values 34;3 P01 @Broom/Optimization 94
证明/02|1 P01 equal 15
证明/03|1 P03 equal 8
证明/04|1 P03 equal 76
证明/05|1 P01 global 3;13 P01 global 176
证明/06|1 P01 phase 1
证明/07|1 P01 phase 19
证明/08|1 P01 phase 160;14 P01 phase 131;37 P01 phase 114;53 P01 phase 160
证明/09|1 P01 phase 214;52 P01 computation 16;74 P01 @JumpUpper 97
证明/10|1 P01 phase 19;78 P01 asymptotics 7;127 P01 asymptotics 67
证明/11|1 P01 asymptotics 159
证明/附表|1 P01 computation 27
E02/README|1 P02 free 3;19 P02 reductions 2;24 P02 free 29;25 P02 free 47;26 P02 refine 3;30 P02 free 3;41 CLONES;58 OPEN
E02/优势|1 P02 free 47;58 OPTEX
E02/最小|1 P02 free 29
E02/满分|1 P02 reductions 2;73 P02 reductions 25
E02/精确|1 P02 free 3;112 P02 refine 3;132 OPTEX
E03/README|1 P02 refine 3;20 P02 triples 4;21 P02 triples 30;25 P02 free 3;27 P02 refine 20;37 P02 refine 20;48 P02 triples 4;50 P02 reductions 32
E03/何时|1 P02 refine 20
E03/复杂|1 P02 reductions 32;73 P02 reductions 54
E03/局部|1 P02 refine 3;70 P02 refine 20
E03/未知|1 P02 triples 30
E03/部分|1 P02 triples 4;89 P02 reductions 47;95 P02 triples 4
E04/README|1 P08 placement 1;5 P08 placement 128;15 P08 placement 152;17 P08 placement 1;20 P08 placement 82;21 P08 placement 25;22 P08 placement 128;24 P08 placement 1
E05/README|1 P03 finite 1;33 P03 weighted 123;41 MIX;51 P03 finite 1
E05/异质|1 P03 weighted 9;36 P03 weighted 76;67 P03 weighted 123;99 P03 yule 7
E05/Yule|1 P03 yule 7;39 P03 yule 60;57 P03 yule 75;73 OPTEX
E05/均匀|1 P03 equal 8;32 P03 equal 56;45 P03 equal 8;68 P03 equal 65
E05/有限|1 P03 finite 1;44 OPTEX;58 P03 finite 1
E05/百叶|1 P03 finite 1
E05-1/README|1 P04 attainability 18;18 P04 yule 66;20 P04 yule 116;26 P04 root 58;30 P04 root 94;37 P04 yule 119;39 P04 inheritance 9;43 P04 attainability 18;44 P04 inheritance 9;45 P04 top 6;46 P04 root 151;47 P04 root 192;48 P04 inheritance 58;50 P04 yule 122;57 P04 top 57;59 P04 inheritance 58;63 OPEN;65 P04 root 1
E05-1/随机丰度与叶深的可行域.pdf|1 P04 attainability 18
E06/README|1 P05 end 1;47 P06 history 8;51 P05 end 1;74 P06 scalar 73
E06/固定|1 P05 pure 3;103 P05 pure 19
E06/罕见|1 P05 rare 7;47 P05 rare 26
E06/观测|1 P06 information 1;56 P06 scalar 86;83 P06 information 1
E06-1/README|1 P05 multitype 3;23 P05 rare 7;33 P05 end 1
E06-1/固定|1 P05 multitype 3;144 P05 multitype 36
E06-1/有限|1 P05 end 1
E06-1/罕见|1 P05 rare 7
E06-6/README|1 P05 multitype 3;63 P05 rare 24;81 CLOCK;100 CLOCK
E06-7/README|1 P06 history 8;98 P06 history 69;115 P06 history 94;135 P06 history 75
E06-7/三细胞|1 P06 scalar 13
E06-8/README|1 P06 information 1;38 P06 information 44;100 P06 scalar 97
E06-9/README|1 P06 sampling 95
E06-9/任意|1 P06 sampling 17
E06-9/成对|1 P06 sampling 95
E06-07/README|1 E0607;36 P05 boundary 4;40 P05 boundary 22;41 P05 boundary 4;43 E0607
E06-07/共存|1 P05 end 10;24 IMMIG;26 P05 end 14;35 IMMIG;37 E0607;50 E0607
E06-07/固定|1 P05 boundary 22
E06-07/指标|1 E0607
E06-07/文献|1 E0607
E06-07/模型|1 E0607
E06-07/罕见|1 P05 boundary 4
E06-07/五种|1 E0607
E07/README|1 P07 entropy 1
E07/从测序|1 P07 sampling 39;39 P07 sampling 42
E07/固定|1 P07 entropy 9;95 P07 entropy 27
E07/子树|1 P07 entropy 48
E07/漏检|1 P07 entropy 48;85 P07 entropy 66
E07/计数|1 P07 sampling 18;48 P07 sampling 37;58 P07 sampling 21;97 P07 sampling 28
E07/阶段|1 P07 entropy 1;13 P07 kernel 15;17 P07 envelopes 4;36 P08 cohort 18;48 P07 sampling 1
E07-1/README|1 P07 lengths 9;56 PRUNE;58 P07 lengths 9;113 PRUNE;117 P07 lengths 9;148 PRUNE;163 P07 lengths 9
E07-2/README|1 P07 kernel 15;158 P07 kernel 25
E07-2/任意个|1 P07 envelopes 34
E07-2/任意漏|1 P07 envelopes 50
E07-2/单个|1 P07 envelopes 4
E07-2/漏检|1 P07 sampling 1;28 P07 kernel 25;48 P07 sampling 7;66 P07 kernel 25
E07-2/等丰|1 P07 envelopes 50
研究整合/三元组|1 P02 triples 4
研究整合/两叶|1 P08 assay 55
研究整合/克隆树|1 FAMILY
研究整合/书面|1 FAMILY
研究整合/待补|1 OPEN
研究整合/极值|1 FAMILY
研究整合/查新|1 FAMILY
研究整合/核验|1 FAMILY
研究整合/满分|1 P02 reductions 2
研究整合/统计|1 FAMILY
研究整合/缺叶|1 P02 triples 30
研究整合/观测|1 FAMILY
研究整合/队列|1 P08 cohort 51
研究整合/随机|1 FAMILY
计算证书/相图/independent/先前|1 P01 computation 27
阶段稿与早期复核包/24|1 P01 phase 160
阶段稿与早期复核包/单重叶全局|1 P01 phase 214
阶段稿与早期复核包/单重叶扫帚头长|1 P01 phase 19
阶段稿与早期复核包/单重叶扫帚的跳跃|1 P01 phase 160
阶段稿与早期复核包/扫帚树猜想的证明|1 P01 equal 15
阶段稿与早期复核包/树平衡指标_拓展|1 FAMILY
阶段稿与早期复核包/重叶改变|1 P01 phase 214
交替粒子链/|1 PARTICLES
"""
# Files with byte-identical public copies need no topical fallback.
RULES = [(k, [(int(q.split()[0]), q.split()[1:]) for q in v.split(';')])
         for s in ROUTES.strip().splitlines() for k,v in [s.split('|')]]
PDF = {
    '01_':[(1,'Equal-weight global minimizers'),(2,'Recursion for the broom minimum and discrete concavity'),
           (3,'Fixed degree exchange and reduction to a star or a binary root')],
    '12_':[(1,'Four-point Gaussian counterexample'),(1,'Two-particle strictness and minimal cell size')],
    '13_':[(1,'Uniqueness for the distance exponential'),(1,'Uniqueness for every positive power exponent')],
}
SPECIAL = {
 'E01':('P01 supplement','supplement route','broom-tree-extrema/supplements/e01-maxima'),
 'E0607':('P06 supplement','supplement route','clone-tree-observation-laws/supplements/e06-07-information'),
 'MIX':('P03 addendum','index addendum','supplements/archival-notes'),
 'CLOCK':('P05/P06 addendum','index addendum','supplements/archival-notes'),
 'CLONES':('P02 addendum','index addendum','../supplements/archival-notes/six-clones.md'),
 'OPTEX':('P02/P03 addendum','index addendum','../supplements/archival-notes/optimization-and-random-examples.md'),
 'IMMIG':('P05 addendum','index addendum','../supplements/archival-notes/pruning-and-observation.md#neutral-two-lineage-mean-with-immigration'),
 'PRUNE':('P07 addendum','index addendum','../supplements/archival-notes/pruning-and-observation.md'),
 'OPEN':('','source open-question register',''),
 'PARTICLES':('','separate particle-chain research',''),
 'FAMILY':('','synthesis, cross-paper register, or historical synopsis','family-review.md'),
}


def supplement_line(name,path,n):
    if name=='E01':
        if '/单大权' in path:
            return 183
        if '/任意正叶权' in path:
            return 61
        if '/算法' in path:
            return 115 if n<43 else (138 if n<66 else 168)
        if 60<=n<76:
            return 92
        if n<22:
            return 35
        if n<28:
            return 48
        if n<47:
            return 66
        return 105 if n<54 else 112
    if '/共存' in path:
        return 76 if n<50 else 74
    if '/文献' in path:
        return 144
    if '/指标的' in path:
        return 42 if n<24 else (65 if n<36 else 123)
    if '/模型与' in path:
        return 78 if n<27 else (96 if n<70 else 123)
    if path.endswith('README.md'):
        return 21 if n<22 else (78 if n<43 else 123)
    return 78


def doc_index(source_repo, checkout_root, kernel, ileans):
    st = tree(source_repo, SOURCE)
    data=read_blobs(source_repo,st.values())
    paths=sorted(p for p in st if p.endswith(('.md','.pdf')))
    papers={p['paper']:p for p in read_tsv(CAT/'papers.tsv')}
    copies=defaultdict(list)
    maps=defaultdict(list)
    english,public_text=[],{}
    for pid,p in papers.items():
        repo=checkout_root/p['repository']
        pt=tree(repo,p['version_commit'])
        for path,oid in pt.items():
            copies[oid].append((pid,path))
        selected={k:v for k,v in pt.items() if k.endswith(('.tex','.md','.tsv'))}
        blobs=read_blobs(repo,selected.values())
        files={k:blobs[v] for k,v in selected.items()}
        public_text[pid]=files
        english.extend(manuscript(p,files))
        for path,rows in mapping(p,files,paths).items():
            maps[path].extend(rows)
    write('manuscript.tsv','paper number type tex_label_or_section public_location',english)
    supplementary = read_tsv(CAT/'supplement-commits.tsv') if (CAT/'supplement-commits.tsv').exists() else []
    for p in supplementary:
        papers[p['paper']]=p
        for f,oid in tree(checkout_root/p['repository'],p['version_commit']).items():
            if f.startswith(p['directory']+'/'):
                copies[oid].append((p['paper'],f))
    frows=formal(source_repo,st,data,copies,papers,kernel,ileans)
    decls=defaultdict(list)
    for mod,name,kind,_,n,disp,pids,urls in frows:
        if kind in ('theorem','lemma') and urls and n:
            for alias in set([name,name.split('.')[-1],re.sub(r'^_private\..*?\.\d+\.','',name)]):
                decls[alias].append((name,urls.split(' | ')[0]))
    supplements={p['paper']:p for p in supplementary}
    assert set(supplements)=={'E01','E0607'}
    assets=[]
    for path,oid in sorted(st.items()):
        pub=copies[oid]
        ext=PurePosixPath(path).suffix
        if path in paths:
            category='written note or PDF'
        elif ext=='.lean':
            category='Lean source or audit'
        elif ext in ('.py','.c','.cpp','.R','.sh'):
            category='computation or verification program'
        elif ext=='.zip':
            category='historical package'
        elif ext in ('.txt','.tsv','.json','.csv','.png') and 'lake-manifest' not in path:
            category='certificate, output, audit record or figure'
        else:
            category='project configuration'
        assets.append((path,category,hashlib.sha256(data[oid]).hexdigest(),
                       ' | '.join(p for p,f in pub),' | '.join(public(papers[p],f) for p,f in pub)))
    write('source-files.tsv','source_path kind sha256 byte_identical_in public_copies',assets)
    historical(st,data)
    routes,docs=[],[]
    for path in paths:
        ispdf=path.endswith('.pdf')
        blob=data[st[path]]
        if ispdf:
            items=next((v for k,v in PDF.items() if PurePosixPath(path).name.startswith(k)),None)
            if '扫帚树猜想的证明' in path:
                items=PDF['01_']
            items=[(p,'PDF proof locator',t) for p,t in items] if items else [(1,'figure',PurePosixPath(path).stem)]
            last=items[-1][0]
        else:
            s=blob.decode()
            items=markers(s)
            last=len(s.splitlines())
        direct=[(p,f) for p,f in copies[st[path]] if f.endswith(('.md','.txt','.pdf'))]
        figures={
            'E05/百叶树平衡度分布.pdf':('P03','manuscript/figures/exact-cdf.pdf'),
            'E05-1/随机丰度与叶深的可行域.pdf':('P04','manuscript/figures/attainable-regions.pdf'),
            '阶段稿与早期复核包/24与25叶的末次换形.pdf':('P01','manuscript/figures/boundary.pdf'),
            'E06-07/五种机制的时间轨迹.pdf':('E0607','supplements/e06-07-information/figures/trajectories.pdf'),
        }
        if not items:
            raise ValueError('missing document heading: '+path)
        events = next((rules for prefix,rules in RULES if path.startswith(prefix)),[])
        if not events and not direct and '/' in path:
            raise ValueError('unclassified '+path)
        if not ispdf:
            known={n for n,_,_ in items}
            for start,_ in events:
                if start not in known and 1<=start<=last:
                    items.append((start,'passage locator',f'Passage beginning at line {start}'))
            items.sort()
        ids=set()
        types=set()
        for j,(n,kind,mark) in enumerate(items):
            end=last if j+1==len(items) else (n if ispdf else items[j+1][0]-1)
            end=max(n,end)
            rule=next((v for i,v in reversed(events) if i<=n),['FAMILY'])
            name=rule[0]
            if direct:
                pid=' | '.join(p for p,f in direct)
                status='byte-identical public note or figure'
                links=' | '.join(public(papers[p],f,None if ispdf else n) for p,f in direct)
            elif path in figures:
                pid,f=figures[path]
                status='public rendering of the same scientific figure'
                links=public(papers[pid],f)
            elif name in papers and name.startswith("P"):
                pid=name
                scope,anchor=rule[1],int(rule[2])
                if scope.startswith('@'):
                    f='formalization/'+scope[1:]+'.lean'
                    assert f in tree(checkout_root/papers[pid]['repository'],papers[pid]['version_commit'])
                    status='public formal proof of indicated step'
                else:
                    f=f'manuscript/sections/{scope}.tex'
                    assert 1<=anchor<=len(public_text[pid][f].decode().splitlines())
                    status='source topic mapped to manuscript passage'
                links=public(papers[pid],f,anchor)
            else:
                pid,status,links=SPECIAL[name]
                if name in ('CLOCK','MIX'):
                    ln=14 if name=='MIX' else (26 if n<100 else 34)
                    links=f'../supplements/archival-notes/notes.tex#L{ln}'
                elif name in ('E01','E0607'):
                    ref=supplements.get(name)
                    if ref:
                        f=ref['directory']+'/supplement.tex'
                        ln=supplement_line(name,path,n)
                        links=public(ref,f,ln)
                    else:
                        links=''
                elif name=='OPTEX':
                    pid='P03 addendum' if path.startswith('E05/') else 'P02 addendum'
                    if '/Yule' in path:
                        links+='#the-signed-yule-remainder-at-quadratic-truncation'
                    elif '/有限树' in path:
                        links+='#four-and-six-leaves-in-the-finite-pda-and-yule-laws'
                    elif '/优势' in path:
                        links+='#five-nodes-with-a-heavy-internal-label'
                    else:
                        links+='#constrained-extrema-and-two-four-way-forks'
                elif name=='PRUNE':
                    links+=('#continuity-under-pruning-and-suppression' if 148<=n<163
                            else '#root-boundary-and-the-normalized-balance-jump')
                elif name=='FAMILY':
                    links='family-review.md'
            if path.startswith('阶段稿') and not direct:
                status='historical version; '+status
            maplinks=' | '.join(row[3] for row in maps[path])
            ids.add(pid)
            types.add(status)
            refs=[]
            cited=[]
            if not ispdf:
                block='\n'.join(s.splitlines()[n-1:end])
                for href in re.findall(r'\]\(([^)]+)\)',block):
                    target=posixpath.normpath(posixpath.join(posixpath.dirname(path),unquote(href).split('#')[0]))
                    if target not in st or not target.endswith(('.md','.pdf','.lean')):
                        continue
                    dests=copies.get(st[target],[])
                    if dests:
                        pid2,rel=dests[0]
                        u=public(papers[pid2],rel)
                    elif maps[target]:
                        u=maps[target][0][3]
                    else:
                        continue
                    if u not in cited:
                        cited.append(u)
                names=re.findall(r'`([\w.\']+)`',block)
                names.extend(re.findall(r'\[([\w.\']+)\]\([^)]+\.lean\)',block))
                for sym in dict.fromkeys(names):
                    cand=decls.get(sym,[])
                    if len(cand)==1 and cand[0][1] not in refs:
                        refs.append(cand[0][1])
            routes.append((path,'page' if ispdf else 'line',n,end,kind,mark,pid,status,links,maplinks,' | '.join(refs),' | '.join(cited)))
        docs.append((path,hashlib.sha256(blob).hexdigest(),len(items),
                     ' | '.join(sorted(filter(None,ids))), ' | '.join(sorted(types))))
    write('written.tsv','source_path locator start end entry_kind heading_or_locator destination evidence_kind public_passage public_source_map resolved_formal_mentions cited_source_public_locations',routes)
    write('documents.tsv','source_path sha256 locators destinations evidence_kinds',docs)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('source_repo',type=Path)
    cli.add_argument('checkout_root',type=Path)
    cli.add_argument('kernel_list',type=Path,help='Output of lake env lean KernelInventory.lean')
    cli.add_argument('--ileans',type=Path, help='Pinned source project .ilean build directory')
    args=cli.parse_args()
    doc_index(args.source_repo,args.checkout_root,args.kernel_list,
              args.ileans or args.source_repo/'Lean/.lake/build/lib/lean')

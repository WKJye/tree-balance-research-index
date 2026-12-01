"""Validate source coverage and pinned public file and line locators in the TSV register.

Supply the directory containing the local research checkout and the eight
publication checkouts. Only committed Git objects from those checkouts are read.
"""
import argparse
from collections import Counter, defaultdict
import csv
from functools import lru_cache
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
SOURCE = 'd351da7e89af23a164b573d0624170869d1a4b00'
PUBLIC_FILE = re.compile(r'https://github\.com/WKJye/([\w.-]+)/(blob|tree)/([0-9a-f]{40})/([^\s|#]+)(?:#(L[0-9]+|page=[0-9]+))?')


def table(name):
    with (ROOT / 'catalog' / name).open() as file:
        return list(csv.DictReader(file, delimiter='\t'))


@lru_cache(None)
def git_tree(repo, sha):
    records = subprocess.check_output(['git', '-C', str(repo), 'ls-tree', '-r', '-z', sha]).split(b'\0')
    result = {}
    for record in filter(None, records):
        meta, name = record.split(b'\t', 1)
        result[name.decode()] = meta.split()[2].decode()
    return result


@lru_cache(None)
def line_count(repo, object_id):
    body = subprocess.check_output(['git', '-C', str(repo), 'cat-file', 'blob', object_id])
    return len(body.splitlines())


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def main(workspace):
    paths = {r['source_path'] for r in table('source-files.tsv')}
    source = git_tree(workspace / 'broom-tree-proofs', SOURCE)
    require(paths == set(source), 'source tree differs')
    docs = table('documents.tsv')
    require({r['source_path'] for r in docs} == {p for p in paths if p.endswith(('.md', '.pdf'))}, 'document set')
    written = table('written.tsv')
    counts = Counter(r['source_path'] for r in written)
    require(all(int(r['locators']) == counts[r['source_path']] for r in docs), 'document locator count')
    for r in written:
        require(r['source_path'] in paths and int(r['end']) >= int(r['start']) >= 1, r)
        if r['locator'] == 'line':
            require(int(r['end']) <= line_count(workspace / 'broom-tree-proofs', source[r['source_path']]), r)
    formal = table('formal.tsv')
    modules = table('formal-modules.tsv')
    require({r['source_path'] for r in modules} == {p for p in paths if p.startswith('Lean/') and p.endswith('.lean') and p != 'Lean/lakefile.lean'}, 'Lean modules')
    require(len({(r['module'], r['kernel_name']) for r in formal}) == len(formal), 'duplicate module/declaration pair')
    counts = Counter(r['module'] for r in formal)
    require(all(counts[r['module']] == int(r['kernel_theorems']) for r in modules), 'per-module counts')
    targets = defaultdict(set)
    for file in (ROOT / 'catalog').glob('*.tsv'):
        for repo, kind, sha, path, anchor in PUBLIC_FILE.findall(file.read_text()):
            targets[(repo,kind,sha,unquote(path))].add(anchor)
    for (repo,kind,sha,path), anchors in targets.items():
        checkout = workspace / repo
        files = git_tree(checkout,sha)
        if kind == 'tree':
            require(any(f.startswith(path.rstrip('/') + '/') for f in files), (repo,sha,path))
            continue
        require(path in files, (repo,sha,path))
        for anchor in anchors:
            if anchor.startswith('L'):
                require(1 <= int(anchor[1:]) <= line_count(checkout, files[path]), (repo,path,anchor))
    print(f'{len(paths)} tracked source files, {len(docs)} source documents, {len(written)} written locators')
    print(f'{len(modules)} Lean modules, {len(formal)} kernel theorems')
    print(f'{len(targets)} distinct pinned Git paths; {sum(map(len, targets.values()))} public path/anchor pairs checked')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workspace', type=Path)
    main(parser.parse_args().workspace.resolve())

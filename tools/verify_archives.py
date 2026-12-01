"""Verify the eight fixed paper records using anonymous public endpoints.

Requires Python 3.10+ and curl. No API tokens or private repositories.
The paper-level and file-level evidence is written only after all checks pass.
"""
import argparse
import csv
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
VERSION = '0.1'


def download(url, accept='application/json', resolve=False):
    command = ['curl', '-q', '--silent', '--show-error', '--fail', '--location',
               '--retry', '4', '--retry-delay', '3', '--max-time', '80',
               '--connect-timeout', '15', '--proto', '=https', '--proto-redir', '=https',
               '-H', 'Accept: ' + accept, '-A', 'tree-balance-publication-index/1.0']
    if resolve:
        command.extend(['-o', '/dev/null', '-w', '%{http_code} %{url_effective}'])
    return subprocess.check_output(command + [url])


def check(ok, context):
    if not ok:
        raise ValueError(context)


def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def registry(paper):
    doi = paper['version_doi']
    a = json.loads(download('https://api.datacite.org/dois/' + doi))['data']['attributes']
    check(a['doi'] == doi and a['state'] == 'findable' and a['registered'], doi)
    check(any(t['title'] == paper['title'] for t in a['titles']), doi + ' title')
    check([(c['givenName'], c['familyName']) for c in a['creators']] == [('KJye', 'Wang')], doi + ' creator')
    check(a['version'] == VERSION, doi + ' version')
    related = {(r['relationType'], r['relatedIdentifier']) for r in a['relatedIdentifiers']}
    check(('IsVersionOf', paper['concept_doi']) in related, doi + ' series')
    target = 'https://zenodo.org/records/' + doi.split('.')[-1]
    http, landing = download('https://doi.org/' + doi, 'text/html', True).decode().split(' ', 1)
    check(http == '200' and landing.rstrip('/') == target, (doi, http, landing))
    return {'paper': paper['paper'], 'doi': doi, 'state': a['state'], 'registered_utc': a['registered'],
            'http': http, 'landing_url': landing, 'concept_doi': paper['concept_doi'], 'checked_utc': timestamp()}


def audit(paper):
    pid, slug, sha = (paper[k] for k in ('paper', 'repository', 'version_commit'))
    doi = registry(paper)
    z = json.loads(download('https://zenodo.org/api/records/' + paper['version_doi'].split('.')[-1],
                            'application/vnd.inveniordm.v1+json'))
    check(z['is_published'] and z['access']['record'] == z['access']['files'] == 'public', pid)
    check(z['pids']['doi']['identifier'] == paper['version_doi'] and
          z['parent']['pids']['doi']['identifier'] == paper['concept_doi'], pid + ' Zenodo IDs')
    check(z['metadata']['title'] == paper['title'] and z['metadata']['version'] == VERSION, pid + ' title/version')
    check(z['created'] == paper['zenodo_record_created_utc'], pid + ' release timestamp')
    url = 'https://github.com/WKJye/' + slug
    check(any(r['identifier'] == url + '/commit/' + sha and r['relation_type']['id'] == 'isderivedfrom'
              for r in z['metadata']['related_identifiers']), pid + ' source revision')
    raw = f'https://raw.githubusercontent.com/WKJye/{slug}/'
    provenance = download(raw + paper['checksum_evidence_commit'] + '/verification/provenance.md', 'text/plain').decode()
    pdf, package = pid + '-v0.1.pdf', slug + '-v0.1.zip'
    expected = {pdf, package, 'RIGHTS.txt', 'SHA256SUMS.txt'}
    check(set(z['files']['entries']) == expected, pid + ' archive names')
    contents = {}
    rows = []
    for name in sorted(expected):
        entry = z['files']['entries'][name]
        file_url = entry['links']['content']
        check(file_url.startswith(z['links']['self'] + '/files/'), name)
        data = download(file_url, '*/*')
        digest = hashlib.sha256(data).hexdigest()
        evidence = [line for line in provenance.splitlines()
                    if line.startswith('|') and name in line and digest in line]
        check(len(evidence) == 1, (pid, name, 'SHA-256 differs from pinned GitHub evidence'))
        check(len(data) == entry['size'] and 'md5:' + hashlib.md5(data).hexdigest() == entry['checksum'], name)
        contents[name] = data
        rows.append({'paper': pid, 'file': name, 'bytes': len(data), 'sha256': digest,
                     'zenodo_md5': entry['checksum'].removeprefix('md5:'),
                     'checked_utc': timestamp(), 'download_url': file_url})
    manifest = {}
    for line in contents['SHA256SUMS.txt'].decode().splitlines():
        checksum, filename = line.split('  ', 1)
        check(filename not in manifest and re.fullmatch(r'[a-f0-9]{64}', checksum), line)
        manifest[filename] = checksum
    check(manifest == {f['file']: f['sha256'] for f in rows if f['file'] != 'SHA256SUMS.txt'}, pid + ' manifest')
    with zipfile.ZipFile(io.BytesIO(contents[package])) as archive:
        check(archive.comment.decode() == sha and archive.testzip() is None, pid + ' archive commit or CRC')
        check(archive.read(slug + '-v0.1/manuscript/manuscript.pdf') == contents[pdf], pid + ' archived PDF')
    check(download(raw + sha + '/manuscript/manuscript.pdf', 'application/pdf') == contents[pdf], pid + ' GitHub PDF')
    print(pid, doi['state'], doi['http'], len(rows), 'files matched', flush=True)
    return doi, rows


def write_table(path, rows):
    with path.open('w', encoding='utf-8', newline='') as out:
        writer = csv.DictWriter(out, rows[0].keys(), delimiter='\t', lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'verification')
    args = parser.parse_args()
    with (ROOT / 'catalog' / 'papers.tsv').open() as f:
        papers = list(csv.DictReader(f, delimiter='\t'))
    check(len(papers) == len({p['version_doi'] for p in papers}) == 8, 'paper inventory')
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(audit, papers))
    args.output.mkdir(parents=True, exist_ok=True)
    write_table(args.output / 'datacite.tsv', [d for d, _ in results])
    write_table(args.output / 'zenodo-files.tsv', [row for _, files in results for row in files])


if __name__ == '__main__':
    main()

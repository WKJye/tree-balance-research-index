"""Read the eight public GitHub releases and resolve their original v0.1.0 tags."""
import argparse
import csv
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from verify_archives import ROOT, check, download, timestamp, write_table


def verify(p):
    slug = p['repository']
    base = 'https://api.github.com/repos/WKJye/' + slug
    version = 'v0.1.0'
    release = json.loads(download(base + '/releases/tags/' + version))
    check(release['tag_name'] == version and not (release['draft'] or release['prerelease']), slug)
    check(release['published_at'] == p['release_published_utc'], slug + ' release time')
    git_url = 'https://github.com/WKJye/' + slug + '.git'
    tag = 'refs/tags/' + version
    refs = subprocess.check_output(['git', '-c', 'credential.helper=', 'ls-remote',
                                    git_url, tag, tag + '^{}'], text=True)
    commits = {ref: sha for sha, ref in (line.split() for line in refs.splitlines())}
    target = commits.get(tag + '^{}', commits.get(tag))
    check(target == p['version_commit'], slug + ' tag target')
    return {'paper': p['paper'], 'tag': version, 'version_commit': target, 'release_id': release['id'],
            'github_published_utc': release['published_at'], 'checked_utc': timestamp(),
            'release_url': release['html_url']}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'verification')
    args = parser.parse_args()
    with (ROOT / 'catalog' / 'papers.tsv').open() as file:
        papers = list(csv.DictReader(file, delimiter='\t'))
    with ThreadPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(verify, papers))
    args.output.mkdir(parents=True, exist_ok=True)
    write_table(args.output / 'github-releases.tsv', rows)
    print(f"{len(rows)} public v0.1.0 releases retain their archived commits")

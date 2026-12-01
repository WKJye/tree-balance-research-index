# Independent archival verification

All eight Version 0.1 DOIs were looked up individually using the production DataCite public API. The protocol checked the DOI, title, sole creator, version, nonempty registration timestamp, `findable` state and `IsVersionOf` relation. A separate anonymous GET to the DOI resolver had to finish with HTTP 200 at exactly the corresponding Zenodo record. The registry's registration time, the repository's release time and the Zenodo record's creation time are separate fields.

- [SHA-256 of the index tables, report, and addenda](index-files.sha256)
- [DataCite registration and DOI resolver observations](datacite.tsv)
- [Public Zenodo file bytes, SHA-256, MD5, check times and download URLs](zenodo-files.tsv)
- [GitHub v0.1.0 publication times and tag targets](github-releases.tsv)
- [Six supplementary release assets, timestamps, and verified SHA-256](supplement-assets.tsv)
- [Paper identifiers and fixed Git evidence commits](../catalog/papers.tsv)

The full body of every deposited file was retrieved from its public Zenodo content endpoint using curl without a configuration file, session, token or login. Each record had one PDF, one source ZIP, a rights notice and a checksum manifest. The SHA-256 of each downloaded file, including the manifest, was matched against the per-file hash in an independently retrieved, pinned GitHub provenance document. The deposited manifest itself matched the three other files. The Zenodo MD5 and byte count also matched. Every ZIP passed CRC checks, named the archived Git commit in its comment, and contained the same PDF as the standalone deposit and the fixed public GitHub blob.

The eight original GitHub release records and their timestamps were also fetched from the public GitHub API. Each tag was dereferenced by Git and compared to the commit named in the deposited record. Later supplementary releases have separate identifiers. DOI series identifiers are recorded from DataCite relationships; the DOI checks in the first table are for the eight individual paper versions. Retrying an intermediate HTTP response does not count as a successful hash check.

To repeat the audit, run from the index root with network access, Python 3.10+, Git and curl. Output paths can point to a fresh directory so the dated evidence remains available.

```sh
python3 -B tools/verify_archives.py --output /tmp/tree-record-check
python3 -B tools/verify_releases.py --output /tmp/tree-record-check
```

The E01 and E06-07 release checks downloaded all six public GitHub assets and verified their bytes. The six SHA-256 results also agree with the GitHub release API asset digests. They are listed separately from the 32 original Zenodo files.

The [catalogue consistency check](../tools/check_catalog.py) reads the pinned source and publication Git objects to validate file coverage, kernel module counts, written positions, public blobs and line anchors. Run `python3 -B tools/check_catalog.py /path/to/checkouts` with the research and publication checkouts arranged as in the [inventory](../catalog/inventory.md). A valid target identifies an existing passage; the evidence category describes its mathematical scope.

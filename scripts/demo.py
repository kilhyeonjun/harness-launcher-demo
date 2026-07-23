#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'evidence/catalog.json'
PROFILE = re.compile(r'^[A-Za-z_][A-Za-z0-9_-]*$')


def load_catalog() -> list[dict]:
    return json.loads(CATALOG.read_text(encoding='utf-8'))['documents']


def source_path(relative: str) -> Path:
    path = (ROOT / relative).resolve()
    path.relative_to(ROOT)
    return path


def profile_prefix(path: Path) -> str:
    values = {}
    for line in path.read_text(encoding='utf-8').splitlines():
        if '=' not in line:
            continue
        key, value = line.split('=', 1)
        values[key] = value.strip().strip('"\'')
    prefix = values.get('HARNESS_PREFIX', '')
    if not PROFILE.fullmatch(prefix):
        raise ValueError(f'invalid profile prefix: {path}')
    return prefix


def verify() -> list[dict]:
    documents = load_catalog()
    by_id = {item['id']: item for item in documents}
    if len(by_id) != len(documents):
        raise ValueError('duplicate document id')

    prefixes = [profile_prefix(path) for path in sorted(ROOT.glob('profiles/*/config/launcher.env'))]
    if len(prefixes) < 2 or len(prefixes) != len(set(prefixes)):
        raise ValueError('profile prefixes must be unique')
    if any(ROOT.rglob('.harness')):
        raise ValueError('generated runtime state must not be committed')

    for item in documents:
        path = source_path(item['path'])
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != item['sha256']:
            raise ValueError(f'digest drift: {item["id"]}')
        missing = set(item.get('related', [])) - by_id.keys()
        if missing:
            raise ValueError(f'unknown relationship from {item["id"]}: {sorted(missing)}')
    return documents


def search(query: str) -> list[dict]:
    terms = set(re.findall(r'[a-z0-9_-]+', query.casefold()))
    matches = []
    for item in verify():
        haystack = ' '.join([item['title'], *item.get('keywords', [])]).casefold()
        if terms and all(term in haystack for term in terms):
            text = source_path(item['path']).read_text(encoding='utf-8')
            matches.append({'id': item['id'], 'path': item['path'], 'source': text})
    return matches


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('verify')
    query = sub.add_parser('search')
    query.add_argument('query')
    args = parser.parse_args()
    try:
        if args.command == 'verify':
            documents = verify()
            print(f'PASS: {len(documents)} sources and 2 profile boundaries verified')
        else:
            matches = search(args.query)
            for item in matches:
                print(f'[{item["id"]}] {item["path"]}')
                print(item['source'].strip())
            if not matches:
                print('No verified candidates')
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        print(f'FAIL: {error}')
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

# harness-launcher-demo

A public-safe contract demo for [`harness-launcher`](https://github.com/kilhyeonjun/harness-launcher).

It demonstrates two things without copying private project policy or company data:

1. separate project profiles with unique launcher prefixes;
2. candidate retrieval followed by source-path and SHA-256 verification before a claim is used.

This repository is **not** the private production harness and does not claim to reproduce its RAG or knowledge-graph implementation. The search command is deliberately small, deterministic keyword matching so the verification contract remains inspectable.

## Run the evidence contract

```bash
python3 scripts/demo.py verify
python3 scripts/demo.py search boundary
python3 -m unittest discover -s tests -v
```

`search` prints candidate IDs only after `verify` confirms every catalog path, digest, and relationship. Edit a source file without updating the catalog and verification fails closed.

## Try the public launcher

```bash
brew tap kilhyeonjun/tap
brew install harness-launcher

git clone https://github.com/kilhyeonjun/harness-launcher-demo.git
cd harness-launcher-demo
harness-profile register "$PWD/profiles/personal"
harness-profile register "$PWD/profiles/platform"
```

The registered commands are `demo_personal` and `demo_platform`. A supported AI CLI and its own authentication are still required to launch a session.

## Public boundary

Included:

- sanitized sample profile registration;
- deterministic evidence catalog and source verification;
- CI tests for path escape, digest drift, and relationship integrity.

Excluded:

- credentials, auth stores, local MCP overlays, sessions, runtime homes;
- private source documents, company/client names, internal profile aliases;
- production RAG/KG indexes, measurements, and repository inventories.

## License

MIT

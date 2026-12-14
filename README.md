# harness-launcher-demo

Which Codex profile would this directory select? Try two projects with the same command, then see what happens outside both. This example uses the real [`harness-launcher`](https://github.com/kilhyeonjun/harness-launcher) resolver without starting an agent or requiring a login.

## Try the public launcher

On macOS with Zsh, Git, Homebrew and Python 3.11+, install the launcher and clone this repository:

```zsh
brew tap kilhyeonjun/tap
brew install harness-launcher
git clone https://github.com/kilhyeonjun/harness-launcher-demo.git
cd harness-launcher-demo
```

Registration executes `config/launcher.env` as shell code. Inspect [personal](profiles/personal/config/launcher.env) and [platform](profiles/platform/config/launcher.env) before running the example. From the repository root:

```zsh
python3 scripts/try_profiles.py
```

The demo uses a temporary home, so your own profile registry and shell startup files stay untouched. It checks the selected profile **and** directory for each result, then removes the temporary registrations.

| Working directory | Expected result of `harness-auto --explain codex` |
| --- | --- |
| `profiles/personal` | `demo_personal` |
| `profiles/platform` | `demo_platform` |
| Repository root | Refused: no registered profile owns this directory |

This proves routing, not credential isolation. For how the launcher prepares sessions and shares the native login, see [Codex integration](https://github.com/kilhyeonjun/harness-launcher/blob/main/docs/codex-integration.md).

## Run the evidence contract

A separate, offline Python example retrieves candidates by keyword and verifies their source paths, SHA-256 digests and relationships. It does not require the launcher.

```bash
python3 scripts/demo.py verify
python3 scripts/demo.py search boundary
python3 -m unittest discover -s tests -v
```

`search` prints candidate IDs only after `verify` confirms every catalog path, digest, and relationship. Edit a source file without updating the catalog and verification fails closed.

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

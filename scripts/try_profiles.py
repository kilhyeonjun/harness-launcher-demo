"""Exercise the installed launcher without starting an AI session."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    for command in ('harness-profile', 'harness-auto'):
        if not shutil.which(command):
            raise SystemExit(f'{command} not found. Install harness-launcher with Homebrew first.')

    with tempfile.TemporaryDirectory(prefix='launcher-demo-') as home:
        env = {'HOME': home, 'PATH': os.environ['PATH']}
        for name in ('personal', 'platform'):
            directory = f'profiles/{name}'
            print(f'$ harness-profile register {directory}', flush=True)
            subprocess.run(['harness-profile', 'register', directory], cwd=ROOT,
                           env=env, check=True, stdout=subprocess.DEVNULL)

        for name in ('personal', 'platform', None):
            directory = f'profiles/{name}' if name else '.'
            cwd = ROOT / directory
            print(f'\n{directory} $ harness-auto --explain codex', flush=True)
            result = subprocess.run(['harness-auto', '--explain', 'codex'], cwd=cwd,
                                    env=env, capture_output=True, text=True)
            if name is None:
                if result.returncode != 2 or 'no registered harness contains' not in result.stderr:
                    raise SystemExit(f'Expected an unregistered directory, got: {result.stderr or result.stdout}')
                print(result.stderr.strip())
                continue
            if result.returncode:
                raise SystemExit(result.stderr.strip())
            route = json.loads(result.stdout)
            if (route['profile'] != f'demo_{name}' or Path(route['harness_root']) != cwd
                    or Path(route['work_root']) != cwd or route['agent'] != 'codex'):
                raise SystemExit(f'Unexpected route: {route}')
            print(f"{route['profile']}  ({route['reason']})")


if __name__ == '__main__':
    main()

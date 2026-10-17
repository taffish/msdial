#!/usr/bin/env python3
"""隔离替身仅注入上游失败，验证生产 smoke 保留 stage/退出码/日志并清理 scratch。"""
import os, subprocess, tempfile
from pathlib import Path
before=set(Path('/tmp').glob('taf-msdial-smoke.*'))
with tempfile.TemporaryDirectory(prefix='msdial-failure-') as tmp:
    script=Path(tmp)/'MSDIALCUI';script.write_text('#!/bin/sh\necho INJECTED-UPSTREAM-FAILURE >&2\nexit 17\n');script.chmod(0o755)
    r=subprocess.run(['msdial-smoke','core'],env=dict(os.environ,PATH=tmp+':'+os.environ['PATH']),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    print(r.stdout)
    assert r.returncode==17 and 'stage=core exit=17' in r.stdout and 'INJECTED-UPSTREAM-FAILURE' in r.stdout
assert set(Path('/tmp').glob('taf-msdial-smoke.*'))==before
print('PASS smoke original exit/stage/tail/scratch cleanup')

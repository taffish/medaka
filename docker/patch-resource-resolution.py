#!/usr/bin/env python3
"""Apply the reviewed resource-only change to exact official Medaka 2.3.0."""
import difflib
import hashlib
from pathlib import Path
import sys

path = Path(sys.argv[1])
output = Path(sys.argv[2])
original = path.read_text()
if hashlib.sha256(original.encode()).hexdigest() != '83f5d3293b23baad2ea9ba7b07c2cc0a5c75d2629c883e77f15215a79925cff1':
    raise SystemExit('official models.py SHA mismatch; no patch applied')
start = original.index('        # check for model in model stores\n')
end = original.index('    raise RuntimeError("Model resolution failed")\n', start)
block = original[start:end]
# The caller also verifies the official wheel SHA before installation.
if 'requests.get(url).content' not in block or original.count('def resolve_model(') != 1:
    raise SystemExit('unexpected upstream model resolver; refuse fuzzy patch')
replacement = '''        # TAFFISH resource boundary: no implicit network or shared-store writes.
        # Only lookup/integrity changes; model loading/inference remains upstream.
        from taffish_medaka_resources import resolve_available
        return resolve_available(model, medaka.options.model_stores[0])
'''
modified = original[:start] + replacement + original[end:]
output.write_text(''.join(difflib.unified_diff(original.splitlines(True), modified.splitlines(True),
                        fromfile='upstream/medaka/models.py', tofile='packaged/medaka/models.py')))
path.write_text(modified)
print('RESOURCE_PATCH', hashlib.sha256(original.encode()).hexdigest(),
      hashlib.sha256(modified.encode()).hexdigest())

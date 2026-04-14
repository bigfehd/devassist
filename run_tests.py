import sys
sys.path.insert(0, 'src')

import subprocess
result = subprocess.run(
    [sys.executable, '-m', 'pytest', 'tests/', '-v', '--tb=short'],
    capture_output=True,
    text=True
)
print(result.stdout)
if result.stderr:
    print("STDERR:")
    print(result.stderr)

"""
Builds ChallengeDex.exe using PyInstaller.
Run once:  python build_exe.py
Output:    dist/ChallengeDex.exe
"""
import subprocess
import sys
import os

print('=== ChallengeDex — Build Executable ===\n')

# Install PyInstaller if not already present
print('Checking PyInstaller...')
subprocess.run([sys.executable, '-m', 'pip', 'install', 'pyinstaller', '--quiet'], check=True)

sep = ';' if sys.platform == 'win32' else ':'

args = [
    sys.executable, '-m', 'PyInstaller',
    '--onefile',
    '--name', 'ChallengeDex',
    '--clean',
    f'--add-data=templates{sep}templates',
    f'--add-data=static{sep}static',
]

# Bundle any cache files that exist
for fname in ('pokemon_cache.json', 'moves_detail_cache.json', 'moves_cache.json'):
    if os.path.exists(fname):
        args.append(f'--add-data={fname}{sep}.')
        print(f'  + bundling {fname}')
    else:
        print(f'  ! {fname} not found — moves/pokemon data will be missing at runtime')

args.append('launcher.py')

print('\nRunning PyInstaller...\n')
result = subprocess.run(args)

print()
if result.returncode == 0:
    exe = os.path.join('dist', 'ChallengeDex.exe' if sys.platform == 'win32' else 'ChallengeDex')
    print(f'Done!  {exe}')
    print('Double-click it to launch ChallengeDex in your browser.')
else:
    print('Build failed — check the output above.')

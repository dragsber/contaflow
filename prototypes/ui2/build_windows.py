"""Build separata UI-2. Non tocca build o dati dell'app principale."""
from pathlib import Path
import subprocess
import sys

if __name__ == '__main__':
    if sys.platform != 'win32':
        raise SystemExit('La build Windows richiede Windows.')
    root = Path(__file__).resolve().parents[2]
    subprocess.check_call([sys.executable, '-m', 'PyInstaller', '--clean', '--noconfirm',
        '--onedir', '--windowed', '--name', 'ContaFlow-UI2', '--collect-all', 'sv_ttk',
        '--paths', str(root), '--distpath', str(root/'prototypes/ui2/dist'),
        '--workpath', str(root/'prototypes/ui2/build'),
        '--specpath', str(root/'prototypes/ui2/build'), str(root/'prototypes/ui2/entry.py')], cwd=root)

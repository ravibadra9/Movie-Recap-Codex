import sys, subprocess, os, shutil
from pathlib import Path
root = Path(__file__).resolve().parent
os.chdir(root)
if sys.version_info[:2] != (3, 11):
    sys.exit('Use Python 3.11')
def run(*args):
    subprocess.run(args, check=True)
args = sys.argv[1:]
python = root/'.venv'/'Scripts'/'python.exe'
if '--check-only' in args:
    args.remove('--check-only')
    if not python.exists():
        python = sys.executable
else:
    if not python.exists():
        run(sys.executable, '-m', 'venv', '.venv')
    run(python, '-m', 'pip', 'install', '--disable-pip-version-check', '-r', 'requirements.txt')
    if not all(shutil.which(tool) for tool in ('ffmpeg','ffprobe')):
        run('winget', 'install', '--exact', '--id', 'Gyan.FFmpeg', '--source', 'winget', '--silent')
        for base in (Path(os.environ['LOCALAPPDATA'])/'Microsoft'/'WinGet', Path(os.environ['ProgramFiles'])/'WinGet'):
            os.environ['PATH'] += os.pathsep + str(base/'Links')
            for exe in (base/'Packages').glob('Gyan.FFmpeg_*/**/ffmpeg.exe'):
                os.environ['PATH'] += os.pathsep + str(exe.parent)
run(python, 'check.py', *args)
if Path(python).parent.parent == root/'.venv':
    run(python, '-m', 'pip', 'check')
else:
    print('No project environment yet. Checking imports only. Run Setup.cmd to install and validate the isolated environment.')
run(python, '-c', 'import numpy, cv2, faster_whisper, scipy, soundfile, PIL; print("Library imports OK")')

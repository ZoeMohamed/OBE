import os,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parent
python=root/'.venv'/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
if not python.exists():raise SystemExit('Jalankan python setup.py terlebih dahulu.')
subprocess.run([str(python),str(root/'manage.py'),'runserver','127.0.0.1:8000'],cwd=root,check=True)

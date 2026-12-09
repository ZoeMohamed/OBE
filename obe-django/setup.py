"""Cross-platform local installer. Run: python setup.py (this is not a pip package)."""
import os,secrets,subprocess,sys,venv
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
if sys.version_info<(3,10):raise SystemExit('Gunakan Python 3.10 atau lebih baru; disarankan 3.12/3.13.')
env=root/'.venv'
if not env.exists():venv.create(env,with_pip=True)
python=env/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
if not (root/'.env').exists():
    fd=os.open(str(root/'.env'),os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'w') as f:f.write('DJANGO_DEBUG=1\nDJANGO_SECRET_KEY='+secrets.token_urlsafe(48)+'\nDJANGO_ALLOWED_HOSTS=127.0.0.1,localhost\n')
def run(*args):subprocess.run([str(python),*args],check=True)
run('-m','pip','install','-r','requirements.txt')
run('manage.py','migrate','--noinput')
run('manage.py','seed_demo')
run('manage.py','check_demo')
print('\nBuat akun administrator. Jika sudah punya, jawab n.')
if input('Buat administrator sekarang? [Y/n] ').strip().lower()!='n':run('manage.py','createsuperuser')
print('\nSelesai. Jalankan: python run.py  lalu buka http://127.0.0.1:8000')

import sys
import os

app_dir = os.path.dirname(os.path.abspath(__file__))
venv_path = os.path.join(app_dir, 'venv')

activate = os.path.join(venv_path, 'bin', 'activate_this.py')
if os.path.exists(activate):
    exec(open(activate).read(), {'__file__': activate})
else:
    import site
    site.addsitedir(os.path.join(venv_path, 'lib', 'python3.11', 'site-packages'))

if app_dir not in sys.path:
    sys.path.insert(0, app_dir)

from app import app as application

git clone <repo>
cd project
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

by doing this, the python and pip that is installed on the machine is not used, rather the python and pip in the .venv will be used. the global python is only used to run 
python -m venv .venv. You run .venv\Scripts\activate to basically use the .venv instead of the global python/pip.
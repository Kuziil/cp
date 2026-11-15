.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe culinary\manage.py migrate
.venv\Scripts\python.exe cp\manage.py migrate
.venv\Scripts\python.exe cp\seed.py
.venv\Scripts\python.exe culinary\manage.py runserver 8000
.venv\Scripts\python.exe cp\manage.py runserver 8001

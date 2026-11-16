.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe culinary\manage.py migrate
.venv\Scripts\python.exe cp\manage.py migrate
.venv\Scripts\python.exe cp\seed.py
.venv\Scripts\python.exe culinary\manage.py runserver 8000
.venv\Scripts\python.exe cp\manage.py runserver 8001

Проверка почты culinary из корня проекта (адрес вводится по запросу):

```powershell
.venv\Scripts\python.exe culinary\check_email.py
```

Русский текст письма хранится в UTF-8 в самом скрипте. Не передавайте Python-код
с кириллицей через PowerShell-конвейер `... | python`: при несовпадении кодировок
символы могут замениться на `?` ещё до отправки. Уже заменённый текст настройка
UTF-8 не восстановит; после исправления нужно отправить новое письмо.

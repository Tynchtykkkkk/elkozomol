@echo off
chcp 65001 >nul
echo === ЭЛ КӨЗӨМӨЛ: первоначальная настройка ===
python -m venv venv
call venv\Scripts\activate
python -m pip install -r requirements.txt
if not exist .env copy .env.example .env
python manage.py makemigrations accounts reports
python manage.py migrate
python manage.py seed_demo
echo.
echo Готово. Запуск: venv\Scripts\activate ^&^& python manage.py runserver
pause

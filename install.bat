@echo off
echo Установка зависимостей для Telegram to Excel Exporter...
echo.

REM Проверяем наличие Python
python --version >nul 2>&1
if errorlevel 1 (
    echo Ошибка: Python не найден. Установите Python 3.8 или выше.
    pause
    exit /b 1
)

echo Python найден. Устанавливаем зависимости...
pip install -r requirements.txt

if errorlevel 1 (
    echo Ошибка при установке зависимостей.
    pause
    exit /b 1
)

echo.
echo Зависимости успешно установлены!
echo.
echo Следующие шаги:
echo 1. Создайте файл .env и добавьте в него ваш токен бота
echo 2. Запустите telegram_to_excel.py или simple_example.py
echo.
pause 
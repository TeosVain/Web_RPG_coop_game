# Dungeons_Dragons_Backend_DRF

## Запуск проекта
1. Для поднятия базы данных достаточно прописать файл .env на основе .env.sample
2. **Так же должен быть установлен docker** Можно использовать desktop приложение.
3. Из корневой папки проекта (вместе с файлом docker_compose.yml) необходимо выполнить команду:
```bash
docker compose -f docker_compose.yml up
```
4. Установить необходимые зависимости:
```bash
python3.11 -m venv venv
. venv/bin/activate
pip install -r requirements.txt
```
5. Далее можно запустить проект django выполнив все миграции
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```
**Все команды адаптированы под MAC OS**

На текущий момент недостпуно создание суперпользователя


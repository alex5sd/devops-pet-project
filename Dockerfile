# 1. Берем легкий официальный образ Линукс с уже установленным Python 3.11
 FROM python:3.11-slim
 
# 2. Создаем рабочую папку внутри контейнера и переходим в нее
 WORKDIR /code
 
# 3. Копируем туда библиотеки и запускаем их
 COPY app/requirements.txt /code/requirements.txt
 RUN pip install --no-cache-dir -r /code/requirements.txt

# 4. Копируем сам код нашего приложения
COPY app /code/app

# 5. Запускаем веб-сервер Uvicorn на порту 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

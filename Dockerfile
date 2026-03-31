FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py isbn_utils.py open_library.py decode_cli.py schema.sql ./
COPY templates/ ./templates/

ENV APP_HOST=0.0.0.0
ENV PORT=5000
ENV DB_HOST=db
ENV DB_USER=postgres
ENV DB_NAME=isbn_decoder
ENV DB_PASSWORD=postgres

EXPOSE 5000

CMD ["python", "app.py"]

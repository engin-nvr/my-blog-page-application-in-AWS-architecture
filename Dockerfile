FROM docker.io/library/python:3.14-alpine
WORKDIR /app
COPY requirements.txt .
# Build tools and pip are only needed at build time.
RUN apk upgrade --no-cache \
 && apk add --no-cache mariadb-connector-c \
 && apk add --no-cache --virtual .build gcc musl-dev mariadb-connector-c-dev pkgconf \
 && pip install --no-cache-dir -r requirements.txt \
 && pip uninstall -y pip \
 && apk del .build
COPY src/ .
RUN SECRET_KEY=build DB_HOST=build DB_USER=build DB_PASSWORD=build python manage.py collectstatic --noinput \
 && chown -R 10001 media_root
USER 10001
EXPOSE 8080
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--threads", "4", "--worker-tmp-dir", "/dev/shm", "cblog.wsgi"]

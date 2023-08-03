FROM arquitectura-public-registry.ajuntament.bcn/imi/python:3.11.1-slim-bullseye-1 as builder
ENV PYTHONUNBUFFERED 1

RUN mkdir -p /srv

RUN pip install --upgrade pip
RUN pip install poetry

WORKDIR /srv

COPY . .

RUN poetry config virtualenvs.create false
RUN poetry install



ENTRYPOINT ["/srv/docker/entrypoint.sh"]

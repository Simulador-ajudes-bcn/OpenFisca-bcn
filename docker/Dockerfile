FROM arquitectura-public-registry.ajuntament.bcn/imi/python:3.7.16-slim-bullseye-1 as builder
ENV PYTHONUNBUFFERED 1

RUN apt-get update \
    && xargs apt-get install -y --no-install-recommends build-essential \
    && apt-get clean -y \
    && apt-get autoremove -y \
    && rm -rf /tmp/* /var/tmp/* \
    && rm -rf /var/lib/apt/lists/*


COPY /requirements /app/requirements/
COPY wheels /app/wheels/

WORKDIR /app/requirements
RUN pip install -U pip \
    && pip wheel -r requirements.txt -w /wheels

WORKDIR /app
COPY . .
RUN pip uninstall OpenFisca-Barcelona -y
RUN rm /app/wheels/OpenFisca_Barcelona-1.0.0-py3-none-any.whl
RUN make clean && make build


## Release image
FROM arquitectura-public-registry.ajuntament.bcn/imi/python:3.7.16-slim-bullseye-1
ENV PYTHONUNBUFFERED=1


# Install python dependencies
COPY requirements /requirements
COPY --from=builder /app/wheels /wheels
RUN pip install -U pip \
    && pip install --no-cache-dir \
                -r /requirements/requirements.txt \
                -f /wheels \
    && rm -rf /requirements /wheels

# Create user and group
RUN groupadd --system django \
    && useradd --system -g django django

# Add configuration
COPY docker/entrypoint.sh /entrypoint.sh
RUN chmod 755 /entrypoint.sh
COPY docker/uwsgi.ini /etc/uwsgi/uwsgi.ini

# Add application sources
WORKDIR /app
COPY src/ .
RUN chown -R django /app

USER django

ENTRYPOINT ["/entrypoint.sh"]
EXPOSE 8080

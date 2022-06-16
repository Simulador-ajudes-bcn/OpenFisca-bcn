FROM registry.ajuntament.bcn/imi/python:3.7.4-slim-2

RUN pwd
RUN ls

COPY ./setup.* ./docker/docker-entrypoint.sh /

RUN apt update && \
	apt install build-base && \
	apt install linux-headers && \
	apt install yaml-dev && \
	pip install --upgrade pip==20.0.2 && \
	pip install Cython && \
	pip install -e ".[test]" && \
	rm /setup.py /setup.cfg

EXPOSE 2000


WORKDIR /usr/src/app

ENTRYPOINT [ "/docker-entrypoint.sh" ]

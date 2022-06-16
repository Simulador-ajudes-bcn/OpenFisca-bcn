FROM python:3.7-slim-buster

COPY ./setup.* ./docker/docker-entrypoint.sh /

RUN apt update && \
	apt install build-essential libyaml-dev -y && \
	pip install --upgrade pip && \
	pip install Cython && \
	pip install -e ".[test]" && \
	rm /setup.py /setup.cfg

EXPOSE 2000

WORKDIR /usr/src/app

ENTRYPOINT [ "/docker-entrypoint.sh" ]

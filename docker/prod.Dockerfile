FROM registry.ajuntament.bcn/imi/python:3.7.4-slim-2

RUN pwd
RUN ls

COPY . .

RUN echo "----------"
RUN pwd
RUN ls

RUN apt update && \
	apt install build-essential libyaml-dev -y && \
	pip install --upgrade pip && \
	pip install Cython && \
	pip install -e ".[test]" && \
	rm /setup.py /setup.cfg

EXPOSE 2000


WORKDIR /usr/src/app

ENTRYPOINT [ "/docker-entrypoint.sh" ]

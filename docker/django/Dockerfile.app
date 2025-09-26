FROM python:3.8.13-buster

WORKDIR /usr/src/app

RUN apt-get update && apt-get upgrade -y && apt-get install lsb-release -y && rm -rf /var/lib/apt/lists/*

COPY shared-requirements.txt ./
RUN pip install --no-cache-dir -r shared-requirements.txt

RUN mkdir -p /var/logs

RUN useradd -r -d /usr/src/app -s /sbin/nologin -g root -u 1001 myluser && groupadd -g 1001 myluser
RUN chown myluser -R /var/logs
USER 1001

COPY etc/startapp.sh /run/
CMD [ "bash", "/run/startapp.sh" ]

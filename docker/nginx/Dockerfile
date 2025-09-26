FROM nginx:1.21.1

RUN mkdir -p /var/static
RUN mkdir -p /var/media

RUN openssl dhparam -out /etc/nginx/dhparam.pem 1024

RUN apt-get update && apt-get upgrade -y && apt-get install -y lsb-release \
	wget \
	python3 \
	&& rm -rf /var/lib/apt/lists/*


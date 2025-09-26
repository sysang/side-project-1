# Software
- python, pip # update-alternatives --install /usr/bin/python python /usr/bin/python3.7 1
- python3.7-dev, build-essential, libpq-dev
- nginx
- postgresql
- torch==1.7.0+cpu -f https://download.pytorch.org/whl/torch_stable.html
- gunicorn
- supervisor

# Configuration
- Configure nginx server
- Create database/user
- Create cache table
- Collect static files
- Configure supervisord

# Notes
- Before installing `pip install psycopg2`, run `apt-get install python3.7-dev libpq-dev build-essential`
- Download Spacy pretrained model `python -m spacy download en_core_web_lg`
- Copy syntax_iterators.py in to dist-packages/spacy/lang/nl/
- Edit dist-packages/spacy/lang/nl/\_\_init\_\_.py
- python path/to/project/download_sbert_model.py

# Create new login user, https://linuxize.com/post/how-to-create-users-in-linux-using-the-useradd-command/
- apt install zsh
- useradd -m -r -g users -G sudo -s /usr/bin/zsh tiger
- passwd tiger
- sh -c "$(curl -fsSL https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/tools/install.sh)"
- mkdir -p ~/.config/nvim/autoload
- wget https://raw.githubusercontent.com/junegunn/vim-plug/master/plug.vim -O ~/.config/nvim/autoload/plug.vim

# Installing nginx
- sudo apt install curl gnupg2 ca-certificates lsb-release
- echo "deb http://nginx.org/packages/ubuntu `lsb_release -cs` nginx" | sudo tee /etc/apt/sources.list.d/nginx.list
- ``echo -e "Package: *\nPin: origin nginx.org\nPin: release o=nginx\nPin-Priority: 900\n" | sudo tee /etc/apt/preferences.d/99nginx``
- curl -o /tmp/nginx_signing.key https://nginx.org/keys/nginx_signing.key
- (optional, verify that the downloaded file contains the proper key) gpg --dry-run --quiet --import --import-options show-only /tmp/nginx_signing.key
- sudo mv /tmp/nginx_signing.key /etc/apt/trusted.gpg.d/nginx_signing.asc
- sudo apt update
- sudo apt isntall nginx

# Create postgresql database user
- sudo -u postgres psql -c "create role myldb_dev login SUPERUSER  password '111'"
- sudo -u postgres psql -c "create database myldb_dev"
- sudo -u postgres psql -c "grant all privileges on database myldb_dev to myldb_dev"
- sudo -u postgres psql -c 'drop user myldb_dev'
- sudo -u postgres psql -c 'drop database myldb_dev'
- Edit `/etc/postgresql/13/main/pg_hba.conf`, (link: https://www.postgresql.org/docs/12/auth-pg-hba-conf.html)
```
host    myldb_dev        myldb_dev          172.17.0.1/2         md5
host    myldb_dev        template1          172.17.0.1/2         md5
```
# Export/Import database
- docker network ls
- docker network inspect bridge_default
- su postgres && createdb myldb_dev (optional)
- su postgres && dropdb myldb_dev (optional)
- pg_dump --password --username=myldb_dev --host=192.168.58.7 --port=5432 --clean --create --dbname=myldb_dev -f dpexport-10072021.pgsql
- psql --password --username=myldb_dev --host=172.17.0.3 --port=5432 myldb_dev -f data/dpexport-10072021.pgsql

# HTTPS
## How To Create a Self-Signed SSL Certificate for Nginx
Link: https://www.digitalocean.com/community/tutorials/how-to-create-a-self-signed-ssl-certificate-for-nginx-in-ubuntu-16-04?utm_source=pocket_mylist

## Getting Chrome to accept self-signed localhost certificate
Link: https://stackoverflow.com/questions/7580508/getting-chrome-to-accept-self-signed-localhost-certificate/60516812#60516812

## Using acmesh to issue ssl certificate
Link: https://github.com/acmesh-official/acme.sh/wiki/How-to-issue-a-cert

## Letsencrypt, acme practice of using nginx option
Steps:
- Login as root
- Install acmesh: `wget -O -  https://get.acme.sh | sh -s email=my@example.com` --force
- Configure nginx vhost for site1.dsysang.xyz
- `acme.sh --issue -d site1.dsysang.xyz --nginx /etc/nginx/conf.d/site1.dsysang.xyz.conf`
- `acme.sh --install-cert -d site1.dsysang.xyz --cert-file /etc/nginx/ssl/site1.dsysang.xyz/_cert.crt --key-file /etc/nginx/ssl/site1.dsysang.xyz/_key.key --reloadcmd "service nginx force-reload"`
- (optional) check crontab of "daily cron job to check and renew the certs if needed"

For admin site:
- /etc/certbot/acme.sh --issue -d admin.meetyourlead.one --nginx /etc/nginx/conf.d/admin.nginx --home /etc/certbot/ --server buypass
- /etc/certbot/acme.sh --install-cert -d admin.meetyourlead.one --fullchain-file /etc/certs/admin-meetyourlead-one/fullchain.pem --key-file /etc/certs/admin-meetyourlead-one/privkey.pem --home /etc/certbot/

# Resolve Errors
## django-dbbackpup: "password authentication failed for user"
database password should not include special character (or very limited number, see issue: https://github.com/django-dbbackup/django-dbbackup/issues/267)

# Setup cron jobs
- `10 * * * * /usr/bin/docker exec -d myl-api_mylapi_app_1 bash -c '/usr/local/bin/python /usr/src/app/manage.py runcrons' > /dev/null`
- `0 0 * * * /usr/bin/docker exec -d myl-api-httpd-1 bash -c '/etc/certbot/acme.sh --cron --home "/etc/certbot"' > /dev/null`

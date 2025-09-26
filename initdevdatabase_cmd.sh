#! /bin/bash

# parse value from .env and export to env variables
if [ -f .env ]
then
  export $(cat .env | sed 's/#.*//g' | xargs)
fi

PGPASSWORD=$(printenv 'POSTGRES_PASSWORD') dropdb -U $(printenv 'POSTGRES_USER') -h $(printenv 'DATABASE_HOST') $(printenv 'DATABASE_NAME')
PGPASSWORD=$(printenv 'POSTGRES_PASSWORD') createdb -U $(printenv 'POSTGRES_USER') -h $(printenv 'DATABASE_HOST') $(printenv 'DATABASE_NAME')

python manage.py migrate

python manage.py createsuperuser --noinput --username 'dsysang' --email 'dsysang@cmsdemo.sysang'
python manage.py createsuperuser --noinput --username 'mbrouwer' --email 'mbrouwer@myl.com'



## Link: https://djangocentral.com/using-postgresql-with-django/

```shell
sudo apt-get install postgresql postgresql-contrib
sudo apt install libpython3.7-dev
#sudo apt-get install libpq-dev python3-dev

pip install psycopg2
```

## On production
```sql
# sudo -u postgres psql

CREATE DATABASE myldb_dev;
CREATE USER myllogin_dev WITH ENCRYPTED PASSWORD '111';

ALTER ROLE myllogin_dev SET client_encoding TO 'utf8';
ALTER ROLE myllogin_dev SET default_transaction_isolation TO 'read committed';
ALTER ROLE myllogin_dev SET timezone TO 'UTC';

GRANT ALL PRIVILEGES ON DATABASE myldb_dev TO myllogin_dev;

```

## On Development
sudo -u postgres psql -c "create role myldb_dev login SUPERUSER  password '111'"

Edit `/etc/postgresql/13/main/pg_hba.conf`, (link: https://www.postgresql.org/docs/12/auth-pg-hba-conf.html)
```
host    myldb_dev        myldb_dev          172.17.0.1/2         md5
host    myldb_dev        template1          172.17.0.1/2         md5
```

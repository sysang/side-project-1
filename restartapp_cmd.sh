#! /bin/bash

supervisorctl -c supervisor.conf restart gunicorn

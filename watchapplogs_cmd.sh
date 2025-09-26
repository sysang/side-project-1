#! /bin/bash

supervisorctl -c supervisor.conf tail -f gunicorn

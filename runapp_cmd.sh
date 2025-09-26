#! /bin/bash

gunicorn -b 'unix:///tmp/myl/gunicorn.sock' -t 720 --reload mylapi.wsgi:application

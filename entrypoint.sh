#!/bin/bash
echo "Making migrations..."
python manage.py makemigrations

echo "Running migrations..."
python manage.py migrate

echo "Collecting static files..."
python manage.py collectstatic --noinput

echo "Starting Gunicorn..."
gunicorn resort_manager.wsgi:application --bind 127.0.0.1:8000 --workers 3 &

echo "Starting Nginx..."
nginx -g "daemon off;"

$env:DB_ENGINE="postgres"
$env:POSTGRES_DB="prova_backend"
$env:POSTGRES_USER="prova"
$env:POSTGRES_PASSWORD="prova123"
$env:POSTGRES_HOST="localhost"
$env:POSTGRES_PORT="5432"

py manage.py migrate
py manage.py runserver
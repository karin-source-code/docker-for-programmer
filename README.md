# Docker demo: a small web application

This project demonstrates a Python web app using services run with Docker: PostgreSQL for storage, Mailpit to catch email, and an OpenTelemetry Collector to display logs.

## Develop locally (Python on your machine)

Start the supporting services in Docker:

```bash
docker compose up -d database mail telemetry
```

Create a virtual environment and install the app dependencies. In Git Bash on Windows:

```bash
python -m venv .venv
source .venv/Scripts/activate
pip install -r app/requirements.txt
python -m flask --app app.app run --debug --host 127.0.0.1 --port 8000
```

The app connects to the Docker services through their published localhost ports. Open:

- Web app: <http://localhost:8000>
- Mailpit inbox: <http://localhost:8025>
- PostgreSQL: `localhost:5432` (default database/user/password: `demo`)
- OpenTelemetry receiver: `localhost:4318`

Submit a message. It is saved in PostgreSQL, sent to Mailpit, and logged by the collector. Stop the app with `Ctrl+C`; stop the Docker services with `docker compose down`.

## Run the app in Docker instead

The optional Compose profile runs all four containers. The app source is mounted into the container and Flask reloads when you edit `app/app.py`.

```bash
docker compose --profile containerized-app up --build
```

## Project layout

```text
app/          Flask application image and source
database/     PostgreSQL image and initialization SQL
mail/         Mailpit image
telemetry/    OpenTelemetry Collector image and config
compose.yaml  Runs the services together
```

Run `docker compose down -v` to also delete the demo database volume. The default credentials are for local demonstration only.

# Docker demo: a small web application

This project demonstrates a Python web app using services run with Docker: PostgreSQL for storage, Mailpit to catch email, and an OpenTelemetry Collector that forwards logs to the Aspire Dashboard.

## Develop locally (Python on your machine)

Start the supporting services in Docker:

```bash
docker compose up -d database pgadmin mail telemetry
```

For a new developer, install the Python dependencies and start the Docker support services:

```bash
bash install.sh
```

Then start Flask locally:

```bash
bash run.sh
```

The app connects to the Docker services through their published localhost ports. Open:

- Web app: <http://localhost:8000>
- Mailpit inbox: <http://localhost:8025>
- pgAdmin: <http://localhost:8080> (login: `demo@example.com` / `demo`; register a server with host `database`, database `demo`, username `demo`, and password `demo`)
- Telemetry dashboard: <http://localhost:18888> (local demo access; no login)
- PostgreSQL: `localhost:5432` (default database/user/password: `demo`)
- OpenTelemetry receiver: `localhost:4318` (HTTP) or `localhost:4317` (gRPC)

Submit a message. It is saved in PostgreSQL, sent to Mailpit, and logged by the collector. View the log in the Aspire Dashboard's **Structured logs** page. Stop the app with `Ctrl+C`; stop the Docker services with `docker compose down`.

## Develop in the VS Code Dev Container

Install the Dev Containers extension in Windows VS Code from a Windows terminal (not the WSL terminal):

```bash
code --install-extension ms-vscode-remote.remote-containers
```

Open this folder in VS Code and choose **Dev Containers: Reopen in Container**. The container installs the Python dependencies and starts PostgreSQL, Mailpit, and the telemetry collector. In the integrated terminal, run:

```bash
bash run.sh
```

The app, Mailpit, and telemetry dashboard ports are forwarded automatically.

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
compose.yaml  Runs the services, including pgAdmin and Aspire Dashboard
```

Run `docker compose down -v` to also delete the demo database volume. The default credentials are for local demonstration only.

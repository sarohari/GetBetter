# HitchStep application

The Flask application package is in [`hitchstep/`](./hitchstep/). Design,
requirements, task documents, and deployment instructions are under
[`docs/`](../docs/).

## Interface styling

The server-rendered screens share the arcade-inspired dark theme defined in
[`base.css`](./hitchstep/static/css/base.css). It uses local CSS and system
fonts only. The visual treatment does not add game mechanics or change habit
tracking behavior; progress language remains neutral and supportive.

## Local setup

Use Python 3.12.x, create a virtual environment, then install the
development requirements from the repository root:

```sh
python -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/pytest
.venv/bin/ruff check src tests
```

The default development database is `instance/hitchstep.sqlite3`. Apply the
schema and provision an account:

```sh
.venv/bin/flask --app hitchstep:create_app db upgrade
.venv/bin/flask --app hitchstep:create_app create-user
```

Run locally with:

```sh
.venv/bin/flask --app hitchstep:create_app run
```

See [deployment instructions](../docs/deployment.md) before configuring a
production WSGI host.

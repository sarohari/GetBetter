# Deployment and operations

## Runtime and dependencies

The application targets Python 3.12.x and a conventional Flask WSGI host.
The checked-in `requirements.txt` pins the resolved runtime packages used for
development verification in this workspace (Python 3.14.6). This does not
confirm compatibility with the target Python 3.12.x runtime or a hosting
provider. Before deployment, verify that the selected host supports the
target Python runtime and these package versions; update and re-pin the
dependency set if the host requires different compatible versions.
Do not install the development dependencies in production.

## Persistent database

Use one SQLite database outside the source checkout and public/static files.
The production default is:

```text
/home/<pythonanywhere-username>/data/hitchstep.sqlite3
```

Create the `data` directory under the hosting account before first launch.
Set `DATABASE_PATH` outside source control to override the default. Keep the
database directory restricted to the hosting account. SQLite foreign-key
enforcement is enabled by the application.

## Required configuration

Set these values in the host's WSGI/environment configuration:

- `APP_ENV=production`
- `SECRET_KEY` to a strong, unique secret held outside the repository
- `DATABASE_PATH` if not using the default path
- `APP_TIMEZONE` to a valid IANA timezone; the default is `UTC`

Production startup fails when `SECRET_KEY` is absent or the database
directory does not exist. Production session cookies are Secure, HttpOnly,
and SameSite=Lax. The permanent session lifetime is capped at seven days.
Serve the application over HTTPS.

## WSGI and schema setup

Configure the host to load the `app` object from the repository's `wsgi.py`.
Do not run Flask's development server in production. Install the production
dependencies, then run migrations from the application environment:

```sh
flask --app hitchstep:create_app db upgrade
```

The application does not create or migrate production tables on startup.
Apply migrations before starting a release that depends on a changed schema.

## Account provisioning

An authorized operator with access to the application environment provisions
accounts from the host shell:

```sh
flask --app hitchstep:create_app create-user
```

The command prompts for username and password without echoing the password.
It rejects passwords shorter than 12 characters and duplicate normalized
usernames. Communicate initial credentials securely outside the application.
There is no public registration route.

## Host limitations

Before launch, verify the selected host plan's currently supported Python
versions, WSGI behavior, persistent storage, and SQLite suitability. Provider
plan capabilities and limits may change. The MVP does not provide database
backup or restore.

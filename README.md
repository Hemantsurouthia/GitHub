# 3-Tier Python Web Application

A Flask UI, REST API, and Microsoft SQL Server database example.

## Requirements

- Python 3.10+
- Microsoft SQL Server or SQL Server Express
- Microsoft ODBC Driver 18 for SQL Server

On macOS:

```bash
brew install microsoft/mssql-release/msodbcsql18
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Configure SQL Server

Copy `.env.example` to `.env` and set the server, database, and credentials. This app does not load `.env` automatically; export variables in your shell or use a tool such as `python-dotenv`.

Windows authentication example:

```bash
export MSSQL_SERVER='localhost'
export MSSQL_DATABASE='appdb'
export MSSQL_TRUSTED_CONNECTION='yes'
```

SQL authentication example:

```bash
export MSSQL_SERVER='localhost'
export MSSQL_DATABASE='appdb'
export MSSQL_USERNAME='sa'
export MSSQL_PASSWORD='YourStrongPassword'
export MSSQL_TRUSTED_CONNECTION='no'
```

Alternatively set one complete connection string:

```bash
export MSSQL_CONNECTION_STRING='DRIVER={ODBC Driver 18 for SQL Server};SERVER=localhost;DATABASE=appdb;UID=sa;PWD=YourStrongPassword;Encrypt=yes;TrustServerCertificate=yes;'
```

If SQL Server is remote and uses a trusted certificate, remove `TrustServerCertificate=yes` from `db.py` or use `MSSQL_CONNECTION_STRING`.

Run `schema.sql` in SQL Server Management Studio or Azure Data Studio to create the database and table. The application will also try to create the table automatically.

## Run

```bash
python app.py
```

Open http://localhost:5000. If macOS or another application uses port 5000, start it instead with `PORT=5050 python app.py` and open http://localhost:5050.

## API

- `POST /api/submissions` — JSON body `{"name":"Ada","message":"Hello"}`
- `GET /api/submissions` — returns stored submissions

## Azure SQL with Microsoft Entra authentication

Sign in to Azure CLI and configure these environment variables:

```bash
eval "$(~/homebrew/bin/brew shellenv)"
az login
export MSSQL_SERVER='test09122026.database.windows.net'
export MSSQL_DATABASE='free-sql-db-9571673'
export MSSQL_ENTRA='1'
export DYLD_LIBRARY_PATH="$HOME/homebrew/lib:${DYLD_LIBRARY_PATH:-}"
```

Then start the app:

```bash
source .venv/bin/activate
PORT=5052 python app.py
```

The application obtains an Azure SQL access token from the active Azure CLI login. Use `az logout` to remove that local login.

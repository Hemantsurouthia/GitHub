import os
import struct
import subprocess
from datetime import datetime

try:
    import pyodbc
except (ImportError, OSError):
    pyodbc = None


def get_connection():
    if pyodbc is None:
        raise RuntimeError("The Microsoft ODBC driver libraries are not installed or cannot be loaded.")

    server = os.getenv("MSSQL_SERVER", "localhost")
    database = os.getenv("MSSQL_DATABASE", "appdb")
    connection_string = os.getenv("MSSQL_CONNECTION_STRING")

    if os.getenv("MSSQL_ENTRA") == "1":
        if not connection_string:
            connection_string = (
                f"DRIVER={{ODBC Driver 18 for SQL Server}};"
                f"SERVER={server};DATABASE={database};Encrypt=yes;TrustServerCertificate=no;Connection Timeout=60;"
            )
        az_cli = os.path.expanduser("~/homebrew/bin/az")
        if not os.path.exists(az_cli):
            az_cli = "az"
        result = subprocess.run(
            [az_cli, "account", "get-access-token", "--resource", "https://database.windows.net", "--query", "accessToken", "-o", "tsv"],
            capture_output=True,
            text=True,
            check=True,
        )
        token = result.stdout.strip().encode("utf-16-le")
        attrs_before = {1256: struct.pack("<I", len(token)) + token}
        return pyodbc.connect(connection_string, attrs_before=attrs_before)

    if not connection_string:
        trusted = os.getenv("MSSQL_TRUSTED_CONNECTION", "yes")
        connection_string = (
            f"DRIVER={{ODBC Driver 18 for SQL Server}};"
            f"SERVER={server};DATABASE={database};"
            f"Trusted_Connection={trusted};Encrypt=yes;TrustServerCertificate=yes;"
        )
        username = os.getenv("MSSQL_USERNAME")
        password = os.getenv("MSSQL_PASSWORD")
        if username and password:
            connection_string = (
                f"DRIVER={{ODBC Driver 18 for SQL Server}};"
                f"SERVER={server};DATABASE={database};"
                f"UID={username};PWD={password};Encrypt=yes;TrustServerCertificate=no;"
            )
    return pyodbc.connect(connection_string)


def init_db():
    with get_connection() as conn:
        conn.execute("""
            IF OBJECT_ID(N'dbo.Submissions', N'U') IS NULL
            BEGIN
                CREATE TABLE dbo.Submissions (
                    Id INT IDENTITY(1,1) PRIMARY KEY,
                    Name NVARCHAR(100) NOT NULL,
                    Message NVARCHAR(MAX) NOT NULL,
                    CreatedAt DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME()
                );
            END
        """)


def add_submission(name: str, message: str) -> dict:
    with get_connection() as conn:
        row = conn.execute("""
            INSERT INTO dbo.Submissions (Name, Message)
            OUTPUT INSERTED.Id, INSERTED.Name, INSERTED.Message, INSERTED.CreatedAt
            VALUES (?, ?)
        """, name, message).fetchone()
        conn.commit()
        return serialize(row)


def get_submissions() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT Id, Name, Message, CreatedAt
            FROM dbo.Submissions
            ORDER BY Id DESC
        """).fetchall()
        return [serialize(row) for row in rows]


def serialize(row) -> dict:
    created_at = row.CreatedAt
    if isinstance(created_at, datetime):
        created_at = created_at.isoformat()
    return {
        "id": row.Id,
        "name": row.Name,
        "message": row.Message,
        "createdAt": created_at,
    }

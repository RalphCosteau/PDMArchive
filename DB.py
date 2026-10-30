import os
import atexit
from typing import Any, Literal, Optional, Sequence, overload
from dotenv import load_dotenv
from sshtunnel import SSHTunnelForwarder
from psycopg_pool import ConnectionPool

load_dotenv()

# Global state
ssh_tunnel: Optional[SSHTunnelForwarder] = None
connection_pool: Optional[ConnectionPool] = None

SSH_HOSTNAME = "starbug.cs.rit.edu"
SSH_PORT = 22
SSH_USERNAME = os.getenv("YOUR_CS_USERNAME")
SSH_PASSWORD = os.getenv("YOUR_CS_PASSWORD")
DATABASE_NAME = "p320_22"
SHOW_DB_DEBUG = True

def init_db():
    global ssh_tunnel, connection_pool
    if connection_pool is not None: return
    if SHOW_DB_DEBUG: print("Setting up SSH tunnel...")

    ssh_tunnel = SSHTunnelForwarder(
        (SSH_HOSTNAME, SSH_PORT),
        ssh_username=SSH_USERNAME,
        ssh_password=SSH_PASSWORD,
        allow_agent=False,
        host_pkey_directories=[],
        remote_bind_address=("127.0.0.1", 5432),
    )
    ssh_tunnel.start()

    connection_string = (
        f"dbname={DATABASE_NAME} "
        f"user={SSH_USERNAME} "
        f"password={SSH_PASSWORD} "
        f"host=127.0.0.1 "
        f"port={ssh_tunnel.local_bind_port}"
    )

    if SHOW_DB_DEBUG: print(f"Initializing connection pool on port {ssh_tunnel.local_bind_port}...")
    
    connection_pool = ConnectionPool(
        conninfo=connection_string,
        min_size=1, # keeps one connection at all times
        max_size=5,
        timeout=10.0, # prevent DB queries from hanging
        open=True
    )

    atexit.register(close_db) # close DB on exit
    if SHOW_DB_DEBUG: print("Database connection ready!")


def close_db():
    global ssh_tunnel, connection_pool
    if connection_pool:
        if SHOW_DB_DEBUG: print("Closing connection pool...")
        connection_pool.close()
        connection_pool = None

    if ssh_tunnel:
        if SHOW_DB_DEBUG: print("Stopping SSH tunnel...")
        ssh_tunnel.stop()
        ssh_tunnel = None

@overload
def execute_query(query: str, params: Optional[Sequence[Any] | dict[str, Any]] = None, *, one: Literal[False] = False) -> list[tuple[Any, ...]]: ...

@overload
def execute_query(query: str, params: Optional[Sequence[Any] | dict[str, Any]] = None, *, one: Literal[True]) -> Optional[tuple[Any, ...]]: ...

@overload
def execute_query(query: str, params: Optional[Sequence[Any] | dict[str, Any]] = None, *, one: bool) -> Optional[tuple[Any, ...]] | list[tuple[Any, ...]]: ...

def execute_query(
    query: str, 
    params: Optional[Sequence[Any] | dict[str, Any]] = None,
    one: bool = False
) -> Optional[tuple[Any, ...]] | list[tuple[Any, ...]]:
    if connection_pool is None: raise RuntimeError("DB.init_db() was either not called or failed!!!")

    # Use a connection from the pool and put it back the moment we're done with it
    with connection_pool.connection() as conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute(query, params) # type: ignore (almighty typehint doesn't like query as a plain string)

                if cursor.description is None:
                    conn.commit()
                    return None if one else []

                if one:
                    return cursor.fetchone()

                return cursor.fetchall()
        finally:
            connection_pool.putconn(conn);

# DEV NOTE:
# adding one=True to execute_query will return just a single tuple (representing a row) or None if it couldn't find anything
# adding one=False or not including it will return a LIST OF TUPLES 

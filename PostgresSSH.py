import psycopg
import os
from sshtunnel import SSHTunnelForwarder

from dotenv import load_dotenv, dotenv_values

load_dotenv()

username = os.getenv("YOUR_CS_USERNAME")
password = os.getenv("YOUR_CS_PASSWORD")
dbName = "p320_22"


try:
    with SSHTunnelForwarder(('starbug.cs.rit.edu', 22),
                            ssh_username=username,
                            ssh_password=password,
                            remote_bind_address=('127.0.0.1', 5432)) as server:
        server.start()
        print("SSH tunnel established")
        params = {
            'dbname': dbName,
            'user': username,
            'password': password,
            'host': 'localhost',
            'port': server.local_bind_port
        }


        conn = psycopg.connect(**params)
        curs = conn.cursor()
        print("Database connection established")

        #DB work here....

        conn.close()
except:
    print("Connection failed")
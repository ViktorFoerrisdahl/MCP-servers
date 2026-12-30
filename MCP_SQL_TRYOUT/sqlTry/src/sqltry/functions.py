"""
Connects to a SQL database using mssql-python
"""

from os import getenv
from dotenv import load_dotenv
from mssql_python import connect
import json

load_dotenv()
conn = connect(getenv("SQL_CONNECTION_STRING"))


def ShowAllTables() -> str:
    SQL_QUERY = """
    SELECT TABLE_NAME 
    FROM INFORMATION_SCHEMA.TABLES 
    WHERE TABLE_TYPE = 'BASE TABLE';
    """

    cursor = conn.cursor()
    cursor.execute(SQL_QUERY)

    result = cursor.fetchall()

    result_list = []

    for r in result:
        result_list.append(r[0])
    
    return json.dumps(result_list)

# def lagerbeholdningPaaVarer(text:str) -> list[dict]:
#     SQL_QUERY = """
#     SELECT 
#     """

if __name__ == "__main__":
    print(ShowAllTables())

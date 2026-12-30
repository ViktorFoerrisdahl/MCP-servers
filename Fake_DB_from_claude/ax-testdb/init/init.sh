#!/bin/bash
set -euo pipefail
run() { /opt/mssql-tools18/bin/sqlcmd -C -I -b -S ax-sql -U sa -P "$MSSQL_SA_PASSWORD" "$@"; }

done_flag=$(run -h -1 -W -Q "SET NOCOUNT ON; SELECT CASE WHEN OBJECT_ID('master.dbo.AX_SEED_DONE') IS NULL THEN 'NO' ELSE 'YES' END")
if [[ "$done_flag" == *YES* ]]; then
  echo "Databasen findes allerede. Intet at goere."
  exit 0
fi

echo "1/3 Opretter tabeller"
run -i /init/01_schema.sql
echo "2/3 Indlaeser data (kan tage et par minutter)"
run -i /init/02_data.sql > /dev/null
echo "3/3 Opretter login mcp_reader"
pw=${MCP_READER_PASSWORD//\'/\'\'}
run -Q "CREATE LOGIN mcp_reader WITH PASSWORD = N'$pw', DEFAULT_DATABASE = MicrosoftDynamicsAX"
run -i /init/03_access.sql
run -Q "CREATE TABLE master.dbo.AX_SEED_DONE (DONE int)"
echo "FAERDIG: MicrosoftDynamicsAX er klar"

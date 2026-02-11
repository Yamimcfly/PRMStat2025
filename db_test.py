import json
from sqlalchemy import create_engine, text

# Load database config
with open('db_config.json', 'r') as f:
    config = json.load(f)

# Build connection string
conn_str = f"postgresql://{config['user']}:{config['password']}@{config['host']}:{config['port']}/{config['database']}"

# Create SQLAlchemy engine
engine = create_engine(conn_str)

# Test connection
try:
    with engine.connect() as conn:
        result = conn.execute(text('SELECT 1'))
        print('Datenbank-Verbindung erfolgreich:', result.scalar())
except Exception as e:
    print('Fehler beim Verbinden:', e)

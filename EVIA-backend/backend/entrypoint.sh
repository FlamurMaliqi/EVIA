#!/bin/sh

# Exit immediately if a command exits with a non-zero status.
set -e

echo "ENTRYPOINT: Script started."

# Run database migrations
echo "ENTRYPOINT: Running alembic upgrade head..."
alembic upgrade head
echo "ENTRYPOINT: Alembic command finished."

# Execute the server startup script
echo "ENTRYPOINT: Executing run_server.py..."
exec python run_server.py

echo "ENTRYPOINT: This line should not be reached if exec succeeds."

# This line won't be reached if exec works
# echo "Entrypoint script finished." 
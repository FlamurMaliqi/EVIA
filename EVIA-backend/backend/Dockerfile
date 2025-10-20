FROM python:3.12

# Set the working directory
WORKDIR /app

# Copy requirements first to leverage Docker cache
COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

# Copy the rest of the backend application code
COPY . .

# Copy the entrypoint script (relative to the build context, which will be 'backend')
COPY entrypoint.sh .

# Make it executable
RUN chmod +x /app/entrypoint.sh

ENV PYTHONUNBUFFERED=1

# Set the entrypoint
ENTRYPOINT ["/app/entrypoint.sh"]

# Original ENTRYPOINT (replaced)
# ENTRYPOINT ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "80", "--log-level", "debug"]

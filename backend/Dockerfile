FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Create data and uploads directories
RUN mkdir -p data uploads

# Expose port
EXPOSE 3301

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "3301"]

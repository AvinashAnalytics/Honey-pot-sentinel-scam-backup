# Use the official Python 3.10 Slim image (Lightweight & Fast)
FROM python:3.10-slim

# Set the working directory inside the container
WORKDIR /app

# Copy the requirements file first to leverage Docker caching
COPY requirements.txt .

# Install dependencies without storing cache (saves space)
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY main.py .

# Create a non-root user (REQUIRED by Hugging Face for security)
RUN useradd -m -u 1000 user
USER user

# Set home environment variables for the new user
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH

# Expose port 7860 (REQUIRED by Hugging Face Spaces - NOT 8000)
EXPOSE 7860

# Command to run the API using Uvicorn on the correct port
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "7860"]
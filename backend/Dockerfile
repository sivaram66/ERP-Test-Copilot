# 1. Start with a lightweight Python 3.12 environment
FROM python:3.12-slim

# 2. Set the working directory inside the container
WORKDIR /app

# 3. Copy the requirements file and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copy your entire application into the container
COPY . .

# 5. Open port 8000 so the outside world can talk to the API
EXPOSE 8000

# 6. The command to start the server when the container turns on
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
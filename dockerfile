FROM python:3.11-slim

WORKDIR /app

# Copy requirements trước để tận dụng cache
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Command để chạy ứng dụng
CMD ["python", "main.py"]
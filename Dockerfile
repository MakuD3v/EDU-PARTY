# 1. Base Image: Start from an official Python image
FROM python:3.11-slim

# 2. Set Environment Variables
ENV PYTHONUNBUFFERED=1

# 3. Set Working Directory
WORKDIR /app

# 4. Copy Requirements
COPY requirements.txt .

# 5. Install Dependencies 
RUN pip install --no-cache-dir -r requirements.txt

# 6. Copy Application Code
COPY . .

# 7. Expose Port 
EXPOSE 8000

# 8. Command to Run: Render executes this 
CMD ["gunicorn", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "app.main:app", "--bind", "0.0.0.0:8000"]
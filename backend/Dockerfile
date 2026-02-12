FROM python:3.11

WORKDIR /app

RUN apt-get update && apt-get install -y libgl1
RUN apt-get update && apt-get install -y tesseract-ocr
RUN apt-get update && apt-get install -y jq
RUN apt-get update && apt-get install -y libjq-dev
RUN apt-get update && apt-get install -y build-essential
RUN apt-get update && apt-get install -y curl

RUN pip install --upgrade pip wheel

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8001

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8001"]
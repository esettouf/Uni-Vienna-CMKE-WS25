FROM python:3.11

WORKDIR /app

RUN pip install --upgrade pip

COPY frontend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY frontend/ .

# expose Gradio port
EXPOSE 7860

CMD ["python", "chatbot.py"]

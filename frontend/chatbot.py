import gradio as gr
import requests

BACKEND_URL = "http://backend:8001"


def chat_with_backend(message, history):
    """Calling backend API for RAG answer"""

    try:
        # LLM antwort von backend API
        response = requests.post(
            f"{BACKEND_URL}/chat",
            json={"query": message, "history": history},
            timeout=3000.
        )

        try:
            response.raise_for_status()
        except requests.HTTPError as http_err:
            return f"Backend error: {response.status_code} {response.text}"

        # JSON data 
        try:
            data = response.json()
            if isinstance(data, dict) and "answer" in data:
                return data["answer"]        
            # Extract OpenAI-style Antwort
            if isinstance(data, dict):
                return data.get("choices", [{}])[0].get("message", {}).get("content", str(data))
            return str(data) # json nicht dict --> return str
        except Exception:
            return response.text
    except Exception as e:
        return f"Error: {str(e)}"


if __name__ == "__main__":
    """Starting Gradio server with interactive chatbot"""

    gr.ChatInterface(
        fn=chat_with_backend,
        chatbot=gr.Chatbot(height=500),
        textbox=gr.Textbox(placeholder="Stellen Sie mir eine Frage", container=False, scale=7),
        title="Smart Bicycle City Vienna",
        description="Stellen Sie mir eine Frage zur Fahrradinfrastruktur in Wien",
        cache_examples=True,
    ).launch(server_port=7860, server_name="0.0.0.0", theme="ocean")
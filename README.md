# PDF Summarizer & Chat

A PDF viewer with integrated AI chat that lets you ask questions and have conversations about your documents using a local Ollama model.

## Prerequisites
- Python 3.8+
- Ollama installed and running locally (see https://ollama.com)

## Installation

```bash
pip install -r requirements.txt
```

## Usage

1. **Download & Run Ollama**
   - Install Ollama from https://ollama.com
   - Pull a model:
   ```bash
   ollama pull <model-name>
   # Examples: ollama pull llama2, ollama pull mistral, ollama pull deepseek-coder
   ```
   - Ensure Ollama is running (default: http://127.0.0.1:11434)

2. **Run the App**
   ```bash
   python main.py
   ```

3. **Configure & Chat**
   - Open a PDF using the "Open" button
   - Set the Ollama Host (default: http://127.0.0.1:11434)
   - Set the Model name (must match one you've pulled)
   - Type a question or message in the chat input and press "Send" (or Enter)
   - The agent will respond based on the PDF content
   - Continue the multi-turn conversation naturally
   - Click "Clear Chat" to reset the conversation

## Features

- **PDF Viewing**: Navigate pages, zoom in/out, keyboard shortcuts
- **Multi-turn Chat**: Have natural conversations with the agent about your PDF
- **Context-Aware**: The agent remembers previous messages in the conversation
- **Local Only**: All processing happens on your machine with your local Ollama model

## Controls

### PDF Navigation
- Open: Load a PDF file
- Prev/Next: Navigate pages
- Zoom +/-: Change zoom level
- Left/Right arrow keys: Previous/next page

### Chat
- Send: Submit your message (or press Enter)
- Clear Chat: Reset conversation and start fresh

## Troubleshooting

- **Connection Error**: Make sure Ollama is running at the configured host
- **No Response**: Check that the model name is correct and has been pulled
- **Slow Responses**: Larger PDFs or slower models will take longer; consider using smaller documents or faster models

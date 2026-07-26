# Vee Chatbot

> Warning: This project is intended for macOS. The provided build steps create a macOS app bundle and use Finder-style opening commands, so it is not designed to build or run as-is on Windows or Linux.

This project creates a simple desktop app that lets you talk with an AI on your local system.

The app uses `tkinter` for the user interface and sends conversation data to a local LLM API at `http://localhost:11434/api/chat`.

## What it does

- Opens a graphical chat window.
- Sends your messages to the AI backend.
- Displays the AI response in the chat.
- Saves conversation history locally in an encrypted, compressed file.
- Loads the history again when the app starts.

## Roleplay behavior

The AI behaves like a character defined by the system prompt in `chatbot.py`.
That means the app can roleplay any persona depending on how the prompt is written.

In this project, the current system prompt describes Vee as an English-speaking AI with a strong personality.
If you want the AI to play a different character, update the `SYSTEM_PROMPT` text in `chatbot.py`.

## Requirements

Install the Python dependencies before running:

```bash
pip install -r requirements.txt
```

## Local AI backend (Ollama)

This app expects a local LLM service at `http://localhost:11434/api/chat`.
The easiest way to provide that is with an Ollama instance running a local model.

### Install Ollama

On macOS, you can install Ollama with Homebrew:

```bash
brew install ollama
```

Alternatively, download and install Ollama from https://ollama.com.

### Pull a model

In this project, `qwen3:14b` is used as an example, but you can use any compatible open-source model:

```bash
ollama pull qwen3:14b
```

Other examples include models like `llama2`, `mistral`, or any model available in Ollama.

### Run the model locally

Start the local Ollama server:

```bash
ollama serve
```

Then run the app in another terminal:

```bash
python3 chatbot.py
```

To test the model manually in a separate terminal, you can run:

```bash
ollama run qwen3:14b
```
## Build a standalone app

This project includes a `Makefile` to build a macOS app bundle with PyInstaller.

First create and activate a virtual environment and install the build dependencies, then run:

```bash
make build
```

The generated app bundle will appear in `dist/chatbot.app` and the build artifacts will be in `build/`.
## How to use it

1. Start the app with `python3 chatbot.py`.
2. Type your message into the text input box at the bottom.
3. Press `Enter` or click the send button (`▶`) to submit your message.
4. The AI will respond in the chat window above.
5. Your conversation history is saved automatically and loaded the next time you open the app.

## Notes

- The app expects a local LLM service at `http://localhost:11434/api/chat`.
- The prompt and personality are controlled by `SYSTEM_PROMPT` in the source file.
- The history file is stored in `~/.vee/history.bin` and the encryption key in `~/.vee/secret.key`.
- You can use other open-source models with Ollama, or adapt the code to use an internet-based API with your own API key.
  In that case, you would need to change the request endpoint and add the appropriate authentication headers.

## Files

- `chatbot.py` — main application code
- `requirements.txt` — runtime dependencies
- `.gitignore` — ignores build artifacts and temporary files

## Customization

To change the character you chat with, edit the `SYSTEM_PROMPT` section in `chatbot.py` and restart the app.

## Disclaimer

I do not own the images used in this project. If you are the author of any of these images and would like to have them removed, feel free to contact me 
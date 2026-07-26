.PHONY: build clean open

build: clean
	@if [ ! -d venv ]; then python3 -m venv venv; fi
	. venv/bin/activate && python -m pip install --upgrade pip && pip install -r requirements.txt pyinstaller && pyinstaller --windowed --noconsole --icon=icon.icns chatbot.py

open:
	@if [ -d dist ]; then open dist; else echo "No build directory found. Run 'make build' first."; fi

clean:
	rm -rf dist build chatbot.spec
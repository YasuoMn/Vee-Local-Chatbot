.PHONY: build clean

build: clean
	. venv/bin/activate && pyinstaller --windowed --noconsole --icon=icon.icns chatbot.py

clean:
	rm -rf dist build chatbot.spec
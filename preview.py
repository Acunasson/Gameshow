"""Build a portable, offline preview from the same UI as the real game."""
import json
from pathlib import Path

ROOT = Path(__file__).parent

def preview():
    def read(name):
        return (ROOT / name).read_text(encoding="utf-8")
    questions = json.dumps(json.loads(read("questions.json"))).replace("<", r"\u003c")
    script = f"window.sampleQuestions = {questions};\n" + read("demo.js") + "\n" + read("app.js")
    return (read("index.html")
            .replace('<link rel="stylesheet" href="style.css">', '<style>'+read("style.css")+'</style>')
            .replace('<script src="app.js"></script>', '<script>'+script+'</script>'))

if __name__ == "__main__":
    (ROOT / "Tolvslaget.html").write_text(preview(), encoding="utf-8")

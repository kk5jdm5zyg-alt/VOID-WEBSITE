
import os
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API_KEY = os.environ.get("OPENAI_API_KEY")

if not API_KEY:
    raise SystemExit("Missing OPENAI_API_KEY secret")

title = os.environ.get("ISSUE_TITLE", "VOID website task")
task = os.environ.get("ISSUE_BODY", "")

if not task.strip():
    raise SystemExit("No task description provided")

existing = {}
for path in ROOT.rglob("*"):
    if (path.is_file()
        and path.suffix in [".html", ".css", ".js"]
        and not any(x in path.parts for x in [".git", ".github", "scripts"])):
        existing[str(path.relative_to(ROOT))] = path.read_text(
            encoding="utf-8"
        )[:12000]

system = """
You are VOID BUILDER, the website developer for the VOID universe.
Create professional, responsive, cinematic dark websites.
Use English text, HTML, CSS and vanilla JavaScript.
Keep the mysterious character's face hidden.
Return ONLY valid JSON:
{"files":[{"path":"index.html","content":"complete file"}]}
Return complete file contents.
Never modify workflows, scripts, secrets or configuration.
Only create HTML, CSS and JS files.
Preserve existing website features where possible.
"""

payload = {
    "model": "gpt-4.1-mini",
    "messages": [
        {"role": "system", "content": system},
        {"role": "user", "content":
            "Task: " + title + "\n" + task +
            "\nExisting website files:\n" + json.dumps(existing)}
    ],
    "response_format": {"type": "json_object"}
}

request = urllib.request.Request(
    "https://api.openai.com/v1/chat/completions",
    data=json.dumps(payload).encode(),
    headers={
        "Authorization": "Bearer " + API_KEY,
        "Content-Type": "application/json"
    }
)

with urllib.request.urlopen(request, timeout=120) as response:
    result = json.loads(response.read())

files = json.loads(
    result["choices"][0]["message"]["content"]
)["files"]

allowed = {".html", ".css", ".js"}

for item in files:
    path = Path(item["path"])

    if (path.is_absolute() or ".." in path.parts
        or path.suffix not in allowed
        or path.parts[0] in [".github", "scripts", ".git"]):
        raise SystemExit("Unsafe file rejected")

    destination = (ROOT / path).resolve()
    destination.relative_to(ROOT.resolve())
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(item["content"], encoding="utf-8")
    print("VOID BUILDER updated:", path)

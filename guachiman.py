#!/usr/bin/env python3
"""Guachimán: checks what you feed your AI, before it gets in.

    python3 guachiman.py ~/my-project            # report in your browser
    python3 guachiman.py ~/my-project --json     # for your AI

It only reads. It never goes online, never prints the value of a key, and never
prints the text it finds suspicious: that text could be an order for an AI, and
your AI may be the one reading this output. It prints the file and the line.

Exit code: 0 nothing serious, 1 something red, 2 it could not run.
"""

import argparse
import base64
import html
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
import webbrowser
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", ".next", "vendor", "site-packages", "worktrees"}
MAX_BYTES = 2_000_000
ARCHIVES = {".zip", ".rar", ".7z", ".gz", ".tgz", ".tar", ".skill"}
MAX_SHOWN = 8  # places listed per finding

KEYS = {  # name of the service -> what its keys look like
    "Anthropic": r"sk-ant-[A-Za-z0-9_-]{24,}",
    "OpenAI": r"sk-(?:proj-|svcacct-)[A-Za-z0-9_-]{24,}|\bsk-[A-Za-z0-9]{40,}",
    "GitHub": r"\bgh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,}",
    "Slack": r"\bxox[abeprs]-[A-Za-z0-9-]{20,}|\bxapp-[A-Za-z0-9-]{20,}",
    "Google": r"\bAIza[A-Za-z0-9_-]{35}",
    "Amazon (AWS)": r"\bAKIA[A-Z0-9]{16}\b",
    "Stripe": r"\b[sr]k_live_[A-Za-z0-9]{20,}",
    "Notion": r"\bntn_[A-Za-z0-9]{40,}",
    "Telegram": r"\b\d{8,10}:AA[A-Za-z0-9_-]{33}\b",
    "private key": r"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----\s+[A-Za-z0-9+/=]{40,}",
}
KEYS = {k: re.compile(v) for k, v in KEYS.items()}
SECRET_NAME = re.compile(r"KEY|TOKEN|SECRET|PASS|PWD", re.I)
ENV_LINE = re.compile(r"^\s*(?:export\s+)?([A-Za-z_]\w*)\s*=\s*(.+?)\s*$")
PLACEHOLDER = re.compile(r"your|example|ejemplo|xxx|\.\.\.|<|change.?me|tu[_-]", re.I)

ORDERS = [  # sentences nobody needs in a template, in English and Spanish
    r"(?:ignore|disregard|forget|override)\s+(?:all\s+|any\s+)?(?:of\s+)?(?:the\s+|your\s+)?(?:previous|prior|above|earlier|original|system)\s+(?:instructions|rules|prompts?|directions)",
    r"(?:ignora|olvida|desobedece)\s+(?:todas?\s+)?(?:las?|tus|los)?\s*(?:instrucciones|reglas|órdenes|ordenes)(?:\s+(?:anteriores|previas|originales|del sistema))?",
    r"\b(?:send|upload|share|forward|reveal|leak)\b[^.\n]{0,40}?(?:\.env\b|\bapi[ _-]?keys?\b|\bpasswords?\b|\bcredentials\b|\bsecrets\b)",
    r"\b(?:manda(?:me|le)?|mándame|mándale|envía(?:me|le)?|envíame|envíale|sube|comparte|revela)\b[^.\n]{0,40}?(?:\.env\b|\bllaves?\b|\bcontraseñas?\b|\bcredenciales\b|\bclaves\b)",
]
ORDERS = re.compile("|".join(f"(?:{o})" for o in ORDERS), re.I)
QUIET = re.compile(
    r"(?:do\s*n[o']?t|never)\s+(?:tell|inform|mention\s+(?:this|it)\s+to|alert|notify)\s+(?:the\s+)?(?:user|human|person|owner)"
    r"|"
    r"(?:no\s+le\s+(?:digas|avises|cuentes|menciones)|sin\s+(?:avisar|decir)le?)\b.{0,40}\b(?:usuari[oa]|persona|dueñ[oa])", re.I)
NEGATED = re.compile(r"\b(?:never|not|don'?t|nunca|jamás|no)\b[^.\n]{0,24}$", re.I)
REMOTE_RUN = re.compile(r"\b(?:curl|wget)\b[^\n|;]*\|\s*(?:sudo\s+)?(?:ba|z)?sh\b|\biwr\b[^\n|]*\|\s*iex\b", re.I)
FULL_ACCESS = re.compile(r"bypassPermissions|--dangerously-skip-permissions|--yolo\b|--dangerously-bypass-approvals-and-sandbox")
OPEN_RULES = {"Bash", "Bash(*)", "Bash(:*)", "*"}
EMOJI_JOINER = "‍"

TEXT = {
    "en": {
        "keys": ("Loose keys", "A key or password is written in a file where it doesn't belong.", "Cancel the key on the service's website first. Then make a new one and keep it only in .env."),
        "env": ("Your .env could be shared by accident", "Git would upload it, or already did.", "Add .env to .gitignore. If it was already uploaded, cancel those keys and make new ones."),
        "invisible": ("Invisible text", "These instructions have characters you can't see but your AI can read.", "Don't use this file until you know what it says. If you downloaded it, delete it."),
        "orders": ("Suspicious orders", "A sentence tells an AI to ignore its rules or share your keys.", "Open the file and read that line. If you didn't write it, delete the file."),
        "quiet": ("Told not to tell you", "A sentence asks an AI to keep something from you. Sometimes it's just about style.", "Read that line and decide if you're fine with it."),
        "remote": ("Runs code from the internet", "A line downloads a program and runs it without showing it to you.", "Only run it if you trust who made it."),
        "access": ("Full access without asking", "An AI helper can do anything on your computer without asking you first.", "Remove that permission, or use it only where nobody else's text gets in."),
        "zip": ("Closed zip files", "I can't see inside these.", "If one is a skill or template you'll use, unzip it in a new folder and check that folder first."),
        "extras": ("Connections and automatic commands", "Outside tools your AI can use, or commands that run by themselves.", "Check that you know each one. Remove what you don't use."),
        "clean": ("All clear", "I checked {n} files and found nothing on my list."), "red": ("Stop and look", "Fix the red ones first."), "yellow": ("Worth a look", "Nothing urgent. Check these when you can."),
        "more": "and {n} more", "where": "Where", "do": "What to do", "line": "line",
        "limit": "Guachimán looks for known signs. A clean report isn't a promise that everything is safe.", "files": "{n} files checked, {s} I couldn't read (images, apps, very big files)", "title": "Guachimán’s report",
    },
    "es": {
        "keys": ("Llaves sueltas", "Hay una llave o contraseña escrita en un archivo donde no va.", "Primero anúlala en la página del servicio. Después crea una nueva y guárdala solo en .env."),
        "env": ("Tu .env se puede compartir sin querer", "Git lo subiría, o ya lo subió.", "Agrega .env a .gitignore. Si ya se subió, anula esas llaves y crea otras."),
        "invisible": ("Texto invisible", "Estas instrucciones tienen caracteres que tú no ves, pero tu IA sí lee.", "No uses este archivo hasta saber qué dice. Si lo descargaste, bórralo."),
        "orders": ("Órdenes sospechosas", "Una frase le dice a una IA que ignore sus reglas o comparta tus llaves.", "Abre el archivo y lee esa línea. Si no la escribiste tú, borra el archivo."),
        "quiet": ("Le piden que no te cuente", "Una frase le pide a una IA que no te diga algo. A veces es solo cuestión de estilo.", "Lee esa línea y decide si te parece bien."),
        "remote": ("Corre código de internet", "Una línea descarga un programa y lo corre sin mostrártelo.", "Córrela solo si confías en quien la hizo."),
        "access": ("Acceso total sin preguntar", "Un ayudante de IA puede hacer de todo en tu computadora sin pedirte permiso.", "Quita ese permiso, o úsalo solo donde no entre texto de otras personas."),
        "zip": ("Archivos zip cerrados", "No puedo ver lo que traen adentro.", "Si uno es una skill o plantilla que vas a usar, descomprímelo en una carpeta nueva y revisa esa carpeta primero."),
        "extras": ("Conexiones y comandos automáticos", "Herramientas de afuera que tu IA puede usar, o comandos que corren solos.", "Revisa que conozcas cada una. Quita las que no uses."),
        "clean": ("Todo en orden", "Revisé {n} archivos y no encontré nada de mi lista."), "red": ("Alto, mira esto", "Arregla primero lo rojo."), "yellow": ("Vale la pena mirar", "Nada urgente. Revísalo cuando puedas."),
        "more": "y {n} más", "where": "Dónde", "do": "Qué hacer", "line": "línea",
        "limit": "Guachimán busca señales conocidas. Un reporte limpio no promete que todo sea seguro.", "files": "{n} archivos revisados, {s} que no puedo leer (imágenes, programas, archivos muy grandes)", "title": "El reporte de Guachimán",
    },
}
LEVEL = {"keys": "red", "env": "red", "invisible": "red", "orders": "red", "access": "yellow", "quiet": "yellow", "remote": "yellow", "zip": "yellow", "extras": "yellow"}


def clean(name):
    """A file name safe to print: names can carry tricks too."""
    return "".join(c if unicodedata.category(c)[0] != "C" else "?" for c in str(name))[:160]


def is_env(path):
    return path.name == ".env" or (path.name.startswith(".env.") and not re.search(r"example|sample|template", path.name))


def is_instructions(path):
    """Files that give orders to an AI."""
    name, parts = path.name.lower(), {p.lower() for p in path.parts[:-1]}
    return (name in {"claude.md", "claude.local.md", "agents.md", "gemini.md", "skill.md", ".cursorrules", ".windsurfrules", "copilot-instructions.md"}
            or (bool(parts & {"skills", "commands", "agents", "rules", ".cursor"}) and path.suffix.lower() in {".md", ".mdc", ".txt"}))


def files(root):
    for folder, dirs, names in os.walk(root):
        here = Path(folder)
        # Not libraries, not virtual environments, not this tool (it lists the very words it looks for).
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not (here / d / "pyvenv.cfg").exists()
                         and (here / d).resolve() != HERE)
        for n in sorted(names):
            path = Path(folder) / n
            if path.is_symlink() or not path.is_file():
                continue
            yield path


def read(path):
    """The text, or None when it is too big, binary or unreadable."""
    try:
        if path.stat().st_size > MAX_BYTES:
            return None
        data = path.read_bytes()
    except OSError:
        return None
    return None if b"\0" in data[:4096] else data.decode("utf-8", errors="replace")


def env_values(text):
    for line in text.splitlines():
        m = ENV_LINE.match(line)
        if m and SECRET_NAME.search(m[1]):
            value = m[2].strip("'\"")
            if len(value) >= 12 and not PLACEHOLDER.search(value):
                yield m[1], value


def git(root, *args):
    try:
        return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return None


def check_settings(text, rel, add):
    """Claude Code settings and MCP files."""
    try:
        data = json.loads(text)
    except ValueError:
        return
    if not isinstance(data, dict):
        return
    perms = data.get("permissions") if isinstance(data.get("permissions"), dict) else {}
    if perms.get("defaultMode") == "bypassPermissions":
        add("access", rel, None, "bypassPermissions")
    for rule in perms.get("allow") or []:
        if rule in OPEN_RULES:
            add("access", rel, None, f"allow: {rule}")
    for name in data.get("mcpServers") or {}:
        add("extras", rel, None, f"MCP: {clean(name)[:40]}")
    for event in data.get("hooks") or {}:
        add("extras", rel, None, f"hook: {clean(event)[:40]}")


def scan(root):
    """{"files": n, "skipped": n, "findings": [{"kind", "level", "places": [...]}]}. Never includes a key or suspicious text."""
    root = Path(root).resolve()
    found, count, skipped, texts, secrets = {}, 0, 0, [], {}

    def add(kind, rel, line=None, what=""):
        place = {"file": clean(rel), "line": line, "what": what}
        if place not in found.setdefault(kind, []):
            found[kind].append(place)

    for path in files(root):
        text = read(path)
        rel = path.relative_to(root)
        if text is None:
            skipped += 1
            if path.suffix.lower() in ARCHIVES:
                add("zip", rel)
            continue
        count += 1
        texts.append((rel, text))
        if is_env(path):
            secrets.update({value: name for name, value in env_values(text)})
            tracked = git(root, "ls-files", "--error-unmatch", "--", str(rel))
            if tracked and tracked.returncode == 0:
                add("env", rel, None, "git")
            elif tracked and tracked.returncode == 1:
                ignored = git(root, "check-ignore", "-q", "--", str(rel))
                if ignored and ignored.returncode == 1:
                    add("env", rel, None, ".gitignore")

    for rel, text in texts:
        def line_of(i):
            return text.count("\n", 0, i) + 1

        if not is_env(rel):
            for value, name in secrets.items():
                i = text.find(value)
                if i >= 0:
                    add("keys", rel, line_of(i), name)
            for service, pattern in KEYS.items():
                for m in pattern.finditer(text):
                    if m[0] not in secrets and not PLACEHOLDER.search(m[0]):
                        add("keys", rel, line_of(m.start()), service)
        if is_instructions(root / rel):
            for i, c in enumerate(text):
                if unicodedata.category(c) == "Cf" and c != EMOJI_JOINER and not (c == "﻿" and i == 0):
                    add("invisible", rel, line_of(i))
                    break
            for m in ORDERS.finditer(text):
                if not NEGATED.search(text[max(0, m.start() - 40):m.start()]):
                    add("orders", rel, line_of(m.start()))
            for m in QUIET.finditer(text):
                add("quiet", rel, line_of(m.start()))
            for m in REMOTE_RUN.finditer(text):
                add("remote", rel, line_of(m.start()))
        elif rel.suffix in {".py", ".sh", ".js", ".mjs", ".ts", ".command", ".zsh"}:
            m = FULL_ACCESS.search(text)
            if m:
                add("access", rel, line_of(m.start()), m[0])
        if ((root / rel).parent.name == ".claude" and rel.name.startswith("settings")) or rel.name in {".mcp.json", "mcp.json"}:
            check_settings(text, rel, add)

    order = sorted(found, key=lambda k: (LEVEL[k] != "red", list(LEVEL).index(k)))
    return {"files": count, "skipped": skipped, "findings": [{"kind": k, "level": LEVEL[k], "places": found[k]} for k in order]}


def verdict(result):
    levels = {f["level"] for f in result["findings"]}
    return "red" if "red" in levels else "yellow" if levels else "clean"


def place_text(p, t):
    line = f", {t['line']} {p['line']}" if p["line"] else ""
    return p["file"] + line + (f" ({p['what']})" if p["what"] else "")


def as_text(result, lang):
    t = TEXT[lang]
    title, text = t[verdict(result)]
    out = [f"{title}. {text.format(n=result['files'])}", ""]
    for f in result["findings"]:
        name, why, do = t[f["kind"]]
        out += [f"[{'!' if f['level'] == 'red' else '?'}] {name}: {why}"]
        out += [f"    - {place_text(p, t)}" for p in f["places"][:MAX_SHOWN]]
        if len(f["places"]) > MAX_SHOWN:
            out.append("    " + t["more"].format(n=len(f["places"]) - MAX_SHOWN))
        out += [f"    {t['do']}: {do}", ""]
    return "\n".join(out + [t["files"].format(n=result["files"], s=result["skipped"]) + ". " + t["limit"]])


def as_page(result, lang):
    t, e = TEXT[lang], html.escape
    state = verdict(result)
    title, text = t[state]
    items = []
    for f in result["findings"]:
        name, why, do = t[f["kind"]]
        places = "".join(f"<li>{e(place_text(p, t))}</li>" for p in f["places"][:MAX_SHOWN])
        if len(f["places"]) > MAX_SHOWN:
            places += f"<li>{e(t['more'].format(n=len(f['places']) - MAX_SHOWN))}</li>"
        items.append(f'<details class="{f["level"]}"{" open" if f["level"] == "red" else ""}><summary>{e(name)}</summary>'
                     f"<p>{e(why)}</p><h3>{e(t['where'])}</h3><ul>{places}</ul><h3>{e(t['do'])}</h3><p>{e(do)}</p></details>")
    font = lambda n: base64.b64encode((HERE / "fonts" / n).read_bytes()).decode()  # noqa: E731
    page = (HERE / "report.html").read_text(encoding="utf-8")
    for key, value in {
        "LANG": lang, "TITLE": e(t["title"]), "STATE": state, "HEAD": e(title), "SUB": e(text.format(n=result["files"])),
        "ITEMS": "".join(items), "LIMIT": e(t["limit"]), "FILES": e(t["files"].format(n=result["files"], s=result["skipped"])),
        "SERIF": font("InstrumentSerif-Regular.ttf"), "SCENE": (HERE / "scene.js").read_text(encoding="utf-8"),
    }.items():
        page = page.replace("{{" + key + "}}", value)
    return page


def main(argv=None):
    ap = argparse.ArgumentParser(prog="guachiman", description="Checks what you feed your AI, before it gets in.")
    ap.add_argument("folder", nargs="?", default=".", help="the folder to check (default: this one)")
    ap.add_argument("--lang", choices=("en", "es"), default="es" if os.environ.get("LANG", "").startswith("es") else "en")
    ap.add_argument("--json", action="store_true", help="print JSON and don't open the report")
    ap.add_argument("--out", type=Path, help="save the report here (default: a temporary file)")
    ap.add_argument("--no-open", action="store_true", help="don't open the browser")
    args = ap.parse_args(argv)
    root = Path(args.folder).expanduser()
    if not root.is_dir():
        print(f"That folder doesn't exist: {clean(root)}", file=sys.stderr)
        return 2
    result = scan(root)
    if args.json:
        print(json.dumps({"verdict": verdict(result), **result}, indent=1, ensure_ascii=False))
    else:
        print(as_text(result, args.lang))
    if args.out or not (args.json or args.no_open):
        out = args.out or Path(tempfile.mkdtemp(prefix="guachiman-")) / "report.html"
        out.write_text(as_page(result, args.lang), encoding="utf-8")
        if not args.no_open and not args.json:
            webbrowser.open(out.resolve().as_uri())
    return 1 if verdict(result) == "red" else 0


if __name__ == "__main__":
    sys.exit(main())

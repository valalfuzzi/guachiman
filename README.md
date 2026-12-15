[Español](README.es.md) · **English**

![Guachimán, the guard for your AI](assets/banner-en.png)

# Guachimán

Checks what you feed your AI, before it gets in. Free, for people who use Claude and don't code.

![A heart with glasses and a guard cap checks files with a flashlight: the good one gets through and the one with a hidden red line is sent back](assets/demo.gif)

*A **guachimán** is the guard at the gate, in Venezuela and other Latin American countries. The word comes from "watchman".*

## The problem it solves

You download a free skill or template and give it to Claude. Claude reads all of it, including what you can't see: invisible text, or a note that says "ignore your rules". And sometimes the problem is your own: a password you left in a file you're about to share.

Guachimán looks for those things and tells you, in plain words, what it found, where it is and what to do.

## What it looks for

- **Loose keys.** Passwords and API keys in files where they don't belong.
- **Hidden orders.** Invisible text, or sentences that tell an AI to ignore its rules or share your keys.
- **Too many permissions.** AI helpers that can do anything on your computer without asking you.

## How to install it

You need Claude Code and Python 3.9 or newer.

1. Copy this, paste it in Claude Code and press Enter:

   ```
   Install this skill for me: git clone https://github.com/valalfuzzi/guachiman ~/.claude/skills/guachiman
   ```

2. Open a new chat in your project and say: *"Use guachiman to check this folder"*.

**You'll know it worked when** Claude tells you how many files it checked and what it found.

Downloaded something? Before you use it, say: *"Use guachiman to check the folder I just downloaded"*.

## See it in action

![The report: "Stop and look", with invisible text and suspicious orders in red, and where each one is](assets/report-en.png)

*A real report on a made-up bakery with four tricks inside. It's in the `example` folder, so you can try it too.*

## Safe because

- It only reads. It doesn't change or delete anything in the folder it checks.
- It never goes online.
- It never shows a key. It tells you the file and the line.

If you use it through Claude, Claude does read the report (file names, lines and the names of the keys), just as if you wrote it in the chat.

**What it can't do:** it looks for known signs, so a new trick can get past it, and sometimes it warns you about something harmless. A clean report isn't a promise that everything is safe.

<details>
<summary>Technical background</summary>

- **Without an AI:** `python3 guachiman.py ~/my-project` opens the report in your browser. `--json` prints it, `--lang es` is Spanish, `--out report.html` saves it.
- **Stack:** one Python file, standard library only. No dependencies and no network calls. Tested on macOS with Python 3.9 and 3.14; not yet on Windows or Linux.
- **Keys:** the known shapes of ten kinds (Anthropic, OpenAI, GitHub, Slack, Google, AWS, Stripe, Notion, Telegram and private keys), plus any secret in your `.env` that is repeated in another file.
- **Instruction files:** `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `SKILL.md`, Cursor, Windsurf and Copilot rules, and text files inside skills, commands, agents and rules folders. Orders are matched in English and Spanish.
- **Why it doesn't quote what it finds:** that text may be an order for an AI, and your AI could be the one reading the output.
- **Skipped:** libraries, virtual environments, files over 2 MB, and Guachimán itself. It can't open zip files, but it tells you when there is one. It doesn't search git history.
- **Exit codes:** 0 nothing serious, 1 something red, 2 it couldn't run.
- **The scene** is drawn by code in `scene.js`. Fonts: Instrument Serif and Press Start 2P, SIL Open Font License (in `fonts/`).
- **Tests:** `python3 -m unittest discover -s tests`

</details>

## Questions and next steps

- What's next: more languages for the hidden orders, and testing on Windows. If it warned you about something harmless, open an issue, but don't paste your keys in it.
- Shared as is: if something breaks, open an issue and I'll look at it when I can.
- Not official. Not made by Anthropic or related to it.
- MIT license.

## More tools like this

I publish free tools like this one in my newsletter, [Val en Nerd Heart](https://valatnerdheart.substack.com) (in Spanish). When you're done, Claude asks once whether you'd like to subscribe. If you say no, it won't ask again.

## Who made it

Me, [Valeria Alfuzzi](https://www.valeriaalfuzzi.com), a Notion consultant and AI systems architect at [Nerd Heart](https://nerdheart.net). If you want something like this for your business, or have an idea to make it better, email me at [team@nerdheart.net](mailto:team@nerdheart.net).

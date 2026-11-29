---
title: Discord StoryBot & AI Companion
emoji: 🤖
colorFrom: blue
colorTo: purple
sdk: gradio
sdk_version: 6.32.0
app_file: app.py
pinned: false
---

# Discord StoryBot & AI Companion

A modular, multi-purpose Discord bot featuring interactive choose-your-own-adventure storytelling, conversational AI powered by Hugging Face (Llama 3.2 3B), and mental wellness support, backed by persistent SQLite storage and a clean Facade Pattern architecture.

---

## What is StoryBot?

StoryBot is an interactive companion designed for Discord servers. It combines interactive storytelling with intelligent chat assistance and wellness support:

* **Interactive Story Adventures**: Procedurally generates story scenarios (random locations, mystery items, events) with branching choices via `!story` and `!choose`.
* **Conversational AI Companion**: Powered by **Llama 3.2 3B Instruct** via Hugging Face for fast, intelligent conversations and coding assistance via `!chat`.
* **Mental Wellness Support**: Provides practical grounding reminders and supportive tips for members facing stress, school, or fatigue via `!support`.
* **Persistent Memory (SQLite)**: Saves active stories and user state to disk (`bot.db`) so progress is never lost on restart, accessible via `!status`.
* **Clean Facade Architecture**: Completely decouples Discord command presentation from database queries, file I/O, and AI inference.

---

## Commands Reference

| Command | Arguments | Description | Example |
| :--- | :--- | :--- | :--- |
| `!hello` | *None* | Checks if the bot is online (alias: `!greet`). | `!hello` |
| `!story` | *None* | Generates and saves a new active adventure story for you. | `!story` |
| `!choose` | `<left\|right>` | Navigates your active story branch based on your choice. | `!choose left` |
| `!randomstory` | *None* | Generates a quick, transient one-shot story without saving state. | `!randomstory` |
| `!status` | *None* | Queries SQLite to display your currently saved story progress. | `!status` |
| `!chat` | `<message>` | Talks to the Hugging Face AI assistant. | `!chat Tell me a fun fact about Python.` |
| `!support` | `<message>` | Provides wellness suggestions for stress, school, or sadness. | `!support I have a lot of school work` |
| `!commands_help` | *None* | Displays a list of all available commands. | `!commands_help` |

---

## Architecture & Design (Facade Pattern)

The codebase follows the **Facade Pattern** to achieve clean separation of concerns and maintain the **Single Responsibility Principle (SRP)**:

```mermaid
flowchart TD
    subgraph Presentation ["Presentation Layer"]
        B["bot.py\n(!story, !choose, !status, main)"]
        H["huggingfacebot.py\n(!chat)"]
    end

    subgraph FacadeLayer ["Facade Layer (modules.py)"]
        SF["StoryBotFacade\n(Direct SQLite, JSON files, Story Logic)"]
        AF["AIFacade\n(Direct Gradio Client -> Llama 3.2 3B Space)"]
    end

    subgraph Storage ["Data & External Services"]
        DB[("SQLite: bot.db")]
        JSON[("data/stories.json")]
        HF["Hugging Face Space (Llama 3.2 3B)"]
    end

    B -->|Calls| SF
    H -->|Calls| AF
    SF -->|Manages| DB
    SF -->|Reads| JSON
    AF -->|Streams| HF
```

* **[`bot.py`](bot.py)**: The single application entry point (`main()`). Contains only Discord event listeners and command registrations. Zero SQL or file I/O code.
* **[`modules.py`](modules.py)**: The subsystem coordinator. Encapsulates SQLite database operations, JSON loading, and Hugging Face client calls behind `facade` and `ai_facade`.
* **[`huggingfacebot.py`](huggingfacebot.py)**: Modular command extension that binds the AI `!chat` command directly to the shared bot instance.

---

## Core Concepts Explained

### 1. What is a Discord Bot Token?
A bot token acts as the bot's password. It authenticates your Python script with Discord's WebSocket Gateway so your bot can receive messages, trigger events, and post responses.
> **Security Note**: Never commit your token to GitHub. Store it exclusively inside `.env`, which is ignored by `.gitignore`.

### 2. What is `ctx` (Context)?
In `discord.py`, every command handler receives a `ctx` object as its first argument:
```python
@bot.command()
async def hello(ctx):
    await ctx.send("Hello!")
```
`ctx` stands for **Context**. It contains metadata about the triggering message, including:
* `ctx.author`: The Discord user who ran the command.
* `ctx.guild`: The server where the command was issued.
* `ctx.channel`: The text channel where the command was typed.
* `ctx.send()`: Method to send a reply back to that channel.

### 3. Command Prefixes: `!` vs `$`
In `commands.Bot(command_prefix='!')`, the prefix designates what character triggers the bot:
* `!` is standard across Discord bots and rarely starts everyday sentences.
* `$` can cause accidental triggers when users discuss currency (e.g., `$50`).

### 4. Privileged Gateway Intents (Message Content Intent)
Discord requires explicit permission for bots to read message text:
```python
intents = discord.Intents.default()
intents.message_content = True
```
Without enabling **Message Content Intent** in the [Discord Developer Portal](https://discord.com/developers/applications), the bot will not see command arguments.

### 5. Why SQLite for State Persistence?
Without a database, storing user progress in Python dictionaries (`user_stories = {}`) makes the bot **stateless**: restarting the bot completely wipes all users' story progress.
By utilizing **SQLite** (`bot.db`), each user's location, item, and current event are persisted to disk automatically.

### 6. Crash Prevention with Error Handlers
If a user runs `!choose` without an argument, `discord.py` raises `MissingRequiredArgument`. Instead of crashing the process, StoryBot catches it gracefully:
```python
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("You're missing something. Try `!help` to see how the command works.")
```

---

## Setup & Installation Guide

### Prerequisites
* **Python 3.10+** installed on your system.
* A Discord account and a personal server where you have administrative access.
* A free [Hugging Face](https://huggingface.co/) account (for the AI chat feature).

---

### Step 1: Create a Discord Bot in Developer Portal
1. Navigate to the [Discord Developer Portal](https://discord.com/developers/applications).
2. Click **New Application** and give it a name (e.g., `StoryBot`).
3. In the left sidebar, click **Bot**:
   * Click **Reset Token** and copy your **Bot Token**.
   * Scroll down to **Privileged Gateway Intents** and enable **Message Content Intent**. Click **Save Changes**.
4. In the left sidebar, click **OAuth2** -> **OAuth2 URL Generator**:
   * Under **Scopes**, select `bot`.
   * Under **Bot Permissions**, select:
     * `Send Messages`
     * `Read Message History`
     * `View Channels`
   * Copy the generated URL at the bottom, paste it into your browser, and authorize the bot into your Discord server.

---

### Step 2: Get a Free Hugging Face Token
1. Go to [Hugging Face Settings -> Access Tokens](https://huggingface.co/settings/tokens).
2. Click **Create new token** (Role: `read`), name it, and copy the token.

---

### Step 3: Clone & Setup Local Environment

1. Clone or download the repository:
   ```bash
   cd DiscordStoryBot
   ```

2. Create and activate a Python virtual environment:
   * **Windows (PowerShell)**:
     ```powershell
     python -m venv .venv
     .venv\Scripts\Activate.ps1
     ```
   * **macOS / Linux**:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

---

### Step 4: Configure Environment Variables

Create a file named `.env` in the root directory:
```env
DISCORD_BOT_TOKEN=your_discord_bot_token_here
HUGGING_FACE_TOKEN=your_hugging_face_token_here
```

---

### Step 5: Start the Bot

Run the bot with a single command:
```bash
python bot.py
```

When connected, your terminal will display:
```
Logged in as StoryBot#1234
Connected servers: 1
Registered Commands: ['help', 'story', 'choose', 'hello', 'randomstory', 'support', 'status', 'test', 'chat', 'commands_help']
```

Head over to your Discord server and type `!hello` or `!story`!

---

## Project Structure

```
DiscordStoryBot/
├── .env                         # Secrets & tokens (Ignored by Git)
├── .gitignore                   # Git ignore rules for secrets, DB, and cache
├── bot.db                       # SQLite database for persistent user stories
├── bot.py                       # Main application entry point & Discord command presentation
├── huggingfacebot.py            # AI Chat command extension
├── modules.py                   # Facades (StoryBotFacade, AIFacade) & subsystem logic
├── requirements.txt             # Lightweight, direct project dependencies
├── README.md                    # Project documentation
└── data/
    ├── stories.json             # Seed template pools (locations, items, events)
    └── user_stories.json        # In-memory session reference
```

---

## References & Acknowledgments

* [FreeCodeCamp: How to Build a Basic Discord Bot with Python](https://www.freecodecamp.org/news/how-to-build-a-basic-discord-bot-with-python/)
* [discord.py Documentation](https://discordpy.readthedocs.io/en/stable/)
* [Hugging Face Space: Llama-3.2-3B-Instruct](https://huggingface.co/spaces/huggingface-projects/llama-3.2-3B-Instruct)
* [SQLite Python Standard Library Documentation](https://docs.python.org/3/library/sqlite3.html)

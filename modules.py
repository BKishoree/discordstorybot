# ==============================================================================
# MODULE: modules.py
# Description: Direct Facades that encapsulate SQLite database operations,
#              JSON file handling, story generation, and Hugging Face AI.
# Pattern: Lean Facade Pattern (No redundant pass-through layers)
# ==============================================================================

import os
import json
import random
import sqlite3
from pathlib import Path
from typing import Optional

import discord
from discord.ext import commands
from dotenv import load_dotenv
from gradio_client import Client


# ------------------------------------------------------------------------------
# Configuration & Paths
# ------------------------------------------------------------------------------
ROOT_FOLDER = Path(__file__).resolve().parent
DATA_PATH = ROOT_FOLDER / "data" / "stories.json"
USER_DATA_PATH = ROOT_FOLDER / "data" / "user_stories.json"
DB_PATH = ROOT_FOLDER / "bot.db"

load_dotenv(dotenv_path=ROOT_FOLDER / ".env")

TOKEN = os.getenv("DISCORD_BOT_TOKEN")
HF_TOKEN = os.getenv("HUGGING_FACE_TOKEN")

# ------------------------------------------------------------------------------
# Response Knowledge Bases
# ------------------------------------------------------------------------------
CHAT_RESPONSES = {
    "hello": [
        "Hey! What's up?",
        "Hello! How's your day going?",
        "Hi! What are you working on?"
    ],
    "python": [
        "Python is a great language for beginners because its syntax is pretty readable.",
        "If you're learning Python, try building something instead of only watching tutorials."
    ],
    "discord": [
        "Discord bots are a fun way to practice Python because you get instant feedback.",
        "Once you understand commands and events, you can build some surprisingly complex bots."
    ]
}

SUPPORT_RESPONSES = {
    "stress": [
        "That sounds like a lot to handle. Try breaking the situation into one small task at a time.",
        "When everything feels overwhelming, it can help to pause and focus on what needs attention right now."
    ],
    "school": [
        "School can pile up quickly. Consider choosing one assignment to work on first instead of trying to solve everything at once.",
        "If school stress is getting difficult to manage, talking with a trusted person can make things feel less like something you have to handle alone."
    ],
    "sad": [
        "I'm sorry you're having a difficult moment. Taking a short break, doing something calming, or talking with someone you trust may help.",
        "You don't have to solve everything immediately. Give yourself some time and consider reaching out to someone you trust."
    ]
}


# ------------------------------------------------------------------------------
# Facade 1: StoryBotFacade
# Directly manages DB, JSON files, story state, and responses without pass-through classes.
# ------------------------------------------------------------------------------
class StoryBotFacade:
    def __init__(self):
        # Database initialization (check_same_thread=False allows background thread access)
        self.db = sqlite3.connect(str(DB_PATH), check_same_thread=False)
        self.cursor = self.db.cursor()
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_stories (
                user_id INTEGER PRIMARY KEY, 
                location TEXT, 
                item TEXT, 
                event TEXT
            )
        """)
        self.db.commit()

        # Load stories JSON
        with DATA_PATH.open("r", encoding="utf-8") as f:
            self.stories = json.load(f)
        with USER_DATA_PATH.open("r", encoding="utf-8") as f:
            self.user_stories = json.load(f)

    def seed_user(self, user_id: int):
        self.cursor.execute(
            """
            INSERT OR IGNORE INTO user_stories (user_id, location, item, event)
            VALUES (?, ?, ?, ?)
            """,
            (user_id, "an abandoned castle", "a mysterious key", "a locked door")
        )
        self.db.commit()

    def _format_story(self, location: str, item: str, event: str) -> str:
        return (
            f"You wake up in {location}.\n\n"
            f"Next to you is {item}.\n\n"
            f"{event}\n\n"
            "What do you do?"
        )

    def get_random_story(self) -> str:
        loc = random.choice(self.stories['story_locations'])
        item = random.choice(self.stories['story_items'])
        ev = random.choice(self.stories['story_events'])
        return self._format_story(loc, item, ev)

    def start_user_story(self, user_id: int) -> str:
        loc = random.choice(self.stories['story_locations'])
        item = random.choice(self.stories['story_items'])
        ev = random.choice(self.stories['story_events'])
        self.user_stories[user_id] = {"location": loc, "item": item, "event": ev}
        return self._format_story(loc, item, ev)

    def has_active_story(self, user_id: int) -> bool:
        return user_id in self.user_stories

    def choose_path(self, user_id: int, choice: str) -> str:
        choice = choice.lower()
        if choice == "left":
            return (
                "You head left and discover a room filled with old maps. "
                "One of them has your name written on it."
            )
        elif choice == "right":
            return (
                "You head right and find a staircase leading toward "
                "a strange blue light."
            )
        return "Try choosing `left` or `right`."

    def get_user_status(self, user_id: int) -> str:
        self.cursor.execute(
            "SELECT location, item, event FROM user_stories WHERE user_id = ?",
            (user_id,)
        )
        story = self.cursor.fetchone()
        if story:
            return f"You're currently in {story[0]}. You have {story[1]}, and you're facing {story[2]}."
        return "You don't have a saved story yet. Start one with `!story`!"

    def get_chat_response(self, message: str) -> str:
        text = message.lower()
        for keyword, responses in CHAT_RESPONSES.items():
            if keyword in text:
                return random.choice(responses)
        return (
            "I'm still learning how to respond to that. "
            "Try talking to me about Python or Discord!"
        )

    def get_support_response(self, message: str) -> str:
        text = message.lower()
        for keyword, responses in SUPPORT_RESPONSES.items():
            if keyword in text:
                return (
                    f"{random.choice(responses)}\n\n"
                    "I'm a bot, not a therapist or medical professional. "
                    "If you need personal support, consider talking with someone you trust."
                )
        return (
            "It sounds like something is bothering you. "
            "I can offer general wellness suggestions, but I'm not a therapist. "
            "If you need personal support, consider reaching out to someone you trust."
        )

    def run(self, bot_instance):
        if not TOKEN:
            raise RuntimeError("DISCORD_BOT_TOKEN is not set.")
        bot_instance.run(TOKEN)


# ------------------------------------------------------------------------------
# Facade 2: AIFacade
# Directly manages Hugging Face Space Client for lightweight AI chat.
# ------------------------------------------------------------------------------
class AIFacade:
    def __init__(self, space_id: str = "huggingface-projects/llama-3.2-3B-Instruct"):
        self.space_id = space_id
        self._client = None

    @property
    def client(self):
        if self._client is None:
            if not HF_TOKEN:
                raise RuntimeError("HUGGING_FACE_TOKEN is not set.")
            self._client = Client(self.space_id, token=HF_TOKEN)
        return self._client

    def generate(self, message: str) -> str:
        try:
            prompt = (
                f"System: You are a friendly Discord bot. Keep responses helpful, concise, and conversational.\n"
                f"User: {message}\n"
                f"Assistant:"
            )
            result = self.client.predict(
                message=prompt,
                max_new_tokens=250,
                temperature=0.7,
                api_name="/generate"
            )
            return str(result).strip()
        except Exception as error:
            return f"AI Error: {error}"

    def run(self, bot_instance):
        if not TOKEN:
            raise RuntimeError("DISCORD_BOT_TOKEN is not set.")
        bot_instance.run(TOKEN)


# ------------------------------------------------------------------------------
# Bot Instances
# ------------------------------------------------------------------------------
def _create_bot():
    intents = discord.Intents.default()
    intents.message_content = True
    return commands.Bot(command_prefix='!', intents=intents)

facade = StoryBotFacade()
ai_facade = AIFacade("huggingface-projects/llama-3.2-3B-Instruct")
bot = _create_bot()

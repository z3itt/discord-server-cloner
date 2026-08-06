# 🔄 Discord Server Copy Bot

A powerful utility to clone and migrate entire Discord server chat histories, including categories, channels, messages, and media. 

## 📖 Overview

The **Discord Server Copy Bot** simplifies the process of backing up and migrating servers. It consists of a two-step process:
1. **Auto Exporter:** A script that automatically downloads `DiscordChatExporter`, takes a user token and a source server ID, and exports all channels and media into a structured JSON archive.
2. **Importer Bot:** A Discord bot that reads the exported archive and recreates the server structure (categories and channels) in a new destination server. It offers a "Webhook Mode" to perfectly mimic original message authors (avatars and names) or a "Fast Mode" for quicker, simpler imports.

## ✨ Features

- **Automated Exporting:** Automatically fetches the required DiscordChatExporter CLI and handles the export process.
- **Full Data Preservation:** Retains channel structures, text content, attachments, and user identities.
- **Webhook Integration:** Uses Discord webhooks to clone user profiles (Name + Avatar) for seamless visual continuity.
- **Rate Limit Handling:** Built-in sleep timers and retry logic to avoid hitting Discord's strict rate limits during massive imports.
- **Skip Functionality:** Allows skipping problematic or massive channels on the fly during the import process.

## 🛠️ Commands & Usage

The importer bot responds to the following commands in the target server:

| Command | Description |
|---|---|
| `!basla <folder_path>` | Starts the import process in **Webhook Mode** using the JSON files at the specified path. |
| `!basla <folder_path> normal` | Starts the import process in **Fast Mode** (ignores webhooks, posts as the bot itself). |
| `!atla` | Skips the current channel being imported and moves to the next one. |

## 🚀 Installation & Setup

1. **Clone the repository and navigate to the project directory:**
   ```bash
   cd "discord server copy bot"
   ```

2. **Install the dependencies:**
   *(Ensure you have Python installed)*
   ```bash
   pip install -r requirements.txt
   ```
   *(If `requirements.txt` is missing, manually install `discord.py` and `python-dotenv`)*

3. **Configure Environment Variables:**
   Create or edit the `.env` file in the root directory:
   ```env
   BOT_TOKEN=your_target_discord_bot_token
   TARGET_GUILD_ID=your_target_server_id
   ```

4. **Step 1: Export Data (Source Server)**
   Run the exporter script to back up the target server. You will be prompted for a User Token and the Source Server ID.
   ```bash
   python auto_exporter.py
   ```
   *Note: Using a user token is against Discord's Terms of Service. Use at your own risk, preferably with an alternate account.*

5. **Step 2: Import Data (Target Server)**
   Run the bot script to prepare for the import.
   ```bash
   python importer_bot.py
   ```
   Once the bot is online, go to your new Discord server and use the `!basla` command as instructed in the console.

---
Developed by z3itt

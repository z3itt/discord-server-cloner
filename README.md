# Discord Server Cloner

Two-step toolkit to export a Discord server's channels and messages, then recreate the layout and history on a new server. Export uses DiscordChatExporter; import supports webhook mode or fast mode.

| | |
|---|---|
| **Language** | Python |
| **Components** | `auto_exporter.py`, `importer_bot.py` |

## Highlights

- Automated DiscordChatExporter setup and export
- Preserves categories, channels, messages, attachments, and author identity
- Webhook mode clones display names and avatars
- Fast mode posts as the bot for quicker imports
- Rate-limit aware retries and per-channel skip support

## Getting started

```bash
git clone https://github.com/z3itt/discord-server-cloner.git
cd discord-server-cloner
pip install -r requirements.txt
```

Create `.env`:

```env
BOT_TOKEN=target_server_bot_token
TARGET_GUILD_ID=target_server_id
```

### Step 1: Export (source server)

```bash
python auto_exporter.py
```

You will be prompted for a user token and source guild ID.

### Step 2: Import (target server)

```bash
python importer_bot.py
```

Then in Discord:

| Command | Description |
|---------|-------------|
| `!basla <folder>` | Import with webhooks |
| `!basla <folder> normal` | Import in fast mode |
| `!atla` | Skip current channel |

## Disclaimer

Exporting with a user token may violate Discord's Terms of Service. Use at your own risk, preferably with a dedicated account.

## Contact

- **Author:** [z3itt](https://github.com/z3itt)
- **Email:** info@z3itt.com

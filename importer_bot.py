import os
import json
import asyncio
import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv('BOT_TOKEN')
TARGET_GUILD_ID = int(os.getenv('TARGET_GUILD_ID', 0))

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    print(f'-----------------------------------')
    print(f'Logged in as {bot.user}!')
    print(f'Target Server ID: {TARGET_GUILD_ID}')
    print(f'-----------------------------------')
    print('Bot is ready for import. On your new Discord server:')
    print('"!basla <json_folder_path>" command can be used to start the process.')
    print('Example: !basla C:\\Users\\tunis\\Desktop\\archive')

bot.skip_current = False

@bot.command()
async def atla(ctx):
    if ctx.guild.id != TARGET_GUILD_ID:
        return
    bot.skip_current = True
    await ctx.send("⏭️ Remaining messages in the channel are being skipped, moving to the next channel...")

@bot.command()
async def basla(ctx, *, args: str = None):
    # Komutun hedef sunucuda çalıştırıldığından emin ol
    if ctx.guild.id != TARGET_GUILD_ID:
        await ctx.send("This command can only be executed in the target server specified in the `.env` file!")
        return
        
    if not args:
        await ctx.send("Please provide a valid folder path.\nExample Usage: `!basla C:\\Users\\name\\Desktop\\archive [normal]`")
        return

    # "normal" mod parametresini kontrol et
    use_webhook = True
    folder_path = args.strip()
    if folder_path.endswith(" normal"):
        use_webhook = False
        folder_path = folder_path[:-7].strip()
        await ctx.send(f"⚡ **Fast Mode (Normal Message)** selected. Will be imported quickly without webhook limits.")
    else:
        await ctx.send(f"🎭 **Webhook Mode** selected. User profiles will be mimicked. (May run slowly due to Discord webhook limits)")

    if not os.path.isdir(folder_path):
        await ctx.send(f"The specified path is not a folder: `{folder_path}`")
        return

    await ctx.send(f"Import process starting... Folder: `{folder_path}`\n*(This process may take a long time, please do not close the bot)*")
    
    guild = ctx.guild
    # Klasördeki sadece .json dosyalarını bul
    json_files = [f for f in os.listdir(folder_path) if f.endswith('.json')]
    
    if not json_files:
        await ctx.send("No JSON files found in the specified folder.")
        return

    # Webhook modundaysak, sunucudaki tüm webhook'ları bir kerede çekerek rate limit'i önleyelim
    webhook_map = {}
    if use_webhook:
        await ctx.send("🔍 Scanning existing server webhooks...")
        try:
            all_webhooks = await guild.webhooks()
            webhook_map = {w.channel_id: w for w in all_webhooks if w.name == 'ArchiveImporter' and w.channel_id}
        except Exception as e:
            print(f"Error listing webhooks (not critical): {e}")

    for json_file in json_files:
        file_path = os.path.join(folder_path, json_file)
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except Exception as e:
            await ctx.send(f"Error reading `{json_file}`: {e}")
            continue
            
        channel_info = data.get('channel', {})
        messages = data.get('messages', [])
        
        # Eğer kategori yoksa 'Imported' adlı kategoriye atacak
        category_name = channel_info.get('category', 'Imported')
        channel_name = channel_info.get('name', 'unknown-channel')
        
        if not messages:
            print(f"Channel {channel_name} is empty, skipping.")
            continue
            
        # 1. Kategori Bul veya Oluştur
        category = discord.utils.get(guild.categories, name=category_name)
        if not category:
            category = await guild.create_category(category_name)
            
        # 2. Kanal Bul veya Oluştur
        channel = discord.utils.get(guild.text_channels, name=channel_name, category=category)
        if not channel:
            channel = await guild.create_text_channel(name=channel_name, category=category)
            
        await ctx.send(f"⏳ Importing {len(messages)} messages to channel `{channel_name}`...")
        print(f"Started channel {channel_name} ({len(messages)} messages)")
        
        # 3. Webhook Bul veya Oluştur (Webhook modundaysak)
        webhook = None
        if use_webhook:
            webhook = webhook_map.get(channel.id)
            if not webhook:
                try:
                    webhook = await channel.create_webhook(name='ArchiveImporter')
                    webhook_map[channel.id] = webhook
                    await asyncio.sleep(2.0) # Webhook oluşturma rate limitini engellemek için
                except Exception as e:
                    await ctx.send(f"⚠️ Could not create webhook (Rate limit). Waiting 10 seconds... Error: {e}")
                    await asyncio.sleep(10)
                    # Tekrar dene
                    webhook = await channel.create_webhook(name='ArchiveImporter')
                    webhook_map[channel.id] = webhook
            
        bot.skip_current = False
        for msg in messages:
            if bot.skip_current:
                bot.skip_current = False
                await ctx.send(f"⏭️ Channel `{channel_name}` skipped.")
                break
            content = msg.get('content', '')
            author = msg.get('author', {})
            author_name = author.get('name', 'Unknown User')
            author_avatar = author.get('avatarUrl', None)
            
            attachments = msg.get('attachments', [])
            discord_files = []
            
            for att in attachments:
                file_name = att.get('fileName')
                att_url = att.get('url', '')
                
                found_path = None
                
                # Eğer url alanı yerel bir klasör yoluna işaret ediyorsa (http ile başlamıyorsa)
                if att_url and not (att_url.startswith("http://") or att_url.startswith("https://")):
                    normalized_relative_path = att_url.replace("\\", "/")
                    check_path = os.path.join(folder_path, normalized_relative_path)
                    if os.path.exists(check_path):
                        found_path = check_path
                        
                # Eğer hala bulamadıysak alternatif yolları dene
                if not found_path:
                    possible_paths = [
                        os.path.join(folder_path, f"{json_file}_Files", file_name),
                        os.path.join(folder_path, file_name),
                        os.path.join(folder_path, channel_name, file_name),
                        os.path.join(folder_path, f"{channel_name}_files", file_name)
                    ]
                    for p in possible_paths:
                        if os.path.exists(p):
                            found_path = p
                            break
                            
                if found_path:
                    discord_files.append(discord.File(found_path, filename=file_name))
                else:
                    content += f"\n\n*[Attachment not found: {file_name}]*"
                    
            # avatar_url'in geçerli bir http/https linki olduğundan emin olalım (DiscordChatExporter yerel dosyaya yönlendirebiliyor)
            valid_avatar_url = None
            if author_avatar and (author_avatar.startswith("http://") or author_avatar.startswith("https://")):
                valid_avatar_url = author_avatar
                
            # 5. Mesajı Gönder
            try:
                if use_webhook and webhook:
                    if len(content) > 2000:
                        content = content[:1996] + "..." # Discord 2000 karakter limiti
                        
                    await webhook.send(
                        content=content if content else "*[Media / System Message]*",
                        username=author_name,
                        avatar_url=valid_avatar_url,
                        files=discord_files
                    )
                    # Webhook hızı
                    await asyncio.sleep(1.2)
                else:
                    # Normal bot mesajı olarak gönder
                    prefix = f"**[{author_name}]:** "
                    full_content = prefix + content if content else prefix + "*[Media]*"
                    if len(full_content) > 2000:
                        full_content = full_content[:1996] + "..."
                        
                    await channel.send(
                        content=full_content,
                        files=discord_files
                    )
                    # Normal mesaj hızı daha esnektir
                    await asyncio.sleep(0.7)
            except Exception as e:
                print(f"Error: Message could not be sent: {e}")
                # Rate limit (429) durumunda daha uzun bekleyelim
                if "429" in str(e):
                    await ctx.send("⚠️ Hit heavy rate limit, waiting 30 seconds...")
                    await asyncio.sleep(30)
                else:
                    await asyncio.sleep(5) # Standart hata beklemesi

        await ctx.send(f"✅ Import of channel `{channel_name}` finished!")

    await ctx.send("🎉 Import process of all channels successfully completed! You can shut down the bot.")

if __name__ == "__main__":
    if not BOT_TOKEN or BOT_TOKEN == "buraya_bot_tokenini_yaz":
        print("ERROR: Please set the BOT_TOKEN in the .env file!")
    else:
        bot.run(BOT_TOKEN)

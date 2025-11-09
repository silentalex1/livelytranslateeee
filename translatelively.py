import os
import discord
from discord.ext import commands
from googletrans import Translator, LANGUAGES
import asyncio
import aiohttp
import json
import logging
from dotenv import load_dotenv
from typing import Optional, Dict, Tuple, List, Union
from dataclasses import dataclass

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Constants
DEFAULT_LANGUAGE = 'en'
TRANSLATION_TIMEOUT = 15.0
REACTION_TIMEOUT = 30.0
EMBED_COLOR = 0x5865F2
ERROR_COLOR = 0xED4245
SUCCESS_COLOR = 0x57F287

class BotConfig:
    def __init__(self):
        self.token = os.getenv('DISCORD_BOT_TOKEN')
        self.prefix = os.getenv('BOT_PREFIX', '.')
        self.owner_id = int(os.getenv('OWNER_ID', '0'))

config = BotConfig()

def get_intents() -> discord.Intents:
    intents = discord.Intents.default()
    intents.message_content = True
    intents.messages = True
    intents.reactions = True
    intents.guilds = True
    return intents

class TranslationBot(commands.Bot):
    def __init__(self):
        super().__init__(
            command_prefix=config.prefix,
            intents=get_intents(),
            help_command=None,
            max_messages=1000,
            case_insensitive=True
        )
        self.translator = Translator(service_urls=[
            'translate.google.com',
            'translate.google.co.jp',
            'translate.google.co.uk'
        ])
        self.start_time = discord.utils.utcnow()
        self.commands_used = 0

    async def setup_hook(self) -> None:
        self.bg_task = self.loop.create_task(self.status_task())

    async def status_task(self) -> None:
        await self.wait_until_ready()
        while not self.is_closed():
            await self.change_presence(
                activity=discord.Activity(
                    type=discord.ActivityType.listening,
                    name=f"{config.prefix}help | {len(self.guilds)} servers"
                )
            )
            await asyncio.sleep(300)

bot = TranslationBot()

translator = Translator(service_urls=['translate.google.com', 'translate.google.co.jp'])

LANGUAGE_ALIASES = {
    'zh': 'zh-cn', 'zh-tw': 'zh-tw', 'zh-cn': 'zh-cn', 'zh-hans': 'zh-cn',
    'zh-hant': 'zh-tw', 'chinese': 'zh-cn', 'mandarin': 'zh-cn', 'cantonese': 'zh-tw',
    'simplified chinese': 'zh-cn', 'traditional chinese': 'zh-tw',
    'jp': 'ja', 'japanese': 'ja', 'kr': 'ko', 'korean': 'ko',
    'pt-br': 'pt', 'portuguese': 'pt', 'ua': 'uk', 'ukrainian': 'uk',
    'cz': 'cs', 'czech': 'cs', 'sl': 'sl', 'slovene': 'sl', 'gr': 'el', 'greek': 'el',
    'et': 'et', 'estonian': 'et', 'se': 'sv', 'swedish': 'sv', 'ph': 'tl', 'filipino': 'tl',
    'no': 'no', 'norwegian': 'no', 'fi': 'fi', 'finnish': 'fi', 'dk': 'da', 'danish': 'da',
    'bg': 'bg', 'bulgarian': 'bg', 'ro': 'ro', 'romanian': 'ro', 'hr': 'hr', 'croatian': 'hr',
    'sr': 'sr', 'serbian': 'sr', 'sk': 'sk', 'slovak': 'sk', 'si': 'sl', 'slovenian': 'sl',
    'lv': 'lv', 'latvian': 'lv', 'lt': 'lt', 'lithuanian': 'lt', 'ee': 'et', 'estonian': 'et',
    'hu': 'hu', 'hungarian': 'hu', 'pl': 'pl', 'polish': 'pl', 'tr': 'tr', 'turkish': 'tr',
    'th': 'th', 'thai': 'th', 'vi': 'vi', 'vietnamese': 'vi', 'id': 'id', 'indonesian': 'id',
    'ms': 'ms', 'malay': 'ms', 'hi': 'hi', 'hindi': 'hi', 'bn': 'bn', 'bengali': 'bn',
    'ta': 'ta', 'tamil': 'ta', 'te': 'te', 'telugu': 'te', 'mr': 'mr', 'marathi': 'mr',
    'gu': 'gu', 'gujarati': 'gu', 'kn': 'kn', 'kannada': 'kn', 'ml': 'ml', 'malayalam': 'ml',
    'pa': 'pa', 'punjabi': 'pa', 'ne': 'ne', 'nepali': 'ne', 'km': 'km', 'khmer': 'km',
    'lo': 'lo', 'lao': 'lo', 'my': 'my', 'burmese': 'my', 'ka': 'ka', 'georgian': 'ka',
    'hy': 'hy', 'armenian': 'hy', 'uz': 'uz', 'uzbek': 'uz', 'kk': 'kk', 'kazakh': 'kk',
    'mn': 'mn', 'mongolian': 'mn', 'ky': 'ky', 'kyrgyz': 'ky', 'tg': 'tg', 'tajik': 'tg',
    'tk': 'tk', 'turkmen': 'tk', 'az': 'az', 'azerbaijani': 'az', 'sw': 'sw', 'swahili': 'sw',
    'yo': 'yo', 'yoruba': 'yo', 'ig': 'ig', 'igbo': 'ig', 'ha': 'ha', 'hausa': 'ha',
    'am': 'am', 'amharic': 'am', 'zu': 'zu', 'zulu': 'zu', 'xh': 'xh', 'xhosa': 'xh',
    'st': 'st', 'sotho': 'st', 'sn': 'sn', 'shona': 'sn', 'rw': 'rw', 'kinyarwanda': 'rw',
    'ny': 'ny', 'chichewa': 'ny', 'mg': 'mg', 'malagasy': 'mg', 'so': 'so', 'somali': 'so',
    'af': 'af', 'afrikaans': 'af', 'sq': 'sq', 'albanian': 'sq', 'eu': 'eu', 'basque': 'eu',
    'be': 'be', 'belarusian': 'be', 'bs': 'bs', 'bosnian': 'bs', 'ca': 'ca', 'catalan': 'ca',
    'cy': 'cy', 'welsh': 'cy', 'eo': 'eo', 'esperanto': 'eo', 'tl': 'tl', 'filipino': 'tl',
    'fy': 'fy', 'frisian': 'fy', 'gl': 'gl', 'galician': 'gl', 'ht': 'ht', 'haitian': 'ht',
    'haw': 'haw', 'hawaiian': 'haw', 'hmn': 'hmn', 'hmong': 'hmn', 'is': 'is', 'icelandic': 'is',
    'ga': 'ga', 'irish': 'ga', 'jw': 'jw', 'javanese': 'jw', 'ku': 'ku', 'kurdish': 'ku',
    'la': 'la', 'latin': 'la', 'lb': 'lb', 'luxembourgish': 'lb', 'mk': 'mk', 'macedonian': 'mk',
    'mt': 'mt', 'maltese': 'mt', 'mi': 'mi', 'maori': 'mi', 'ps': 'ps', 'pashto': 'ps',
    'fa': 'fa', 'persian': 'fa', 'sm': 'sm', 'samoan': 'sm', 'gd': 'gd', 'scots gaelic': 'gd',
    'su': 'su', 'sundanese': 'su', 'yi': 'yi', 'yiddish': 'yi', 'ceb': 'ceb', 'cebuano': 'ceb',
    'co': 'co', 'corsican': 'co', 'haw': 'haw', 'hawaiian': 'haw', 'hmn': 'hmn', 'hmong': 'hmn',
    'ht': 'ht', 'haitian': 'ht', 'ig': 'ig', 'igbo': 'ig', 'jw': 'jw', 'javanese': 'jw',
    'kk': 'kk', 'kazakh': 'kk', 'km': 'km', 'khmer': 'km', 'ku': 'ku', 'kurdish': 'ku',
    'ky': 'ky', 'kyrgyz': 'ky', 'lo': 'lo', 'lao': 'lo', 'lb': 'lb', 'luxembourgish': 'lb',
    'mg': 'mg', 'malagasy': 'mg', 'mt': 'mt', 'maltese': 'mt', 'mi': 'mi', 'maori': 'mi',
    'mr': 'mr', 'marathi': 'mr', 'mn': 'mn', 'mongolian': 'mn', 'my': 'my', 'burmese': 'my',
    'ne': 'ne', 'nepali': 'ne', 'ny': 'ny', 'chichewa': 'ny', 'ps': 'ps', 'pashto': 'ps',
    'sd': 'sd', 'sindhi': 'sd', 'si': 'si', 'sinhala': 'si', 'sm': 'sm', 'samoan': 'sm',
    'sn': 'sn', 'shona': 'sn', 'so': 'so', 'somali': 'so', 'st': 'st', 'sotho': 'st',
    'su': 'su', 'sundanese': 'su', 'sw': 'sw', 'swahili': 'sw', 'tl': 'tl', 'filipino': 'tl',
    'tg': 'tg', 'tajik': 'tg', 'tk': 'tk', 'turkmen': 'tk', 'uz': 'uz', 'uzbek': 'uz',
    'xh': 'xh', 'xhosa': 'xh', 'yi': 'yi', 'yiddish': 'yi', 'yo': 'yo', 'yoruba': 'yo',
    'zu': 'zu', 'zulu': 'zu'
}

@bot.event
async def on_command_error(ctx: commands.Context, error: commands.CommandError) -> None:
    if isinstance(error, commands.CommandNotFound):
        return
    
    error_msg = str(error) if str(error) else "An unknown error occurred"
    embed = discord.Embed(
        title="❌ Error",
        description=f"```{error_msg}```",
        color=ERROR_COLOR
    )
    
    if isinstance(error, commands.MissingPermissions):
        embed.description = "❌ You don't have permission to use this command."
    elif isinstance(error, commands.BotMissingPermissions):
        embed.description = "❌ I don't have permission to do that."
    
    await ctx.send(embed=embed)
    logger.error(f"Command error in {ctx.command}: {error}", exc_info=error)

@bot.event
async def on_ready() -> None:
    logger.info(f"Logged in as {bot.user.name} (ID: {bot.user.id})")
    logger.info(f"Connected to {len(bot.guilds)} guilds")
    logger.info(f"Connected to {len(bot.users)} users")
    logger.info("------")

def get_language_code(lang):
    if not lang:
        return None
        
    lang = lang.lower().strip()
    
    if lang in LANGUAGE_ALIASES:
        return LANGUAGE_ALIASES[lang]
        
    for code, name in LANGUAGES.items():
        if lang == code or lang == name.lower():
            return code
            
    for code, name in LANGUAGES.items():
        if lang in name.lower() or any(word.startswith(lang) for word in name.lower().split()):
            return code
            
    return None

@bot.command(name='help')
async def help_command(ctx):
    embed = discord.Embed(
        title="🌍 Translation Bot Help",
        description="A powerful translation bot supporting 100+ languages",
        color=EMBED_COLOR
    )
    
    commands = [
        (".tr <text> to <language>", "Translate text to any language\nExample: `.tr hello to japanese`"),
        (".tr <language> <text>", "Translate to specific language\nExample: `.tr japanese こんにちは`"),
        (".tr <text>", "Auto-detect language to English\nExample: `.tr こんにちは`"),
        (".languages", "List all supported languages")
    ]
    
    for name, value in commands:
        embed.add_field(name=name, value=value, inline=False)
    
    embed.set_footer(text="Supports 100+ languages. Use language names or codes (e.g., 'spanish' or 'es')")
    await ctx.send(embed=embed)

@bot.command(name='languages')
async def list_languages(ctx):
    languages = []
    for code, name in sorted(LANGUAGES.items(), key=lambda x: x[1].lower()):
        languages.append(f"• {name.title()} (`{code}`)")
    
    chunk_size = 30
    language_chunks = [languages[i:i + chunk_size] for i in range(0, len(languages), chunk_size)]
    
    for i, chunk in enumerate(language_chunks, 1):
        embed = discord.Embed(
            title=f"🌍 Supported Languages (Page {i}/{len(language_chunks)})",
            description="\n".join(chunk),
            color=EMBED_COLOR
        )
        embed.set_footer(text=f"Total languages: {len(languages)}")
        await ctx.send(embed=embed)

@bot.command(name='tr')
async def translate(ctx, *, args=None):
    if not args:
        return await help_command(ctx)

    try:
        if ' to ' in args.lower():
            parts = args.split(' to ', 1)
            if len(parts) == 2 and parts[0] and parts[1]:
                text = parts[0].strip()
                dest_lang = parts[1].strip()
                dest = get_language_code(dest_lang)
                if not dest:
                    return await ctx.send(f"❌ Language '{dest_lang}' not found. Use `.languages` to see all supported languages.")
                src = 'auto'
        else:
            first_word = args.split(' ', 1)[0].lower()
            lang_code = get_language_code(first_word)
            
            if lang_code and len(args.split()) > 1:
                text = args.split(' ', 1)[1].strip()
                src = 'auto'
                dest = lang_code
            else:
                text = args
                src = 'auto'
                dest = 'en'

        if not text:
            return await ctx.send("❌ Please provide text to translate.")

        async with ctx.typing():
            try:
                result = await asyncio.wait_for(
                    asyncio.get_event_loop().run_in_executor(
                        None, 
                        lambda: translator.translate(text, src=src, dest=dest)
                    ),
                    timeout=TRANSLATION_TIMEOUT
                )
            except asyncio.TimeoutError:
                return await ctx.send("❌ Translation timed out. Please try again later.")
            except Exception as e:
                return await ctx.send(f"❌ Translation error: {str(e)}")
            
            src_lang = LANGUAGES.get(result.src, result.src).title()
            dest_lang = LANGUAGES.get(dest, dest).title()
            
            embed = discord.Embed(
                color=EMBED_COLOR,
                title=f"🌐 {src_lang} → {dest_lang}",
                timestamp=ctx.message.created_at
            )
            
            embed.set_author(name=f"Requested by {ctx.author.display_name}", icon_url=ctx.author.display_avatar.url)
            
            embed.add_field(
                name=f"🔤 {src_lang}:",
                value=f"```{text}```",
                inline=False
            )
            
            embed.add_field(
                name=f"🌍 {dest_lang}:",
                value=f"```{result.text}```",
                inline=False
            )
            
            if hasattr(result, 'pronunciation') and result.pronunciation and result.pronunciation.lower() != result.text.lower():
                if isinstance(result.pronunciation, list):
                    pronunciation = result.pronunciation[0] if result.pronunciation else ''
                else:
                    pronunciation = result.pronunciation
                
                if pronunciation and pronunciation.lower() != result.text.lower():
                    embed.add_field(
                        name="🔊 Pronunciation:",
                        value=f"```{pronunciation}```",
                        inline=False
                    )
            
            if src == 'auto' and hasattr(result, 'confidence') and result.confidence:
                confidence = int(result.confidence * 100)
                embed.set_footer(text=f"Detected language confidence: {confidence}%")
            
            message = await ctx.send(embed=embed)
            
            if dest != 'en':
                await message.add_reaction('🔄')
                
                def check(reaction, user):
                    return user == ctx.author and str(reaction.emoji) == '🔄' and reaction.message.id == message.id
                
                try:
                    reaction, user = await bot.wait_for('reaction_add', timeout=REACTION_TIMEOUT, check=check)
                    back_translation = translator.translate(result.text, src=dest, dest='en')
                    
                    back_embed = discord.Embed(
                        color=SUCCESS_COLOR,
                        title=f"🔄 {dest_lang} → English",
                        description=f"```{back_translation.text}```",
                        timestamp=ctx.message.created_at
                    )
                    back_embed.set_author(name=f"Back translation for {ctx.author.display_name}", 
                                      icon_url=ctx.author.display_avatar.url)
                    
                    await ctx.send(embed=back_embed)
                    
                except asyncio.TimeoutError:
                    try:
                        await message.remove_reaction('🔄', bot.user)
                    except:
                        pass
                    
    except Exception as e:
        error_embed = discord.Embed(
            title="❌ Translation Error",
            description=f"An error occurred: {str(e)}",
            color=ERROR_COLOR
        )
        await ctx.send(embed=error_embed)
        print(f"Error in translate command: {str(e)}")

if __name__ == "__main__":
    if not config.token:
        logger.error("No bot token found. Please set DISCORD_BOT_TOKEN in .env file.")
        exit(1)
    
    try:
        logger.info("Starting bot...")
        bot.run(config.token)
    except discord.LoginFailure:
        logger.error("Invalid bot token. Please check your DISCORD_BOT_TOKEN in .env file.")
    except Exception as e:
        logger.exception("An error occurred while running the bot:")
    finally:
        logger.info("Bot has stopped.")
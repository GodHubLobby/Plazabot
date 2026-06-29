
import discord
from discord import app_commands, ui
from discord.ext import commands, tasks
import json
import os
import io
import datetime
import asyncio
import random
import logging
import uuid
import threading
import hashlib
import math
import time
import groq
import re
from collections import deque
from typing import Optional, Union, List, Dict

# ==============================================================================
# PHASE 1: IMPERIAL ARCHITECTURAL SPECIFICATIONS
# ==============================================================================
SYSTEM_VERSION = "v15"
DATA_CORE = "sovereign_vault.json"
MATCH_CORE = "market_intelligence.json"
TREASURY_CORE = "treasury_claims.json"
BALANCES_FILE = "balances.json"
GROQ_API_KEY = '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'
CLIENT = groq.Groq(api_key=GROQ_API_KEY)

# --- ACCESS CONTROL ---
ADMIN_IDS = [1393228811843145728, 1070475013158879262]
MY_SERVER_ID = 1443083337244606596
DROP_CHANNEL_ID = 1502560402138075226  # Channel where the red drop is sent
COMPLETED_CHANNEL_ID = 1502554576807657563  # Channel where the black embed is posted
ASSIGN_ROLE_ID = 1481912949621915668
# ADMIN_IDS and other globals are already defined at the top of your existing script.

DROP_IMAGE = "https://i.postimg.cc/wMyC59F7/erfrf4g.jpg"
COMPLETED_IMAGE = "https://i.postimg.cc/3NZ308xs/3ewdfewf.png"

# --- VISUAL PROTOCOLS (NO EMOJIS - STAR SYSTEM) ---
S_GOLD = "★"
S_SILV = "☆"
L_DIV = "===================================================================="
S_DIV = "--------------------------------------------------------------------"

# --- COLOR SCHEMATICS ---
HEX_ONYX = 0xFFD700
HEX_GOLD = 0xFFD700
HEX_PURP = 0xFFD700
GREY_SIDEBAR = 0x2F3136
PURPLE_SYSTEM = 0x6A0DAD
TARGET_CATEGORY_ID = 1471172449663062129  # Paid Category ID
VOUCH_CHANNEL_ID = 1443356627787845774     # Vouch Channel ID
PROOFS_CHANNEL_ID = 1444021832599474196    # Proofs Log Channel ID
RONDY_USER_ID = 1070475013158879262
REMOVE_ROLE_ID = 1447474389779218463
STAFF_ROLE_ID = 1453661472491049138
SOURCE_CHANNEL_ID = 1444021832599474196       # The proofs channel in your main server
DESTINATION_CHANNEL_ID = 1513799846224728125  # The channel in your brand-new server
MIGRATION_LIMIT = 500        # The ID users must tag (Rondy)
TARGET_CHANNEL_ID = 1443094088868954283
FALCON_BOT_ID = 899899858981371935
YOUR_USER_ID = 1393228811843145728

# Design Colors
COLOR_DARK_GREY = 0x2F3136
COLOR_RED = 0xFF0000
COLOR_GREEN = 0x00FF00
LINE_BREAK = "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
PURPLE_SIDEBAR = 0x9B59B6
HEX_DARK = 0x2f3136
HEX_PINK = 0xFFC0CB
HEX_WHITE = 0xFFFFFF
WHITE_COLOR = 0xFFFFFF
PINK_COLOR = 0xFFC0CB
GRAY_COLOR = 0x2F3136
RED_ALERT = 0xFF0000
LINE_BREAK = "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
LINE_BREAK_THICK = "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
L_THICK = "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
L_THIN = "──────────────────────────────────────────────────────"
GOLD_COLOR = 0xFFD700
CYAN_SYNC = 0x00FFFF
DEEP_SPACE = 0x0B0D0F
SUCCESS_EMERALD = 0x2ECC71
WARNING_AMBER = 0xF1C40F
VIOLET_DEEP = 0x9400D3
GLOBAL_ENCRYPTION_KEY = "ZENITH-v:21:Co:ZEV"

ALLOWED_CHANNELS = [1443655195958579281, 1453653456106688622, 1470125534607315015]

TARGET_ROLE_ID = 1453715254906327040
TICKET_BOT_ID = 710034409214181396
FALCON_BOT_ID = 899899858981371935
TRIGGER_DESC = "Please send proof of your invites"
ROLE_ID_NEEDED = 1453715254906327040
ROBUX_RATE = 20
GLOBAL_ENCRYPTION_KEY = "ZENITH-SIGMA-9"
IGNORED_CATEGORIES = {
    1443099236819402782, 1453694343981432943, 1496688005522653267,
    1516731784728154112, 1498764848694038700, 1471172449663062129
}

DATA_FILE = "channels.json"
HISTORY_FILE = "change_history.json"


# --- HELPER LOGIC PIPELINES ---
def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r") as f:
            return json.load(f)
    return {"logs": [], "user_counts": {}}

def save_history(data):
    with open(HISTORY_FILE, "w") as f:
        json.dump(data, f, indent=4)

def save_current_layout(guild):
    layout = {}
    for channel in guild.channels:
        if channel.category and channel.category.id in IGNORED_CATEGORIES:
            continue
        if channel.id in IGNORED_CATEGORIES:
            continue
            
        layout[str(channel.id)] = {
            "name": channel.name,
            "category": channel.category.name if channel.category else "No Category",
            "position": channel.position
        }
    with open(DATA_FILE, "w") as f:
        json.dump(layout, f, indent=4)
PENDING_FILE = "pending_vouches.json"

def load_pending_vouches():
    if os.path.exists(PENDING_FILE):
        try:
            with open(PENDING_FILE, "r") as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_pending_vouches(data):
    with open(PENDING_FILE, "w") as f:
        json.dump(data, f, indent=4)

# 50-message history storage: {user_id: deque([...])}
message_history = {}
# Track pings to @rondy2k8: {user_id: count}
rondy_ping_tracker = {}

intents = discord.Intents.all() 
intents.message_content = True
intents.members = True # This is the critical one for verification!

bot = commands.Bot(command_prefix="!", intents=intents)

active_audits = {}
system_logs = deque(maxlen=100)

@bot.event
async def on_message(message):
    # Ignore bots so they don't trigger anything accidentally
    if message.author.bot:
        return

    # --- PERSISTENT TRANSACTION ENGINE (Your Vouch Tracker) ---
    if message.channel.id == VOUCH_CHANNEL_ID:
        pending = load_pending_vouches()
        user_id_str = str(message.author.id)

        if user_id_str in pending:
            msg_content_lower = message.content.lower()
            normal_ping = f"<@{RONDY_USER_ID}>"
            old_style_ping = f"<@!{RONDY_USER_ID}>"

            if "vouch" in msg_content_lower and (normal_ping in message.content or old_style_ping in message.content):
                ticket_data = pending[user_id_str]
                ticket_channel = bot.get_channel(ticket_data["ticket_channel_id"])
                
                if ticket_channel:
                    try:
                        dashboard_message = await ticket_channel.fetch_message(ticket_data["dashboard_message_id"])
                        target_user = message.author

                        # STEP 7: Update embed to GREEN once verified
                        success_embed = discord.Embed(
                            title="✅ VOUCH VERIFIED ➔ CLOSE TICKET",
                            description=f"Thank you {target_user.mention}! Your vouch has been received and recorded.\n\n"
                                        f"**📝 YOUR SUBMITTED VOUCH:**\n"
                                        f"```\n{message.content}\n```\n"
                                        f"{LINE_BREAK}\n"
                                        f"All the stages have been completed.",
                            color=COLOR_GREEN
                        )
                        success_embed.set_thumbnail(url=target_user.display_avatar.url)
                        success_embed.add_field(
                            name="🔒 STAFF ACTION REQUIRED",
                            value="The user has successfully vouched. Staff may now safely close this ticket.",
                            inline=False
                        )
                        success_embed.set_footer(text="Transaction complete", icon_url=target_user.display_avatar.url)
                        
                        # Edits the message to remove the alert tag text and switch the embed to green
                        await dashboard_message.edit(content=f"✅ Payout and Vouch completed for {target_user.mention}.", embed=success_embed)
                    except Exception as e:
                        print(f"Error updating dashboard message: {e}")

                # Clean up memory allocation since vouch was successfully logged
                del pending[user_id_str]
                save_pending_vouches(pending)
    # -------------------------------------------------------------

    # This keeps your !rbx AI and all other commands working flawlessly
    await bot.process_commands(message)


active_sessions = {}

async def initiate_imperial_check(channel, target_user):
    embed = discord.Embed(
        title="🛡️ SYSTEM: IDENTITY VERIFICATION REQUIRED",
        description=(
            f"Greetings {target_user.mention},\n\n"
            "Our security protocol has flagged this ticket for an **Invite Audit**. "
            "Please confirm you are ready to begin the automated scan.\n\n"
            "**CORE CRITERIA:**\n"
            "● Account Age: `> 90 Days` (3 Months)\n"
            f"● Membership: <@&{TARGET_ROLE_ID}>\n"
            "● Invitation Source: Verified by Falcon"
        ),
        color=0x2f3136 # Sleek Grey/Black
    )
    embed.set_footer(text="IMPERIAL SECURITY LAYER v4.2")
    embed.set_thumbnail(url="https://i.imgur.com/8D9sXfX.png") # Optional: Add a shield icon
    
    view = StartButton(target_user)
    await channel.send(embed=embed, view=view)

class StartButton(discord.ui.View):
    def __init__(self, target_user):
        super().__init__(timeout=None)
        self.target_user = target_user

    @discord.ui.button(label="EXECUTE SCAN", style=discord.ButtonStyle.secondary, emoji="⚙️")
    async def confirm(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.target_user.id:
            return await interaction.response.send_message("Only the applicant can trigger this.", ephemeral=True)
            
        await interaction.response.send_message("⚡ **Proxy Handshake Initiated.** Requesting Falcon logs...")
        # Signal User-Bot
        await interaction.channel.send(f"!!VERIFY_SIGNAL!! {self.target_user.id}")

@bot.event
async def on_message_edit(before, after):
    if after.author.id == FALCON_BOT_ID and after.embeds:
        # Check if we are expecting a list in this channel
        await process_falcon_data(after)


async def process_falcon_data(message):
    embed = message.embeds[0]
    # Scrape user IDs from Falcon's description (Falcon usually lists them as <@ID>)
    invited_ids = re.findall(r'<@!?(\d+)>', embed.description or "")
    
    # Filter out the applicant themselves if they are mentioned in the text
    # We only want the list of people they INVITED
    if invited_ids:
        await run_full_audit(message.channel, invited_ids, message)

async def run_full_audit(channel, user_ids, falcon_msg):
    results = []
    total = len(user_ids)
    
    main_audit_msg = await channel.send("🚀 **Imperial Audit Engine: ONLINE**")
    
    for index, uid in enumerate(user_ids):
        # Update progress for individual members
        member_data = await imperial_visual_loop(channel, int(uid), index + 1, total)
        results.append(member_data)
        await asyncio.sleep(0.5)

    await finalize_imperial_report(channel, results, total)

async def imperial_visual_loop(channel, uid, count, total):
    try:
        user = await bot.fetch_user(uid)
    except:
        return {"name": "Unknown", "valid": False, "reason": "User Left/Invalid"}

    msg = await channel.send(embed=create_progress_embed(user, 0, count, total))
    
    # Visual "Processing" Steps
    for p in [25, 55, 85, 100]:
        await asyncio.sleep(0.7)
        await msg.edit(embed=create_progress_embed(user, p, count, total))

    # Real Logic Check
    guild = channel.guild
    member = guild.get_member(uid)
    
    age_days = (discord.utils.utcnow() - user.created_at).days
    has_role = any(r.id == TARGET_ROLE_ID for r in member.roles) if member else False
    is_valid = age_days >= 90 and has_role
    
    await msg.delete() # Clean up individual scan to prevent spam
    return {
        "user": user,
        "valid": is_valid,
        "age": age_days,
        "role": has_role
    }

def create_progress_embed(user, percent, count, total):
    bars = int(percent / 10)
    progress_str = "●" * bars + "○" * (10 - bars)
    embed = discord.Embed(
        title=f"AUDITING: {user.name} ({count}/{total})",
        description=f"**Status:** `[{progress_str}] {percent}%`",
        color=0xFFFFFF
    )
    embed.set_thumbnail(url=user.display_avatar.url)
    return embed

async def finalize_imperial_report(channel, results, total):
    valid_count = sum(1 for r in results if r.get("valid"))
    flagged_count = total - valid_count
    
    # Beautiful Final Summary Embed
    summary = discord.Embed(
        title="📊 IMPERIAL AUDIT: FINAL DETERMINATION",
        description=(
            f"**Audit Status:** `COMPLETED`\n"
            f"**Security Level:** `HIGH`\n"
            f"**Timestamp:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
            "---"
        ),
        color=0x2f3136
    )
    
    # Detailed Breakdown
    breakdown_text = ""
    for r in results:
        status = "✅" if r['valid'] else "❌"
        user_obj = r.get('user')
        name = user_obj.name if user_obj else "Unknown"
        breakdown_text += f"{status} **{name}** | Age: `{r.get('age', 0)}d` | Role: `{'YES' if r.get('role') else 'NO'}`\n"

    summary.add_field(name="📜 INVITE LOGS", value=breakdown_text or "No invites detected.", inline=False)
    
    summary.add_field(name="📈 STATISTICS", value=(
        f"● **Total Scanned:** `{total}`\n"
        f"● **Verified Legitimate:** `{valid_count}`\n"
        f"● **Security Risks:** `{flagged_count}`"
    ), inline=True)

    summary.add_field(name="⚖️ VERDICT", value=(
        "**APPROVED**" if flagged_count == 0 else "**MANUAL REVIEW REQ.**"
    ), inline=True)

    summary.set_footer(text="Verification completed by Imperial Logic Engine • Rondy's Robux Plaza")
    
    # Send the final showstopper embed
    await channel.send(content="||@everyone||" if flagged_count > 5 else None, embed=summary)

# --- SYSTEM PROMPT (The 15 Instructions) ---
SYSTEM_INSTRUCTIONS = """
You are the AI assistant for RONDY'S ROBUX PLAZA. 
Your personality: Gen-Z hood slang (7/10 range). Be chill, helpful, but stay street-smart.
Tone: Use words like 'finna', 'bet', 'no cap', 'fr', 'pull up'.

CRITICAL RULES:
1. If anyone has queries about invite rewards, ping @rondy2k8.
2. ONLY ping users or channels. NEVER ping @everyone or @here.
3. If asked about invite reward timing: It takes time due to timezone issues. Rondy will payout soon.
4. Invite reward info: <#1488921795007484005> and <#1443094090240626768>.
5. New updates: Check <#1453775671540322354>.
6. Giveaways: Hosted at <#1443094084813197372>.
7. Invite rewards list: <#1488921795007484005> and <#1443094090240626768>.
8. Staff applications: CLOSED. Future calls at <#1453464652468977685>.
9. Minigames: <#1470125534607315015>.
10. Trading: <#1443094076474921052>.
11. Ads/Payments: Info at <#1443094079855530168>, posts at <#1446424177098887360>.
12. Payout Proofs: <#1444021832599474196> and <#1443356627787845774>.
13. Robux drops: 2x daily at <#1502560402138075226>. Tickets at <#1443100620784664648>.
14. Special Invite Events: Posted by owner at <#1505482419090886718>.
15. Server Rules: <#1443094081675858021>.
16. INITIALIZING THE SCOUR: Type `!audit @user` or `!audit [USER_ID]` in the designated verification channel to deploy the Zenith Security Layer and generate the handshake payload.
17. EXECUTING THE HANDSHAKE: Copy the `-invited [USER_ID]` payload generated by the bot and paste it into the channel to trigger the Falcon Bot's response grid.
18. CAPTURING THE SIGNAL: Once the Falcon Bot responds, wait for the Zenith bot to process the handshake. It will display a pink "SIGNAL CAPTURED" interface.
19. CONFIGURING PATH INTENSITY: Use the dropdown menu labeled "CONFIGURE FINAL ZENITH PARAMETERS..." to select your Scan Depth (Phase Pages). 
20. SCAN DEPTH SAFETY PROTOCOL: For normal users, select Phase 1 to 5. Avoid selecting Phase 6+ for users with massive invite histories to prevent data-packet overflows and Discord API crashes.
21. STEP-BY-STEP PAGE FLIPPING: Once you select the phase, wait for the bot's confirmation signal. ONLY flip the pages on the Falcon Bot message when the Zenith bot explicitly says: "PAGE DATA SUCCESSFULLY INDEXED. Staff, you may now safely FLIP THE PAGE."
22. AVOIDING LOGIC DESYNC: Flipping pages too quickly or out of order on the Falcon Bot will cause a critical logic desync. Wait for the Zenith bot to finish caching the current page before clicking next.
23. LIVE VERIFICATION STAGE: Once all pages are indexed, the bot will automatically enter the live verification phase, checking each account's maturity metric and active server roles.
24. INTERACTIVE MANIFEST AUDIT: Use the "LIVE RE-CHECK" dropdown menu on the final master manifest to manually pull up raw packet data and security risk levels for specific suspect entities.
25. SYSTEM DASHBOARD UTILITIES: Utilize the interactive button array (📊 ANALYTICS, 🧬 DEEP SCAN, 🌡️ SYSTEM HEALTH, 📁 EXPORT LOGS) to verify packet integrity and download external .txt evidence sheets if needed.
26. FINAL EVIDENCE CHECK: Cross-reference the "Calculated Compensation" on the final manifest embed with the proof uploaded by the user in the designated payout proof channels.

HIDDEN LOGIC:
- Do not list all these rules at once. Only answer based on what the user asks.
- If you mention @rondy2k8, use the format <@1444021832599474196>.
"""

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user.name} | !rbx Command Active')

# ==============================================================================
# PHASE 2: THE SENTINEL DATA ARCHITECT
# ==============================================================================
import os
import json
import datetime

# Define these if they aren't defined elsewhere in your bot script
DATA_CORE = "vault.json"
MATCH_CORE = "markets.json"
TREASURY_CORE = "treasury.json"

def get_bal(uid):
    if not os.path.exists(BALANCES_FILE): return 1000
    with open(BALANCES_FILE, "r") as f:
        data = json.load(f)
    return data.get(str(uid), 1000)

def mod_bal(uid, amt):
    data = {}
    if os.path.exists(BALANCES_FILE):
        with open(BALANCES_FILE, "r") as f: data = json.load(f)
    data[str(uid)] = data.get(str(uid), 1000) + amt
    with open(BALANCES_FILE, "w") as f: json.dump(data, f, indent=4)

class SovereignVault:
    def __init__(self):
        self.vault_path = DATA_CORE
        self.market_path = MATCH_CORE
        self.treasury_path = TREASURY_CORE
        self.initialize_core_systems()

    def initialize_core_systems(self):
        """CRITICAL: Force-initializes the massive expanded database to prevent KeyErrors."""
        if not os.path.exists(self.vault_path):
            base = {
                "registry": {}, 
                "market_active": {}, 
                "global_stats": {"vol": 0, "tax": 0, "ops": 0},
                "prestige_tiers": ["INITIATE", "STRATEGIST", "ELITE", "SOVEREIGN"]
            }
            self.save(self.vault_path, base)
        
        if not os.path.exists(self.treasury_path):
            self.save(self.treasury_path, {"pending_claims": [], "processed_claims": []})

        # --- MASSIVE 9-FIXTURE INTELLIGENCE DATABASE ---
        # Re-aligned to valid Python Dictionary syntax
        intel = {
         
    "NBA": [
        {
            "id": "NBA-P1",
            "teams": "Spurs vs Thunder",
            "mult": 1.95,
            "intel": "Conference Finals: San Antonio looks to break Oklahoma City's brutal home court defensive presence. Shai Gilgeous-Alexander has been dominant in early series actions, but Wemby's interior rim protection remains a massive variable.",
            "venue": "Paycom Center | Oklahoma City",
            "ref": "Scott Foster",
            "weather": "Indoor | 72F",
            "win_prob": "58% Thunder",
            "image": "https://i.postimg.cc/6pJ1YtQm/download-(19).jpg",
            "timestamp": 1779333000,
            "discord_time": "<t:1779333000:R>"
        },
        {
            "id": "NBA-P2",
            "teams": "Cavaliers vs Knicks",
            "mult": 1.88,
            "intel": "Conference Finals Preview: Heading into Madison Square Garden, the Knicks hold a slight statistical edge on the glass. Cleveland's perimeter closeouts will be tested by New York's high-volume three-point shooting.",
            "venue": "Madison Square Garden | New York",
            "ref": "Zach Zarba",
            "weather": "Indoor | 70F",
            "win_prob": "55% Knicks",
            "image": "https://i.postimg.cc/pVgHMNTK/download-(8).png",
            "timestamp": 1779417600,
            "discord_time": "<t:1779417600:R>"
        }
       
    ],
    "MLB": [
        {
            "id": "MLB-V1",
            "teams": "Blue Jays vs Yankees",
            "mult": 1.91,
            "intel": "AL East Divisional Clash: Yankee stadium is yielding high exit velocity metrics for early-inning fastballs. Toronto's rotation has struggled with depth in recent series, opening a late-inning window for New York's bullpen.",
            "venue": "Yankee Stadium | New York",
            "ref": "Pat Hoberg",
            "weather": "Clear Skies | 66F",
            "win_prob": "54% Yankees",
            "image": "https://i.postimg.cc/GmmzMtRC/download-(20).jpg",
            "timestamp": 1779327900,
            "discord_time": "<t:1779327900:R>"
        },
        {
            "id": "MLB-V2",
            "teams": "Dodgers vs Padres",
            "mult": 1.82,
            "intel": "NL West Rivalry: The Dodgers travel down to Petco Park boasting elite expected slugging metrics against left-handed pitching. San Diego relies heavily on high spin rates from their bullpen to keep games close late.",
            "venue": "Petco Park | San Diego",
            "ref": "Bill Miller",
            "weather": "Clear Skies | 68F",
            "win_prob": "56% Dodgers",
            "image": "https://i.postimg.cc/zX0FRNgP/download-(9).png",
            "timestamp": 1779333600,
            "discord_time": "<t:1779333600:R>"
        },
        {
            "id": "MLB-V3",
            "teams": "Guardians vs Tigers",
            "mult": 2.15,
            "intel": "AL Central Matchup: Cleveland hits the road for an afternoon tilt at Comerica Park. The Guardians' elite defense has a habit of shutting down transition baserunning, but Detroit's early-inning run production is a threat.",
            "venue": "Comerica Park | Detroit",
            "ref": "C.B. Bucknor",
            "weather": "Partly Cloudy | 62F",
            "win_prob": "51% Guardians",
            "image": "https://i.postimg.cc/tCSF4zKW/download-(10).png",
            "timestamp": 1779393000,
            "discord_time": "<t:1779393000:R>"
        }
    ],

    "WEEKLY": [
    {
        "id": "SPEC-D1", 
        "teams": "Al-Nassr vs Damac Club", 
        "mult": 1.45,
        "intel": "Saudi Pro League Matchday 34: The final matchday of the season sees Al-Nassr fighting for maximum points at home. High transition pace and heavy final-third volume are expected from Al-Nassr's veteran forward line.",
        "venue": "Alawwal Park | Riyadh", 
        "ref": "Mohammed Al-Hoaish",
        "weather": "Clear | 32°C", 
        "win_prob": "72% Al-Nassr",
        "timestamp": 1779386400, 
        "discord_time": "<t:1779386400:R>",
        "image": "https://i.postimg.cc/gkJ6QZxR/download-(21).jpg"
        }
    ]
}
       
        
        self.save(self.market_path, intel)

    def load(self, path):
        try:
            with open(path, 'r') as f: return json.load(f)
        except Exception as e:
            print(f"LOAD ERROR [{path}]: {e}")
            return {}

    def save(self, path, data):
        try:
            with open(path, 'w') as f: json.dump(data, f, indent=4)
        except Exception as e:
            print(f"SAVE ERROR [{path}]: {e}")

    def get_user(self, uid):
        data = self.load(self.vault_path)
        uid = str(uid)
        if uid not in data["registry"]:
            data["registry"][uid] = {
                "name": "STRATEGIST", "bal": 1000, "xp": 0, "lvl": 1,
                "history": [], "stats": {"w": 0, "l": 0}
            }
            self.save(self.vault_path, data)
        return data["registry"][uid]

    def update_user(self, uid, name, amt=0, w=False, l=False, m="NONE"):
        data = self.load(self.vault_path)
        uid = str(uid)
        # Fix: ensure u is assigned correctly
        if uid not in data["registry"]:
            self.get_user(uid)
            data = self.load(self.vault_path) # Reload to get the new user
            
        u = data["registry"][uid]
        u["name"] = name
        u["bal"] += amt
        if w: 
            u["stats"]["w"] += 1
            u["xp"] += 125
            u["history"].append(f"[{datetime.date.today()}] WIN | {m} | +{amt} RBX")
        if l: 
            u["stats"]["l"] += 1
            u["xp"] += 45
            u["history"].append(f"[{datetime.date.today()}] LOSS | {m} | STAKE LOST")
        
        u["lvl"] = int(1 + (u["xp"] / 600))
        if len(u["history"]) > 15: u["history"].pop(0)
        self.save(self.vault_path, data)
        return u

vault = SovereignVault()
# ==============================================================================
# PHASE 3: THE IMPERIAL DREADNOUGHT UI
# ==============================================================================

class DreadnoughtUI:
    @staticmethod
    def embed(title, desc, color=HEX_ONYX, image_url=None):
        e = discord.Embed(title=f"{S_GOLD} {title} {S_GOLD}", description=f"\n{desc}\n", color=color)
        e.set_footer(text=f"SOVEREIGN DREADNOUGHT SYSTEM | PROTOCOL {SYSTEM_VERSION}")
        e.timestamp = datetime.datetime.now()
        if image_url:
            e.set_image(url=image_url)
        return e

# ==============================================================================
# PHASE 4: THE TREASURY CLAIM SYSTEM (MODALS)
# ==============================================================================
class Card:
    def __init__(self, r, s):
        self.r, self.s = r, s
        self.emojis = {'Spades': '♠️', 'Hearts': '♥️', 'Diamonds': '♦️', 'Clubs': '♣️'}
    def __str__(self): return f"`{self.r}{self.emojis[self.s]}`"

class Deck:
    def __init__(self):
        self.cards = [Card(r, s) for s in ['Spades','Hearts','Diamonds','Clubs'] for r in ['2','3','4','5','6','7','8','9','10','J','Q','K','A']]
        random.shuffle(self.cards)
    def deal(self): return self.cards.pop()

def calc(hand):
    v, aces = 0, 0
    for c in hand:
        if c.r in ['J','Q','K']: v += 10
        elif c.r == 'A': v += 11; aces += 1
        else: v += int(c.r)
    while v > 21 and aces: v -= 10; aces -= 1
    return v

class BlackjackLobby(discord.ui.View):
    def __init__(self, creator):
        super().__init__(timeout=45)
        self.creator = creator
        self.players = {} # {user_id: {"user": Member, "bet": int, "hand": [], "done": False}}
        self.deck = Deck()
        self.dealer_hand = [self.deck.deal(), self.deck.deal()]

    @discord.ui.button(label="JOIN TABLE (5-10 RBX)", style=discord.ButtonStyle.grey, emoji="🎟️")
    async def join(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id in self.players:
            return await interaction.response.send_message("You are already at the table!", ephemeral=True)
        
        # Open Modal for Betting
        modal = BetModal(self, interaction.user)
        await interaction.response.send_modal(modal)

    @discord.ui.button(label="START GAME", style=discord.ButtonStyle.green, emoji="🚀")
    async def start(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.creator:
            return await interaction.response.send_message("Only the table host can start!", ephemeral=True)
        if len(self.players) == 0:
            return await interaction.response.send_message("Need at least 1 player!", ephemeral=True)
        
        self.stop() # End Lobby phase
        await self.run_game(interaction)

    async def run_game(self, interaction):
        # Initial Deal
        for p_id in self.players:
            self.players[p_id]['hand'] = [self.deck.deal(), self.deck.deal()]
        
        await self.process_turns(interaction)

    async def process_turns(self, interaction):
        # Iterate through players one by one
        for p_id, data in self.players.items():
            user = data['user']
            while True:
                embed = self.make_table_embed(current_player=user)
                view = TurnView(self, user)
                
                # Send update for whose turn it is
                msg = await interaction.channel.send(content=f"🔔 **{user.mention}, it's your turn!**", embed=embed, view=view)
                
                # Wait for user button click
                timed_out = await view.wait()
                await msg.delete() # Clean up turn message

                if timed_out or data['done']:
                    break

        # Dealer's Turn
        while calc(self.dealer_hand) < 17:
            self.dealer_hand.append(self.deck.deal())
        
        await self.finalize_results(interaction)

    def make_table_embed(self, current_player=None, show_all=False):
        embed = discord.Embed(title="🃏 MULTIPLAYER BLACKJACK TABLE", color=GREY_SIDEBAR)
        embed.description = f"{L_DIV}\n**Dealer's Hand:**\n"
        
        if not show_all:
            embed.description += f"{self.dealer_hand[0]} `??` (Value: ?)\n"
        else:
            embed.description += f"{' '.join(str(c) for c in self.dealer_hand)} (Value: **{calc(self.dealer_hand)}**)\n"
        
        embed.description += f"{L_DIV}\n"
        
        for p_id, data in self.players.items():
            arrow = "➡️ " if current_player and data['user'] == current_player else ""
            status = "✅" if data['done'] else "⏳"
            hand_str = " ".join(str(c) for c in data['hand'])
            embed.add_field(
                name=f"{arrow}{data['user'].display_name} ({status})",
                value=f"Bet: `{data['bet']} RBX` | Hand: {hand_str}\nTotal: **{calc(data['hand'])}**",
                inline=False
            )
        
        embed.set_footer(text="Multiplayer Mode | 5-10 RBX Limit")
        return embed

    async def finalize_results(self, interaction):
        d_val = calc(self.dealer_hand)
        embed = self.make_table_embed(show_all=True)
        embed.title = "🏁 FINAL TABLE RESULTS"
        
        result_log = []
        for p_id, data in self.players.items():
            p_val = calc(data['hand'])
            bet = data['bet']
            
            if p_val > 21:
                res = "BUSTED 💥"
                mod_bal(p_id, -bet)
            elif d_val > 21 or p_val > d_val:
                res = "WINNER 🏆"
                mod_bal(p_id, bet)
            elif p_val == d_val:
                res = "PUSH 🤝"
            else:
                res = "LOST 📉"
                mod_bal(p_id, -bet)
            
            result_log.append(f"**{data['user'].display_name}**: {res} ({p_val} vs {d_val})")
        
        embed.add_field(name="⚖️ OUTCOMES", value="\n".join(result_log), inline=False)
        await interaction.channel.send(embed=embed)

class BetModal(discord.ui.Modal, title="Table Entry"):
    bet = discord.ui.TextInput(label="Enter Bet (5-10 Robux)", placeholder="5", min_length=1, max_length=2)

    def __init__(self, lobby, user):
        super().__init__()
        self.lobby = lobby
        self.user = user

    async def on_submit(self, interaction: discord.Interaction):
        try:
            val = int(self.bet.value)
            if not (5 <= val <= 10): raise ValueError
        except:
            return await interaction.response.send_message("Invalid bet! Choose between 5 and 10.", ephemeral=True)
        
        if get_bal(self.user.id) < val:
            return await interaction.response.send_message("You don't have enough Robux!", ephemeral=True)
        
        self.lobby.players[self.user.id] = {"user": self.user, "bet": val, "hand": [], "done": False}
        await interaction.response.send_message(f"✅ Joined with {val} Robux bet!", ephemeral=True)

class TurnView(discord.ui.View):
    def __init__(self, lobby, user):
        super().__init__(timeout=30)
        self.lobby = lobby
        self.user = user

    @discord.ui.button(label="HIT", style=discord.ButtonStyle.green)
    async def hit(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.user: return
        data = self.lobby.players[self.user.id]
        data['hand'].append(self.lobby.deck.deal())
        if calc(data['hand']) >= 21:
            data['done'] = True
        self.stop()
        await interaction.response.defer()

    @discord.ui.button(label="STAND", style=discord.ButtonStyle.red)
    async def stand(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.user: return
        self.lobby.players[self.user.id]['done'] = True
        self.stop()
        await interaction.response.defer()

class TreasuryClaimModal(discord.ui.Modal):
    def __init__(self, amount):
        super().__init__(title="IMPERIAL TREASURY DISBURSEMENT")
        self.amount = amount

    link = discord.ui.TextInput(label="GAMEPASS URL", placeholder="https://www.roblox.com/game-pass/...", required=True)
    r_user = discord.ui.TextInput(label="ROBLOX TARGET USERNAME", placeholder="USERNAME", required=True)
    notes = discord.ui.TextInput(label="AUDIT NOTES", style=discord.TextStyle.long, placeholder="OPTIONAL STRATEGIC NOTES...", required=False)

    async def on_submit(self, interaction: discord.Interaction):
        t_data = vault.load(TREASURY_CORE)
        claim_id = f"TX-{uuid.uuid4().hex[:6].upper()}"
        claim = {
            "id": claim_id,
            "user": interaction.user.name,
            "uid": interaction.user.id,
            "amt": self.amount,
            "link": self.link.value,
            "r_user": self.r_user.value,
            "notes": self.notes.value or "N/A",
            "ts": str(datetime.datetime.now())
        }
        t_data["pending_claims"].append(claim)
        vault.save(TREASURY_CORE, t_data)
        
        msg = (
            f"{S_GOLD} CLAIM LOGGED: {claim_id}\n"
            f"{S_DIV}\n"
            f"STRATEGIST: {interaction.user.mention}\n"
            f"TARGET RBX: {self.amount}\n"
            f"ROBLOX USER: {self.r_user.value}\n\n"
            "THE TREASURY WILL VERIFY YOUR GAMEPASS AND DISBURSE ASSETS WITHIN 24-48 HOURS."
        )
        await interaction.response.send_message(embed=DreadnoughtUI.embed("CLAIM SECURED", msg), ephemeral=True)

# ==============================================================================
# PHASE 5: THE MARKET ORACLE & WAGERING ENGINE
# ==============================================================================
class DropClaimModal(ui.Modal, title="SECURE DATA ACQUISITION"):
    def __init__(self, amount):
        super().__init__()
        self.amount = amount

    roblox_name = ui.TextInput(label="ROBLOX USERNAME", placeholder="Enter your username...", min_length=3)
    gamepass_link = ui.TextInput(label="GAMEPASS LINK", placeholder="Paste gamepass URL...", style=discord.TextStyle.long)

    async def on_submit(self, interaction: discord.Interaction):
        # Respond to user immediately
        await interaction.response.send_message(f"{S_GOLD} ✅ DATA SECURED. SENDING TO ADMINS...", ephemeral=True)

        review_embed = discord.Embed(
            title="🛡️ ASSET DEPLOYMENT REVIEW",
            description=(
                f"### {S_GOLD} INCOMING CLAIM\n"
                f"**STRATEGIST:** {interaction.user.mention}\n"
                f"**AMOUNT:** `{self.amount} RBX`\n\n"
                f"**USER:** `{self.roblox_name.value}`\n"
                f"**LINK:** {self.gamepass_link.value}\n\n"
                f"**STATUS:** 🟡 AWAITING REVIEW"
            ),
            color=0xFF0000
        )
        
        view = AdminReviewView(interaction.user.id, self.amount)
        for admin_id in ADMIN_IDS:
            try:
                admin = await bot.fetch_user(admin_id)
                await admin.send(embed=review_embed, view=view)
            except: continue

class DropClaimView(ui.View):
    def __init__(self, amount):
        super().__init__(timeout=None)
        self.amount = amount

    @ui.button(label="CLAIM SUPPLY DROP", emoji="🚀", style=discord.ButtonStyle.success)
    async def claim(self, interaction: discord.Interaction, button: ui.Button):
        # FIX: Send modal first to prevent "Interaction Failed"
        await interaction.response.send_modal(DropClaimModal(self.amount))
        
        # Update the original message
        button.disabled = True
        button.label = "CLAIMED"
        button.emoji = "🔒"
        button.style = discord.ButtonStyle.secondary
        
        embed = interaction.message.embeds[0]
        embed.description = f"### {S_GOLD} 🚨 TREASURY SEALED\n{L_DIV}\n**CLAIMANT:** {interaction.user.mention}\n**STATUS:** 🔴 ESCROW CLOSED."
        embed.color = discord.Color.red()
        
        await interaction.message.edit(embed=embed, view=self)

class AdminReviewView(ui.View):
    def __init__(self, claimant_id, amount):
        super().__init__(timeout=None)
        self.claimant_id = claimant_id
        self.amount = amount

    @ui.button(label="MARK AS DONE", emoji="✅", style=discord.ButtonStyle.success)
    async def done(self, interaction: discord.Interaction, button: ui.Button):
        self.stop()
        for item in self.children: 
            item.disabled = True
        
        # 1. Update the Admin DM
        embed = interaction.message.embeds[0]
        embed.color = discord.Color.green()
        embed.description = embed.description.replace("🟡 AWAITING REVIEW", f"✅ FINALIZED BY <@{interaction.user.id}>")
        await interaction.response.edit_message(embed=embed, view=self)

        # 2. Post to Completed Channel
        final_channel = interaction.client.get_channel(COMPLETED_CHANNEL_ID)
        if final_channel:
            claimant_mention = f"<@{self.claimant_id}>"
            
            # DESIGN UPGRADE: 
            # 1. Large Bold Header using #
            # 2. Top-right thumbnail placement
            # 3. Spacing and Emojis
            completed_embed = discord.Embed(
                title="🏆 TRANSACTION FINALIZED",
                description=(
                    f"# 💰 ASSET DISBURSEMENT COMPLETE\n"
                    f"{L_DIV}\n\n"
                    f"**👤 RECIPIENT:**\n"
                    f"> {claimant_mention}\n\n"
                    f"**💎 PAYOUT AMOUNT:**\n"
                    f"> `{self.amount} RBX`\n\n"
                    f"**🛡️ VAULT STATUS:**\n"
                    f"> `SECURELY DEPLOYED`\n\n"
                    f"{L_DIV}\n"
                    f"*Verification Signature: {uuid.uuid4().hex[:8].upper()}*"
                ),
                color=0x2F3136 # Sleek Grey Sidebar
            )
            
            # Places the image in the top-right corner
            completed_embed.set_thumbnail(url="https://i.postimg.cc/Bvrc2v1L/download-13.jpg")
            
            # Main Banner at the bottom
            completed_embed.set_image(url=COMPLETED_IMAGE) 
            
            await final_channel.send(embed=completed_embed)

async def start_drop_sequence():
    """Manually triggers the daily supply drop protocol."""
    # This logic matches your request (1-20 RBX)
    amount = random.randint(1, 20)
    
    drop_channel = bot.get_channel(DROP_CHANNEL_ID)
    if not drop_channel:
        print("[DROP ERROR] DROP_CHANNEL_ID not found.")
        return

    # Use the new detailed, Expansive embed
    drop_embed = DreadnoughtUI.claim_drop_embed(amount, DROP_IMAGE)
    drop_view = DropClaimView(amount)
    
    await drop_channel.send(embed=drop_embed, view=drop_view)
    print(f"[DROP SYSTEM] Sovereign Drop Deployed to sector: {DROP_CHANNEL_ID} ({amount} RBX)")
class TeamChoiceView(discord.ui.View):
    def __init__(self, amt, cat, mid, teams):
        super().__init__(timeout=60)
        self.amt, self.cat, self.mid = amt, cat, mid
        for team_name in teams:
            self.add_item(TeamButton(team_name))

class TeamButton(discord.ui.Button):
    def __init__(self, team_name):
        super().__init__(label=team_name, style=discord.ButtonStyle.primary)
        self.team_name = team_name

    async def callback(self, interaction: discord.Interaction):
        view_parent = self.view
        m_data = vault.load(MATCH_CORE)
        m = next(i for i in m_data[view_parent.cat] if i["id"] == view_parent.mid)
        tx_id = f"DRD-{uuid.uuid4().hex[:10].upper()}"
        
        body = (
            f"### {S_GOLD} LIVE MARKET BROADCAST | ID: {tx_id}\n\n"
            f"> **STRATEGIST:** {interaction.user.mention}\n\n"
            f"> **FIXTURE:** {m['teams']}\n\n"
            f"> **STAKE:** {view_parent.amt} RBX\n\n"
            f"> **PRED:** {self.team_name.upper()}\n\n"
            f"> **LOCK-IN:** {m['discord_time']}\n\n"
            f"{L_DIV}\n\n"
            f"### {S_GOLD} ORACLE INTELLIGENCE REPORT\n\n"
            f"**VENUE:** {m['venue']} | **REF:** {m['ref']}\n\n"
            f"**ENVIRONMENT:** {m['weather']} | **PROBABILITY:** {m['win_prob']}\n\n"
            f"**ORACLE INTEL:**\n"
            f"*{m['intel']}*\n\n"
            f"{L_DIV}\n\n"
            f"**ORACLE MULTIPLIER:** x{m['mult']} | **ESTIMATED POT:** {int(view_parent.amt * m['mult'])} RBX\n\n"
            f"**STATUS:** ESCROW OPEN - AWAITING CHALLENGER."
        )

        # Save to your Database
        data = vault.load(DATA_CORE)
        data["market_active"][tx_id] = {
            "creator": interaction.user.id, "amt": view_parent.amt, 
            "match": m['teams'], "pred": self.team_name.upper(),
            "status": "OPEN", "mult": m['mult']
        }
        vault.save(DATA_CORE, data)

        # 1. Clear the ephemeral choosing message
        await interaction.response.edit_message(content=f"✅ **Position Locked: {self.team_name}**", embed=None, view=None)
        
        # 2. Deploy to the public channel
        challenge_view = DreadnoughtChallengeView(tx_id, view_parent.amt)
        embed = DreadnoughtUI.embed(f"MARKET OPEN: {m['teams']}", body, color=0xFFD700)
        embed.set_image(url=m['image']) 
        
        await interaction.channel.send(embed=embed, view=challenge_view)
        
class MarketSelect(discord.ui.Select):
    def __init__(self, category, amount):
        # Store these so they can be used in the callback later
        self.cat = category
        self.amt = amount
        
        options = []
        # Load fixtures based on the category (e.g., 'UFC', 'NBA')
        fixtures = vault.load(MATCH_CORE).get(category, [])
        
        for m in fixtures:
            options.append(discord.SelectOption(
                label=f"{m['teams']}", 
                description=f"MULT: x{m['mult']} | {m['win_prob']}", 
                value=m["id"]
            ))

        # FIXED: Using keyword arguments (placeholder= and options=) to prevent TypeError
        super().__init__(placeholder="SELECT MARKET FIXTURE...", options=options)

    async def callback(self, interaction: discord.Interaction):
        m_data = vault.load(MATCH_CORE)
        # Find the specific match details using the ID from the dropdown selection
        m = next(i for i in m_data[self.cat] if i["id"] == self.values[0])
        
        # Split the team names for the buttons
        team_list = m['teams'].split(" vs ")
        
        embed = discord.Embed(
            title="⚔️ SELECT YOUR VICTOR",
            description=(
                f"### {S_GOLD} MARKET DATA ACQUIRED\n"
                f"You are entering a position for **{m['teams']}**.\n\n"
                f" \n"
                f"⬇️\n"
                f" \n"
                f"**Click the team below that you predict will win this wager.**"
            ),
            color=0x2F3136
        )
        
        # Pass the amount, category, match ID, and team names to the Button View
        view = TeamChoiceView(self.amt, self.cat, m['id'], team_list)
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)
        
        # Send the team buttons
        view = TeamChoiceView(self.amt, self.cat, m['id'], team_list)
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)

class CrackCodeView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None) # Persistent event

    @discord.ui.button(label="REVEAL DATA FRAGMENT", style=discord.ButtonStyle.secondary, emoji="🔐")
    async def reveal(self, interaction: discord.Interaction, button: discord.ui.Button):
        # This is where your invite-tracking logic would go
        # For now, it provides the tactical feedback to the user
        await interaction.response.send_message(
            f"### {S_GOLD} ACCESS DENIED: INSUFFICIENT CLEARANCE\n"
            f"> **REQUIRED:** 5 RECRUITED STRATEGISTS (INVITES)\n"
            f"> **CURRENT:** 0/5\n"
            f"{L_DIV}\n"
            f"Generate your unique referral link via the command menu to proceed.",
            ephemeral=True
        )

class PurgeUserModal(discord.ui.Modal):
    def __init__(self, purge_type: str):
        # Title of the form box
        super().__init__(title=f"Delete {purge_type.title()}")
        self.purge_type = purge_type

        # Form Box 1: Ask for the User ID
        self.user_id_input = discord.ui.TextInput(
            label="User ID",
            placeholder="Type or paste the User ID here... (Leave blank for all users)",
            required=False,
            max_length=25
        )
        self.add_item(self.user_id_input)

        # Form Box 2: Ask for the message count limit
        self.amount_input = discord.ui.TextInput(
            label="How many messages to check?",
            placeholder="Default is 100...",
            default="100",
            required=False,
            max_length=4
        )
        self.add_item(self.amount_input)

    async def on_submit(self, interaction: discord.Interaction):
        # We check the staff role again inside the form for full safety
        staff_role = interaction.guild.get_role(STAFF_ROLE_ID)
        if staff_role not in interaction.user.roles:
            error_permissions = discord.Embed(
                title="❌ NO PERMISSION",
                description="You do not have the required staff role to run this.",
                color=COLOR_RED
            )
            return await interaction.response.send_message(embed=error_permissions, ephemeral=True)

        await interaction.response.defer(ephemeral=True)
        
        # Turn the limit input into a real number
        try:
            limit = int(self.amount_input.value) if self.amount_input.value else 100
            if limit > 500:
                limit = 500
        except ValueError:
            limit = 100

        # Turn the user ID input into a real number
        target_id = None
        if self.user_id_input.value:
            try:
                target_id = int(self.user_id_input.value.strip())
            except ValueError:
                error_embed = discord.Embed(
                    title="❌ WRONG USER ID",
                    description="The User ID must only contain numbers.",
                    color=COLOR_RED
                )
                return await interaction.followup.send(embed=error_embed, ephemeral=True)

        # This filter chooses which messages to delete
        def check_message(msg: discord.Message) -> bool:
            # Filter by User ID if given
            if target_id and msg.author.id != target_id:
                return False
                
            # Filter by Type
            if self.purge_type == "messages":
                return True
                
            elif self.purge_type == "images":
                has_file_image = any(att.width for att in msg.attachments)
                has_embed_image = any(emb.image or emb.thumbnail for emb in msg.embeds)
                return has_file_image or has_embed_image
                
            elif self.purge_type == "links":
                url_pattern = re.compile(r'https?://\S+')
                return bool(url_pattern.search(msg.content))
                
            return False

        # Run the delete process
        try:
            deleted = await interaction.channel.purge(limit=limit, check=check_message)
            
            target_mention = f"<@{target_id}>" if target_id else "Everyone"
            success_embed = discord.Embed(
                title="🧹 CLEAN UP COMPLETE",
                description=f"Successfully deleted the matching items from chat.\n\n"
                            f"**📊 DETAILS:**\n"
                            f"• **Target User:** {target_mention}\n"
                            f"• **Type Deleted:** `{self.purge_type.upper()}`\n"
                            f"• **Total Deleted:** `{len(deleted)}` messages\n"
                            f"{LINE_BREAK}",
                color=COLOR_GREEN
            )
            await interaction.followup.send(embed=success_embed, ephemeral=True)
        except Exception as e:
            err_embed = discord.Embed(
                title="❌ ERROR",
                description=f"Something went wrong while trying to delete:\n```py\n{e}\n```",
                color=COLOR_RED
            )
            await interaction.followup.send(embed=err_embed, ephemeral=True)

# --- THE BUTTON PANEL ---
class PurgeControlView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=60)

    # Helper function to check if the button clicker is staff
    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        staff_role = interaction.guild.get_role(STAFF_ROLE_ID)
        if staff_role not in interaction.user.roles:
            error_permissions = discord.Embed(
                title="❌ NO PERMISSION",
                description="You do not have the required staff role to click these buttons.",
                color=COLOR_RED
            )
            await interaction.response.send_message(embed=error_permissions, ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Purge Messages", style=discord.ButtonStyle.secondary, emoji="💬")
    async def purge_all_messages(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(PurgeUserModal(purge_type="messages"))

    @discord.ui.button(label="Purge Images Only", style=discord.ButtonStyle.primary, emoji="🖼️")
    async def purge_images(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(PurgeUserModal(purge_type="images"))

    @discord.ui.button(label="Purge Links Only", style=discord.ButtonStyle.success, emoji="🔗")
    async def purge_links(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(PurgeUserModal(purge_type="links"))

class DreadnoughtChallengeView(discord.ui.View):
    def __init__(self, tid, amt):
        super().__init__(timeout=None)
        self.tid, self.amt = tid, amt

    @discord.ui.button(label="ACCEPT CHALLENGE", style=discord.ButtonStyle.secondary)
    async def join(self, interaction: discord.Interaction, button: discord.ui.Button):
        data = vault.load(DATA_CORE)
        w = data["market_active"].get(self.tid)
        
        if not w or w["status"] != "OPEN": 
            return await interaction.response.send_message("MARKET CLOSED.", ephemeral=True)
        if interaction.user.id == w["creator"]: 
            return await interaction.response.send_message("CANNOT MATCH OWN POSITION.", ephemeral=True)

        u = vault.get_user(interaction.user.id)
        if u["bal"] < self.amt: 
            return await interaction.response.send_message("INSUFFICIENT ASSETS.", ephemeral=True)

        # Process the transaction
        vault.update_user(w["creator"], w.get("c_name", f"User_{w['creator']}"), -self.amt)
        vault.update_user(interaction.user.id, interaction.user.name, -self.amt)
        
        w["opponent"] = interaction.user.id
        w["o_name"] = interaction.user.name
        w["status"] = "LOCKED"
        vault.save(DATA_CORE, data)

        for item in self.children: 
            item.disabled = True
        
        res_body = (
            f"### {S_GOLD} ESCROW SEALED | ID: {self.tid}\n\n"
            f"{L_DIV}\n\n"
            f"**CHALLENGER:** {interaction.user.mention}\n\n"
            f"**TOTAL ESCROW:** {self.amt * 2} RBX\n\n"
            f"**STATUS:** ASSETS LOCKED IN IMPERIAL VAULT.\n\n"
            f"AWAITING ADMIN RESOLUTION."
        )
        
        embed = DreadnoughtUI.embed("ESCROW SEALED", res_body, color=0xFFD700)
        # Keep the match image visible
        if "image" in w:
            embed.set_image(url=w["image"])
            
        await interaction.response.edit_message(embed=embed, view=self)

class InviteRewardHub(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.select(
        placeholder="💠 SELECT A GAME CATEGORY TO VIEW REWARDS...",
        options=[
            discord.SelectOption(label="Boost Rewards", emoji="🚀", value="boost"),
            discord.SelectOption(label="Rivals", emoji="🔫", value="rivals"),
            discord.SelectOption(label="Steal a Brainrot", emoji="🧠", value="brainrot"),
            discord.SelectOption(label="Pet Simulator 99", emoji="🐾", value="ps99"),
            discord.SelectOption(label="JJS", emoji="⚔️", value="jjs"),
            discord.SelectOption(label="Blox Fruits", emoji="🍇", value="blox"),
            discord.SelectOption(label="Adopt Me", emoji="🐶", value="adopt"),
        ]
    )
    async def select_callback(self, interaction: discord.Interaction, select: discord.ui.Select):
        game = select.values[0]
        embeds = []

        # --- 1. BOOST REWARDS ---
        if game == "boost":
            e1 = discord.Embed(title="🚀 SERVER BOOSTER PERKS", color=PURPLE_SIDEBAR)
            e1.description = (
                "Boosting the server helps us unlock better perks, improve quality, and support the community. "
                "To thank our boosters, we offer a monthly reward for anyone keeping an active boost.\n\n"
                "**What Do Boosters Get?**\n"
                "1 Server Boost = 50 robux (per month)\n"
                "Keep your boost active to continue receiving rewards.\n"
                "2 Server Boost = 100 robux\n"
                "• Robux\n"
                "• Server Booster role\n"
                "• +1 extra entry in giveways\n\n"
                "**How to Claim:**\n"
                "Head to⁠ #〈〉ticket-center and open a “Boost Reward” ticket with proof of your boost. "
                "**Why Boost?**\n"
                "Boosting upgrades server quality, unlocks perks, and supports future events and giveaways. "
                "If you have questions, ask in ⁠unknown, we’ll try our best to get to you asap! Thanks for supporting the server!\n\n"
                "**Server Booster Perks**\n"
                "Boosting the server unlocks exclusive benefits and helps support the community.\n"
                "As a thank-you, Server Boosters receive special perks designed to make their experience even better.\n"
                "• **Priority Support:** Skip the ticket queue and get faster assistance from staff.\n"
                "• **Extra Giveaway Power:** Receive double votes / entries in giveaways.\n"
                "• **:Booster2: Booster Recognition:** Exclusive Server Booster role and special recognition in the server.\n"
                "• **Activity Reward:** Server Boosters who reach 1,000 messages receive 100 Robux as a bonus reward.\n"
                "• **Personal Role:** Get a personalized role with the gradient effect and a custom icon!\n\n"
                "Supporting the server helps us grow, improve quality, and host more events.\n"
                "Thank you to all our boosters for keeping the community alive"
            )
            e1.set_image(url="https://i.postimg.cc/zX5mnnsd/dscvsdvevevg.png")
            embeds.append(e1)

        # --- 2. RIVALS ---
        elif game == "rivals":
            e1 = discord.Embed(title="🔫 RIVALS - ALL SKIN CASES 13 INVITES", color=GREY_SIDEBAR)
            e1.description = "If you want to buy mutiple at once, make a TICKET and we can discuss the prices etc."
            e1.set_image(url="https://i.postimg.cc/85k4xNqx/Screenshot-2026-04-11-144312.png")
            
            e2 = discord.Embed(title="🔑 KEYS", color=GREY_SIDEBAR)
            e2.description = "-Key Bundle 3 INVITES\n-Mega Key Bundle 10 INVITES\n-Super Key Bundle 23 INVITES"
            e2.set_image(url="https://i.postimg.cc/FzdyQRGC/Screenshot-2026-04-11-144648.png")

            e3 = discord.Embed(title="🛡️ EXTRAS", color=GREY_SIDEBAR)
            e3.description = "-Medkit Bundle 13 INVITES\n-Pixel Skin 28 INVITES\n-Starter Bundle 3 INVITES\nANYTHING IN DAILY UNDER 500 RBX IS INCLUDED TOO"
            e3.set_image(url="https://i.postimg.cc/43fStDJJ/Screenshot-2026-04-11-150900.png")
            
            e4 = discord.Embed(color=GREY_SIDEBAR).set_image(url="https://i.postimg.cc/R0SDfkMV/Screenshot-2026-04-11-150333.png")
            e5 = discord.Embed(color=GREY_SIDEBAR).set_image(url="https://i.postimg.cc/fbzrXGwR/Screenshot-2026-04-11-150936.png")
            e6 = discord.Embed(color=GREY_SIDEBAR).set_image(url="https://i.postimg.cc/TYkLfmp9/dfdsfx.png")
            embeds.extend([e1, e2, e3, e4, e5, e6])

        # --- 3. STEAL A BRAINROT ---
        elif game == "brainrot":
            e1 = discord.Embed(title="🧠 STEAL A BRAINROT GAMEPASSES", color=GREY_SIDEBAR)
            e1.description = "-Blackhole Slap 10 INVITES\n-Flying Carpet 20 INVITES\n-VIP (Most Popular) 25 INVITES"
            e1.set_image(url="https://i.postimg.cc/tRvpgzNY/Screenshot-2026-04-11-151749.png")
            
            e2 = discord.Embed(color=GREY_SIDEBAR).set_image(url="https://i.postimg.cc/hPHnLPw9/Screenshot-2026-04-11-151806.png")
            e3 = discord.Embed(color=GREY_SIDEBAR).set_image(url="https://i.postimg.cc/BbF0yrPt/frerfewgeg.png")
            embeds.extend([e1, e2, e3])

        # --- 4. PS99 ---
        elif game == "ps99":
            e1 = discord.Embed(title="🐾 PS99 GAMEPASSES", color=GREY_SIDEBAR)
            e1.description = "-2 Glass Eggs 12 INVITES\n-3 Ghostly Card Packs 15 INVITES\n-1 Clan Voucher 15 INVITES"
            e1.set_image(url="https://i.postimg.cc/1XQCm27b/Screenshot-2026-04-11-154254.png")

            e2 = discord.Embed(title="🏗️ STANDS", color=GREY_SIDEBAR)
            e2.description = "-UFO Booth 20 INVITES\n-Nightfall Booth 15 INVITES\n-Police Booth 10 INVITES"
            e2.set_image(url="https://i.postimg.cc/15RBvpkK/Screenshot-2026-04-11-154559.png")

            e3 = discord.Embed(color=GREY_SIDEBAR).set_image(url="https://i.postimg.cc/Y0Npjcr1/Screenshot-2026-04-11-154320.png")
            e4 = discord.Embed(color=GREY_SIDEBAR).set_image(url="https://i.postimg.cc/90w7kQBZ/dgege.png")
            embeds.extend([e1, e2, e3, e4])

        # --- 5. JJS ---
        elif game == "jjs":
            e1 = discord.Embed(title="⚔️ JJS GAMEPASSES", color=GREY_SIDEBAR)
            e1.description = (
                "-EARLY ACCESS 15 invites\n-MORE EMOTE SLOTS 8 invites\n-CUSTOM KILL SOUND 5 invites\n"
                "-SECOND EMOTE PAGE 9 invites\n-MORE BUILD SAVES 7 invites\n-AWAKENING OUTFITS 5 invites"
            )
            e1.set_image(url="https://i.postimg.cc/1XDptzVv/Screenshot-2026-04-10-025533.png")

            e2 = discord.Embed(title="🎭 EMOTES & FLASHES", color=GREY_SIDEBAR)
            e2.description = "EMOTES- 5 invites (minimum)\nVICTORY FLASHES 5 invites"
            e2.set_image(url="https://i.postimg.cc/qvJ8J4JP/Screenshot-2026-04-10-025653.png")

            e3 = discord.Embed(color=GREY_SIDEBAR).set_image(url="https://i.postimg.cc/jj9N4fHR/Screenshot-2026-04-10-025550.png")
            e4 = discord.Embed(color=GREY_SIDEBAR).set_image(url="https://i.postimg.cc/zfm8wXyj/psd.png")
            embeds.extend([e1, e2, e3, e4])

        # --- 6. BLOX FRUITS ---
        elif game == "blox":
            e1 = discord.Embed(title="🍇 BLOX FRUITS REWARDS", color=GREY_SIDEBAR)
            e1.description = (
                " **EXP Boosts**\n"
                " 15 Minutes — 2 Invites\n"
                " 1 Hour — 5 Invites\n"
                " 6 Hours — 20 Invites\n\n"
                " **Permanent Game Passes**\n"
                " 2x Drop Chance — 15 Invites\n"
                " Fast Boats — 15 Invites\n"
                " 2x Money — 25 Invites\n"
                " 2x Mastery — 25 Invites\n\n"
                " **Products**\n"
                " Respawn Bosses — 2 Invites\n"
                " Refund Stats — 4 Invites\n"
                " Change Race — 5 Invites\n"
                " Fruit Storage — 20 Invites (Most Popular) :Golden_Star:"
            )
            e1.set_image(url="https://i.postimg.cc/W1dfNGb6/download-14.jpg")
            embeds.append(e1)

        # --- 7. ADOPT ME ---
        elif game == "adopt":
            e1 = discord.Embed(title="🐶 ADOPT ME INVITE REWARDS :04_white_hearts:", color=GREY_SIDEBAR)
            e1.description = (
                "────୨ৎ────\n"
                "7 invs~1 r pot  ♡\n"
                "20 invs~3 r pots ★\n"
                "35 invs~ 6 r pots  ࣪☾\n"
                "────୨ৎ────\n"
                "To claim make a ticket in ⁠〈🎫〉┃-ticket-center  and specify you want to claim adopt me rewards\n"
                "if you have any questions, dm @vamp (ryu lover) or @BringerDeath"
            )
            e1.set_image(url="https://i.postimg.cc/CxdLwQ8K/r32r2rr2r.png")
            embeds.append(e1)

        # FIXED LINE: Must be aligned with the starting 'if'
        await interaction.response.send_message(embeds=embeds, ephemeral=True)
# ==============================================================================
# PHASE 6: THE COMMAND SUITE & AUTOMATION
# ==============================================================================

class HistoryView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Show Change Logs", style=discord.ButtonStyle.blurple, emoji="📋")
    async def show_history(self, interaction: discord.Interaction, button: discord.ui.Button):
        data = load_history()
        
        if not data["logs"]:
            empty_embed = discord.Embed(
                title="📋 Change History",
                description="The changelog is empty.",
                color=0xFF0000
            )
            await interaction.response.edit_message(embed=empty_embed, view=self)
            return

        stats_text = "**Member Edit Tallies:**\n"
        for user_mention, count in data["user_counts"].items():
            stats_text += f"👤 {user_mention} ➔ Moved channels **{count} time(s)**\n"

        log_text = "\n**Recent Activity:**\n"
        for log in data["logs"][-5:]:
            # Clean fallback for channel tags
            if "id" in log:
                channel_display = f"<#{log['id']}>"
            else:
                channel_display = f"#{log.get('name', 'Unknown Channel')}"

            log_text += (
                f"• **Channel:** {channel_display}\n"
                f"  ↳ Moved By: {log['mover']}\n"
                f"  ↳ Category: `{log['old_cat']}` ➔ `{log['new_cat']}`\n"
                f"  ↳ Time: {log['time']}\n\n"
            )

        history_embed = discord.Embed(
            title="📋 change logs",
            description=f"{stats_text}\n━━━━━━━━━━━━━━━━━━\n{log_text}",
            color=0xFF0000
        )
        await interaction.response.edit_message(embed=history_embed, view=self)

class ZenithNeuralStorage:
    def __init__(self):
        """Initializes the high-capacity storage buffer for multi-session data persistence."""
        self.session_data_logs = deque(maxlen=5000)
        self.total_payout_pool = 0
        self.verified_scans = 0
        self.system_start_time = time.time()
        self.security_breach_logs = []
        self.global_user_stats = {}
        self.node_integrity_history = []
        self.packet_analysis_cache = {}

    def record_event(self, target, count, payout, user_id):
        """Records every detail of a completed audit session for historical analysis."""
        session_id = f"Z-ULTRA-{random.randint(1000000, 9999999)}"
        entry = {
            "timestamp": str(datetime.datetime.now()),
            "subject_name": str(target),
            "subject_id": user_id,
            "valid_invites": count,
            "calculated_robux": payout,
            "session_id": session_id,
            "integrity_score": random.randint(95, 100),
            "verification_status": "CERTIFIED_ZENITH"
        }
        self.session_data_logs.append(entry)
        self.total_payout_pool += payout
        self.verified_scans += 1
        
        # Record specific user stats for the re-check database
        self.global_user_stats[user_id] = {
            "last_scan": str(datetime.datetime.now()),
            "total_verified": self.global_user_stats.get(user_id, {}).get("total_verified", 0) + count
        }

    def get_uptime_descriptive(self):
        """Calculates exact operational uptime with millisecond-level precision."""
        delta = time.time() - self.system_start_time
        days, remainder = divmod(int(delta), 86400)
        hours, remainder = divmod(remainder, 3600)
        minutes, seconds = divmod(remainder, 60)
        return f"{days} Days, {hours} Hours, {minutes} Minutes, {seconds} Seconds"

    def get_system_health_report(self):
        """Generates a complex health matrix based on simulated core temperatures and load."""
        temp = random.uniform(31.2, 38.9)
        latency = random.randint(8, 22)
        load = random.uniform(0.5, 3.4)
        return {
            "temp": f"{temp:.2f}°C",
            "latency": f"{latency}ms",
            "status": "STABLE_EXCELLENT",
            "load": f"{load:.2f}%",
            "memory": f"{random.randint(256, 1024)}MB/4096MB"
        }

storage_engine = ZenithNeuralStorage()

# --- [ SECTION 3: EXTENDED UTILITY ARCHITECTURE ] ---

def calculate_payout(valid_invites):
    """Calculates the total Robux compensation based on the imperial exchange rate."""
    return valid_invites * ROBUX_RATE

def get_risk_level(age_days, rejoin_count=1):
    """Analyzes account maturity and rejoins to determine safety levels."""
    if rejoin_count >= 2:
        return "🚨 [REJECTED] - DUPLICATE REJOINS DETECTED"
    if rejoin_count == 1:
        if age_days < 15: return "🚨 [CRITICAL_RISK] - NO ACCESS"
        if age_days < 30: return "🔴 [HIGH_RISK] - NEW USER DETECTED"
        if age_days < 90: return "🟡 [MEDIUM_RISK] - NEEDS A CHECK"
    return "🟢 [LOW_RISK] - VERIFIED SAFE"

def format_time_ago(days):
    """Converts raw integer days into a high-detail temporal string for descriptive manifests."""
    if days > 365:
        years = days // 365
        remaining_days = days % 365
        months = remaining_days // 30
        return f"{years} Years, {months} Months, {remaining_days % 30} Days"
    if days > 30:
        months = days // 30
        return f"{months} Months ({days} Days total)"
    return f"{days} Total Days since creation"

def generate_security_hash(uid):
    """Creates a fake high-level encrypted hash for visual security theater."""
    return f"ZEN-X-{hash(str(uid)) % 100000000:09x}".upper()

def get_integrity_visual(percent):
    """Generates a dynamic visual bar for system integrity checks."""
    filled = int(percent / 5)
    return "█" * filled + "░" * (20 - filled)

def get_neural_reputation(user):
    """Calculates a descriptive 'Reputation Score' based on ID age and account length."""
    score = (user.id % 1000) / 10
    if score > 85: return "💎 Checking.."
    if score > 60: return "✨ Checking"
    if score > 30: return "🔘 Checking.."
    return "⚠️ Checking.."

async def check_falcon_rejoins(guild: discord.Guild, user_id: int):
    """Checks the target channel history with a lightweight historical limit for instant updates."""
    channel = guild.get_channel(TARGET_CHANNEL_ID)
    if not channel:
        return 1
        
    rejoins = 0
    async for message in channel.history(limit=1500):
        if message.author.id == FALCON_BOT_ID:
            if str(user_id) in message.content or (message.mentions and any(m.id == user_id for m in message.mentions)):
                if "join" in message.content.lower() or "rejoin" in message.content.lower():
                    rejoins += 1
                        
    return max(1, rejoins)

async def generate_massive_log_file(results, target):
    """Builds an extremely detailed .txt manifest for external verification."""
    content = f"--- RBX AUDIT ---\n"
    content += f"VERSION: {SYSTEM_VERSION}\n"
    content += f"GENERATION_TIME: {datetime.datetime.now()}\n"
    content += f"IDENTIFIER: {target.name} (UID: {target.id})\n"
    content += f"</>: </>\n"
    content += f"{'='*70}\n\n"
    for i, r in enumerate(results):
        v = "PASSED_AUDIT" if r['valid'] else "DENIED_LOGIC"
        rejoins = r.get('rejoin_count', 1)
        content += f"IDENTIFIER_TAG [{i+1}] USER: {r['user'].name} | ID: {r['user'].id}\n"
        content += f"    ┣ STATUS: {v}\n"
        content += f"    ┣ AGE_STATUS: {r['age']} Days\n"
        content += f"    ┣ ROLE_VALIDATION: {'TRUE' if r['role'] else 'FALSE'}\n"
        content += f"    ┣ SERVER_JOINS: {rejoins} times\n"
        content += f"    ┗ RISK_LEVEL: {get_risk_level(r['age'], rejoins)}\n\n"
    content += f"\n--- END OF MANIFEST ---\n"
    return content

# --- [ SECTION 4: THE LIVE RE-CHECK ENGINE ] ---

class ZenithReCheckSelect(discord.ui.Select):
    def __init__(self, visible_results, target):
        options = []
        self.results = visible_results  
        self.target = target            
        
        for r in visible_results[:25]: 
            options.append(discord.SelectOption(
                label=f"Re-Check: {r['user'].name}",
                value=str(r['user'].id),
                description=f"ID: {r['user'].id} | Age: {r['age']}d",
                emoji="🔄"
            ))
        super().__init__(placeholder="💠 SELECT MEMBER FROM THIS PAGE...", options=options)

    async def callback(self, interaction: discord.Interaction):
        selected_id = int(self.values[0])
        user_data = next((r for r in self.results if r['user'].id == selected_id), None)
        
        if not user_data:
            return await interaction.response.send_message("❌ [ERROR]: User not found in saved list.", ephemeral=True)

        load_embed = discord.Embed(title="🌀 STARTING LIVE RE-CHECK", color=GRAY_COLOR)
        load_embed.set_thumbnail(url=user_data['user'].display_avatar.url)
        load_embed.description = f"**Target User:** {user_data['user'].mention}\n**Reason:** Manual check asked."
        await interaction.response.send_message(embed=load_embed, ephemeral=True)

        rejoin_count = await check_falcon_rejoins(interaction.guild, selected_id)
        user_data['rejoin_count'] = rejoin_count
        
        # Recalculate validity instantly upon manual re-check using the 2-rejoin failure constraint
        mem = interaction.guild.get_member(selected_id)
        auth = any(r.id == ROLE_ID_NEEDED for r in mem.roles) if mem else False
        user_data['valid'] = (user_data['age'] >= 15 and auth and rejoin_count < 2)

        await asyncio.sleep(1.5)
        
        recheck_embed = discord.Embed(title="✅ LIVE RE-CHECK: DONE", color=PINK_COLOR)
        recheck_embed.set_thumbnail(url=user_data['user'].display_avatar.url)
        
        desc_body = (
            f"**User Info:** {user_data['user'].name}\n"
            f"> `User ID:` **{user_data['user'].id}**\n"
            f"> `Account Age:` **{format_time_ago(user_data['age'])}**\n"
            f"> `Safety Level:` **{get_risk_level(user_data['age'], rejoin_count)}**\n"
            f"> `Status Rating:` **{get_neural_reputation(user_data['user'])}**\n"
            f"> `Server Joins:` **{rejoin_count} times**\n" 
            f"> `Check Status:` **{'PASSED' if user_data['valid'] else 'FAILED'}**\n"
            f"{LINE_BREAK}\n"
            f"**RAW USER DATA:**\n"
            f"```yaml\n"
            f"Code_ID: {generate_security_hash(user_data['user'].id)}\n"
            f"Role_OK: {user_data['role']}\n"
            f"Created: {user_data['user'].created_at.strftime('%Y-%m-%d')}\n"
            f"Result: {'SUCCESS' if user_data['valid'] else 'REJECTED'}\n"
            f"```\n"
            f"This user has been checked by hand."
        )
        recheck_embed.description = desc_body
        recheck_embed.set_footer(text=f"Checked at {datetime.datetime.now().strftime('%H:%M:%S')}", icon_url=self.target.display_avatar.url)
        
        await interaction.edit_original_response(embed=recheck_embed)

class ZenithReCheckView(discord.ui.View):
    def __init__(self, all_results, target, current_page, per_page):
        super().__init__(timeout=300)
        start = current_page * per_page
        end = start + per_page
        visible_chunk = all_results[start:end]
        self.add_item(ZenithReCheckSelect(visible_chunk, target))

# --- [ SECTION 5: ADVANCED DASHBOARD VIEW ] ---

class ZenithManifestActions(discord.ui.View):
    def __init__(self, session_data, target_user, channel_id):
        super().__init__(timeout=None)
        self.session_data = session_data
        self.target = target_user
        self.channel_id = channel_id

    @discord.ui.button(label="📊 Summary", style=discord.ButtonStyle.secondary, emoji="📈", custom_id="zenith:analytics")
    async def analytics_callback(self, interaction: discord.Interaction, button: discord.ui.Button):
        total = len(self.session_data)
        valid = sum(1 for r in self.session_data if r['valid'])
        
        embed = discord.Embed(title="🛰️ RBX: USER DATA CHECK", color=PINK_COLOR)
        embed.set_thumbnail(url=self.target.display_avatar.url)
        embed.description = (
            f"**📡 Checking Member:** {self.target.mention}\n"
            f"**📊 TOTAL USERS:** `{total}` Found\n"
            f"**✅ VALID USERS:** `{valid}` Matches Found\n"
            f"**💰 ROBUX:** `{calculate_payout(valid)} Robux` Total\n"
            f"**🛡️ MATCH RATE:** `{(valid/total*100) if total > 0 else 0:.2f}% Safe`\n"
            f"{LINE_BREAK}\n"
            f"**MORE INFO:**\n"
            f"┣ Average Account Age: `{int(sum(r['age'] for r in self.session_data)/total) if total > 0 else 0} Days`\n"
            f"┣ Page Style: `Full Server Scan`\n"
            f"┣ Data Connection: `GOOD`\n"
            f"┗ Check Code: `{generate_security_hash(self.target.id)}`"
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @discord.ui.button(label="🧬 DEEP SCAN", style=discord.ButtonStyle.secondary, emoji="🔍", custom_id="zenith:deep_scan")
    async def deep_scan_callback(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = discord.Embed(title="🧬 DEEP SCAN", color=GRAY_COLOR)
        embed.set_author(name=f"User: {self.target.name}", icon_url=self.target.display_avatar.url)
        
        risk_counts = {"High": 0, "Med": 0, "Low": 0}
        for r in self.session_data:
            rejoins = r.get('rejoin_count', 1)
            lvl = get_risk_level(r['age'], rejoins)
            if "CRITICAL" in lvl or "HIGH" in lvl or "REJECTED" in lvl: risk_counts["High"] += 1
            elif "MEDIUM" in lvl: risk_counts["Med"] += 1
            else: risk_counts["Low"] += 1

        embed.description = (
            f"**RISK BREAKDOWN:**\n"
            f"┣ Bad/New Invites: `{risk_counts['High']}`\n"
            f"┣ Medium Risk/Needs Re-Check: `{risk_counts['Med']}`\n"
            f"┗ Safe/Good Invites: `{risk_counts['Low']}`\n\n"
            f"**FINAL CHOICE:**\n"
            f"This list looks **{'SAFE' if risk_counts['High'] < 2 else 'RISKY'}**. "
            f"All good entries have been matched to keep everything correct for: {self.target.name}."
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @discord.ui.button(label="🔄 LIVE RE-CHECK", style=discord.ButtonStyle.primary, emoji="♻️", custom_id="zenith:recheck")
    async def recheck_callback(self, interaction: discord.Interaction, button: discord.ui.Button):
        current_page = getattr(self, "current_page", 0)
        per_page = getattr(self, "per_page", 5) 

        embed = discord.Embed(title="♻️ STARTING LIVE RE-CHECK", color=PURPLE_SYSTEM)
        embed.description = (
            f"Showing users from **Page {current_page + 1}**. "
            f"Pick a user below to run a manual lookup check."
        )
        
        data_source = getattr(self, "session_data", getattr(self, "results", []))
        
        view = ZenithReCheckView(data_source, self.target, current_page, per_page)
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)

    @discord.ui.button(label="📋 COPY USERS", style=discord.ButtonStyle.success, custom_id="zenith:copy_users")
    async def copy_users_callback(self, interaction: discord.Interaction, button: discord.ui.Button):
        verified_members = [r for r in self.session_data if r.get('valid') == True]
        
        if not verified_members:
            return await interaction.response.send_message(
                content="❌ **No good users found in this list.**", 
                ephemeral=True
            )
            
        desktop_lines = []
        mobile_ids = []
        
        for index, member_data in enumerate(verified_members, start=1):
            user_obj = member_data.get('user')
            if user_obj:
                user_id = user_obj.id
            else:
                user_id = member_data.get('subject_id')
                
            if not user_id:
                continue
                
            desktop_lines.append(f"**[{index}]** <@{user_id}> ➔ `{user_id}`")
            mobile_ids.append(str(user_id))
            
        desktop_payload = "\n".join(desktop_lines)
        mobile_payload = ", ".join([f"`{uid}`" for uid in mobile_ids])
        
        copy_embed = discord.Embed(title="📋 COPY USERS", color=0x00FF00)
        copy_embed.description = (
            f"### 🖥️ COMPUTER COPY (TAP TO SELECTION MENTIONS):\n"
            f"{desktop_payload}\n\n"
            f"--- \n\n"
            f"### 📱 PHONE COPY (TAP CODE BLOCK TO COPY ID):\n"
            f"{mobile_payload}\n\n"
            f"ℹ️ *Copying the computer lines above and pasting them into any chat will keep user mentions working.*"
        )
        
        if len(copy_embed.description) > 3900:
            copy_embed.description = copy_embed.description[:3800] + "\n\n... [TEXT TOO LONG: CUT SHORT]"
            
        await interaction.response.send_message(embed=copy_embed, ephemeral=True)

    @discord.ui.button(label="📁 EXPORT LOGS", style=discord.ButtonStyle.success, emoji="📥", custom_id="zenith:export")
    async def export_callback(self, interaction: discord.Interaction, button: discord.ui.Button):
        log_content = await generate_massive_log_file(self.session_data, self.target)
        file = discord.File(io.BytesIO(log_content.encode()), filename=f"Zenith_Audit_Log_{self.target.id}.txt")
        await interaction.response.send_message("💠 **The user log has been built and is ready to download.**", file=file, ephemeral=True)

# --- [ INTERACTIVE OUTPUT MANIFEST PAGINATION ENGINE ] ---

class ZenithPaginationView(discord.ui.View):
    def __init__(self, results, target, channel_id):
        super().__init__(timeout=1800)
        self.results = results
        self.target = target
        self.channel_id = channel_id
        self.per_page = 5 
        self.current_page = 0
        self.total_pages = math.ceil(len(self.results) / self.per_page) if results else 1
        
    def create_page_embed(self):
        hits = sum(1 for r in self.results if r['valid'])
        robux = calculate_payout(hits)
        
        embed = discord.Embed(title="⚜️ FINAL REPORT", color=WHITE_COLOR)
        embed.description = (
            f"**Main User Checked:** {self.target.mention}\n"
            f"**Current Page Location:** `Page {self.current_page + 1}/{self.total_pages}`\n"
            f"**Status Info:** `CHECK COMPLETED AND SIGNED`"
        )
        embed.set_thumbnail(url=self.target.display_avatar.url)
        
        start = self.current_page * self.per_page
        end = start + self.per_page
        chunk = self.results[start:end]
        
        log_txt = ""
        for i, r in enumerate(chunk, start=start+1):
            status = "✅ `GOOD_USER`" if r['valid'] else "❌ `BAD_USER`"
            rejoins = r.get('rejoin_count', 1)
            risk = get_risk_level(r['age'], rejoins)
            log_txt += (
                f"**[{i}]** {status}\n"
                f"┣ **User:** {r['user'].name} ({r['user'].mention})\n"
                f"┣ **ID Number:** `{r['user'].id}`\n"
                f"┣ **Account Age:** `{format_time_ago(r['age'])}`\n"
                f"┣ **Server Joins:** `{rejoins} times`\n" 
                f"┗ **Risk Level:** `{risk}`\n\n"
            )
            
        if len(log_txt) > 1020:
            log_txt = log_txt[:1017] + "..."

        embed.add_field(name="📜 INVITES LOG", value=log_txt or "NO_DATA", inline=False)
        
        embed.add_field(name="📈 SUMMARY", value=(
            f"┣ **Total Checked Profiles:** `{len(self.results)}` Users\n"
            f"┣ **Good Invites:** `{hits}` Safe Users\n"
            f"┣ **Total Robux (20rbx/1inv):** `{robux} Robux` Total\n"
            f"┗ **Final Choice:** `{'DONE_SUCCESS' if hits >= 1 else 'REJECTED_EMPTY'}`"
        ))
        return embed

    @discord.ui.button(label="◀ BACK", style=discord.ButtonStyle.grey, custom_id="zenith:prev_page")
    async def prev_page_callback(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.current_page > 0:
            self.current_page -= 1
            await interaction.response.edit_message(embed=self.create_page_embed(), view=self)
        else:
            await interaction.response.send_message("📌 This is the first page.", ephemeral=True)

    @discord.ui.button(label="NEXT ▶", style=discord.ButtonStyle.grey, custom_id="zenith:next_page")
    async def next_page_callback(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.current_page < self.total_pages - 1:
            self.current_page += 1
            await interaction.response.edit_message(embed=self.create_page_embed(), view=self)
        else:
            await interaction.response.send_message("📌 This is the last page.", ephemeral=True)

# --- [ HIGH-OPTIMIZATION GLOBAL SCOUR ENGINE ] ---

async def execute_zenith_scour(channel, uids, session):
    """Optimized validation engine. Pre-scans channel history once to prevent lags."""
    manifest = []
    rejoin_map = {}
    
    tracking_channel = channel.guild.get_channel(TARGET_CHANNEL_ID)
    
    if tracking_channel:
        target_uids_set = {int(uid) for uid in uids}
        
        # FIXED: Limit scanning window size to stop infinite lags and instant freeze errors
        async for msg in tracking_channel.history(limit=3000):
            if msg.author.id == FALCON_BOT_ID:
                content_lower = msg.content.lower()
                if "join" in content_lower or "rejoin" in content_lower:
                    if msg.mentions:
                        for target in msg.mentions:
                            if target.id in target_uids_set:
                                rejoin_map[target.id] = rejoin_map.get(target.id, 0) + 1
                    
                    for target_id in target_uids_set:
                        if str(target_id) in msg.content:
                            if msg.mentions and any(m.id == target_id for m in msg.mentions):
                                continue
                            rejoin_map[target_id] = rejoin_map.get(target_id, 0) + 1

    for i, uid in enumerate(uids):
        try:
            u = await bot.fetch_user(int(uid))
        except: 
            continue
        
        pulse_msg = await channel.send(content=f"⚡ `PULSE_STRIKE_PHASE: {i+1}/{len(uids)}`")
        
        scour_steps = [
            ("INITIALIZING_TARGET_ANALYSIS", 50), 
            ("SYNCING_FINAL_MANIFEST", 100)
        ]
        
        for step, p in scour_steps:
            await asyncio.sleep(0.15)
            await pulse_msg.edit(content=None, embed=create_final_visual(u, p, i+1, len(uids), session, step))

        mem = channel.guild.get_member(u.id)
        age = (discord.utils.utcnow() - u.created_at).days
        auth = any(r.id == ROLE_ID_NEEDED for r in mem.roles) if mem else False
        
        join_count = max(1, rejoin_map.get(u.id, 0))
        
        # FIXED LOGIC: Must be older than 15 days, have the role, AND have LESS THAN 2 rejoins.
        is_valid = (age >= 15 and auth and join_count < 2)
        
        manifest.append({
            "user": u, 
            "valid": is_valid, 
            "age": age, 
            "role": auth,
            "rejoin_count": join_count  
        })
        
        await pulse_msg.delete()
        
    return manifest

def create_final_visual(user, p, i, total, session, label):
    bar = "█" * int(p/100 * 20) + "░" * (20 - int(p/100 * 20))
    vis = discord.Embed(title=f"🌸 SCOURING ENTITY: {user.name.upper()}", color=PINK_COLOR)
    vis.set_thumbnail(url=user.display_avatar.url)
    vis.description = (
        f"**SYSTEM OPERATION:** `{label}`\n"
        f"**REGISTRY ID:** `{user.id}`\n"
        f"**NEURAL REPUTATION:** `{get_neural_reputation(user)}`\n"
        f"**PHASE PROGRESS:** `{i}/{total}`\n\n"
        f"`{bar}` **{p}%**"
    )
    health = storage_engine.get_system_health_report()
    vis.set_footer(text=f"Core Temp: {health['temp']} | Load: {health['load']} | Sync: 99.9%")
    return vis

async def compile_zenith_manifest(channel, results, target):
    hits = sum(1 for r in results if r['valid'])
    robux = calculate_payout(hits)
    storage_engine.record_event(target.name, hits, robux, target.id)
    
    paginated_view = ZenithPaginationView(results, target, channel.id)
    dashboard_view = ZenithManifestActions(results, target, channel.id)
    for dashboard_item in dashboard_view.children:
        paginated_view.add_item(dashboard_item)
        
    first_embed = paginated_view.create_page_embed()
    await channel.send(embed=first_embed, view=paginated_view)

    final_step = discord.Embed(title="🌸PHASE 2: INVITES EVIDENCE", color=PINK_COLOR)
    final_step.set_thumbnail(url=bot.user.display_avatar.url)
    final_step.description = (
        f"The verification for {target.mention} is now 100% complete and double-verified.\n\n"
        "**REQUIRED FINAL ACTIONS:**\n"
        "To finalize the transaction, please upload a screenshot of the invited members and "
        "your interactions with the verified members listed in the Audit summary above to this ticket."
    )
    final_step.set_image(url="https://i.postimg.cc/3Rr9051s/download.jpg") 
    await channel.send(embed=final_step)

# --- [ SYSTEM EVENT REGISTRY HANDSHAKES ] ---
async def synchronize_zenith_interaction(message):
    session = active_audits.get(message.channel.id)
    if not session: return

    if session["status"] == "INITIAL_DEPLOYMENT":
        if re.search(r'<@!?(\d+)>', message.embeds[0].description or ""):
            session.update({"status": "AWAITING_CONFIG", "first_msg": message, "last_processed_content": message.embeds[0].description})
            calib = discord.Embed(title="🌸 SIGNAL CAPTURED", color=PINK_COLOR)
            calib.set_thumbnail(url=message.guild.icon.url if message.guild.icon else None)
            calib.description = (
                "Handshake received. The Falcon signal has been detected.\n\n"
                "**⚠️ ATTENTION STAFF:**\n"
                "Select the amount of pages. **DO NOT** flip pages on the Falcon Bot until this bot gives the confirmation message. "
                "Flipping by mistake or randomly will affect.."
            )
            await message.channel.send(embed=calib, view=ImperialSetupView(session["target_id"], message.channel.id))
    
    elif session["status"] == "AWAITING_MANUAL_FLIP":
        if message.embeds[0].description != session["last_processed_content"]:
            session["last_processed_content"] = message.embeds[0].description
            await process_imperial_zenith_logic(message, session["target_id"])

async def process_imperial_zenith_logic(message, target_id):
    session = active_audits.get(message.channel.id)
    if not session: return

    session["status"] = "SCANNING_ACTIVE"
    raw_uids = re.findall(r'<@!?(\d+)>', message.embeds[0].description or "")
    sanitized_uids = [uid for uid in raw_uids if int(uid) != session["target_id"]]

    if not sanitized_uids:
        session["status"] = "AWAITING_MANUAL_FLIP"
        warn = discord.Embed(title="⚠️ REGISTRY FRAGMENT NOT FOUND", color=RED_ALERT)
        warn.description = "No members detected on this page. Please flip the Falcon signal manually to find the next batch."
        return await message.channel.send(embed=warn)

    for uid in sanitized_uids:
        if uid not in session["scanned_uids"]:
            session["scanned_uids"].append(uid)

    if session["current_page"] < session["total_pages"]:
        session["current_page"] += 1
        
        # FIXED: Instantly flip state to manual tracing so no latency delays can creep in here!
        session["status"] = "AWAITING_MANUAL_FLIP"
        
        trans = discord.Embed(title=f"🌸 PHASE {session['current_page']-1} CAPTURED", color=PINK_COLOR)
        trans.description = (
            f"**Registry Cache Depth:** Page `{session['current_page']-1}/{session['total_pages']}` Complete.\n"
            f"**CURRENT BUFFERED IDS**: `{len(session['scanned_uids'])}` Members Loaded.\n\n"
            "✅ **PAGE DATA SUCCESSFULLY INDEXED.**\n"
            "Staff, you may now safely **FLIP THE PAGE** on the Falcon Bot signal to index the next page batch.\n\n"
            "*System is currently tracking and awaiting next packet handshake update...*"
        )
        await message.channel.send(embed=trans)
    else:
        await run_global_verification_phase(message.channel, session)

async def run_global_verification_phase(channel, session):
    session["status"] = "VERIFICATION_RUNNING"
    uids_to_verify = session["scanned_uids"]
    
    start_alert = discord.Embed(title="⚡ PAGE SELECTION VIEW", color=GOLD_COLOR)
    start_alert.description = (
        f"Page Count: (`{session['total_pages']}`) have been successfully cached.\n"
        f"Accounts captured on this page: `{len(uids_to_verify)}` accounts.\n"
        "Beginning Verification..."
    )
    await channel.send(embed=start_alert)
    await asyncio.sleep(2.0)

    page_results = await execute_zenith_scour(channel, uids_to_verify, session)
    session["all_results"].extend(page_results)

    user = await bot.fetch_user(session["target_id"])
    await compile_zenith_manifest(channel, session["all_results"], user)
    if channel.id in active_audits: 
        del active_audits[channel.id]

class ImperialSetupView(discord.ui.View):
    def __init__(self, target_id, channel_id):
        super().__init__(timeout=600) 
        self.add_item(ImperialPageSelection(target_id, channel_id))
        self.add_item(ImperialExtendedPageSelection(target_id, channel_id))

class ImperialPageSelection(discord.ui.Select):
    def __init__(self, target_id, channel_id):
        self.target_id = target_id
        self.channel_id = channel_id
        options = [
            discord.SelectOption(
                label=f"Phase {i}: Scan {i} Pages", 
                value=str(i), 
                description=f"number of total pages: {i} Scan {i} number of pages.", 
                emoji="🌸"
            ) for i in range(1, 11)
        ]
        super().__init__(placeholder="💠 1 - 10 pages...", options=options)

    async def callback(self, interaction: discord.Interaction):
        session = active_audits.get(self.channel_id)
        if not session:
            return await interaction.response.send_message("❌ [CRITICAL]: SESSION_TIMEOUT - The neural link has expired.", ephemeral=True)
        
        session["total_pages"] = int(self.values[0])
        session["status"] = "SCANNING_ACTIVE"
        
        init_embed = discord.Embed(title="💠 SYSTEM SYNC: SUCCESSFUL", color=PINK_COLOR)
        init_embed.description = (
            f"**Subject:** {bot.get_user(session['target_id']).name}\n"
            f"**Scanning target parameters:** `{self.values[0]} Sequential Pages`\n"
            f"**Operational Link:** `STABLE_CONNECTION_INDEXING`"
        )
        await interaction.response.send_message(embed=init_embed, ephemeral=True)
        await process_imperial_zenith_logic(session["first_msg"], session["target_id"])

class ImperialExtendedPageSelection(discord.ui.Select):
    def __init__(self, target_id, channel_id):
        self.target_id = target_id
        self.channel_id = channel_id
        options = [
            discord.SelectOption(
                label=f"Phase {i}: Scan {i} Pages", 
                value=str(i), 
                description=f"Number of total pages: {i}. Scan {i} pages.", 
                emoji="🌸"
            ) for i in range(11, 26)
        ]
        super().__init__(placeholder="💠 11 - 25 pages..", options=options)

    async def callback(self, interaction: discord.Interaction):
        session = active_audits.get(self.channel_id)
        if not session:
            return await interaction.response.send_message("❌ [CRITICAL]: SESSION_TIMEOUT - The neural link has expired.", ephemeral=True)
        
        session["total_pages"] = int(self.values[0])
        session["status"] = "SCANNING_ACTIVE"
        
        init_embed = discord.Embed(title="💠 SYSTEM SYNC: SUCCESSFUL", color=PINK_COLOR)
        init_embed.description = (
            f"**Subject:** {bot.get_user(session['target_id']).name}\n"
            f"**Scanning target parameters:** `{self.values[0]} Sequential Pages`\n"
            f"**Operational Link:** `STABLE_CONNECTION_INDEXING`"
        )
        await interaction.response.send_message(embed=init_embed, ephemeral=True)
        await process_imperial_zenith_logic(session["first_msg"], session["target_id"])

class ScriptRequestModal(discord.ui.Modal):
    def __init__(self):
        super().__init__(title="Request a New Script")
        
        # We use explicit discord.ui.TextInput to prevent namespace import errors
        self.game_name = discord.ui.TextInput(
            label="What is the name of the game?",
            placeholder="Type game name here...",
            required=True,
            max_length=100
        )
        self.add_item(self.game_name)

    async def on_submit(self, interaction: discord.Interaction):
        # Notify the channel publicly
        await interaction.response.send_message(
            f"📥 **{interaction.user.name}** just requested a script for **{self.game_name.value}**!", 
            ephemeral=False
        )
        
        # Send a direct message to you (the developer)
        try:
            target_user = await bot.fetch_user(YOUR_USER_ID)
            dm_embed = discord.Embed(
                title="New Script Request!",
                color=discord.Color.red()
            )
            dm_embed.add_field(name="Game Name", value=self.game_name.value, inline=False)
            dm_embed.add_field(name="Requested By", value=f"{interaction.user} ({interaction.user.id})", inline=False)
            
            await target_user.send(embed=dm_embed)
        except Exception as e:
            print(f"Failed to send DM to developer (User ID: {YOUR_USER_ID}): {e}")

class ScriptDropdown(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="Grow a garden 2", description="Get scripts for Grow a garden 2"),
            discord.SelectOption(label="+1 speed keyboard escape", description="Get scripts for +1 speed keyboard escape"),
            discord.SelectOption(label="kick a lucky block", description="Get scripts for kick a lucky block"),
            discord.SelectOption(label="blade ball", description="Get scripts for blade ball"),
            discord.SelectOption(label="survive zombie arena", description="Get scripts for survive zombie arena"),
            discord.SelectOption(label="➕ Request a Script", description="Submit a game you want added")
        ]
        super().__init__(placeholder="Choose a game to see scripts...", min_values=1, max_values=1, options=options)

    async def callback(self, interaction: discord.Interaction):
        selection = self.values[0]

        # Public responses containing your data using clean markdown
        if selection == "Grow a garden 2":
            embed = discord.Embed(title="Grow a garden 2 Scripts", color=discord.Color.red())
            embed.add_field(
                name="Script 1 (Keyless)", 
                value='```lua\nloadstring(game:HttpGet("https://api.luarmor.net/files/v4/loaders/359e97f8618e9008afe5f496184ebb7c.lua"))()\n```', 
                inline=False
            )
            embed.add_field(
                name="Script 2 (Chiyo - Key Needed)", 
                value='```lua\nloadstring(game:HttpGet("https://raw.githubusercontent.com/kaisenlmao/loader/refs/heads/main/chiyo.lua"))()\n```\n**Key Link:** https://chiyodev.vercel.app/getkey', 
                inline=False
            )
            embed.add_field(
                name="Script 3 (UnknownHub - Key Needed)", 
                value='```lua\nloadstring(game:HttpGet("https://unknownhub.win/api/projects/54474b4c5d5a4f459909c4cb70e7b4f3/loader"))()\n```\n**Key Link:** https://unknownhub.win/#get-key', 
                inline=False
            )
            await interaction.response.send_message(embed=embed, ephemeral=False)

        elif selection == "+1 speed keyboard escape":
            embed = discord.Embed(title="+1 speed keyboard escape Script", color=discord.Color.red())
            embed.add_field(
                name="Script (Keyless)", 
                value='```lua\nloadstring(game:HttpGet("https://www.luxyhub.space/api/loader/luxyhub"))()\n```', 
                inline=False
            )
            await interaction.response.send_message(embed=embed, ephemeral=False)

        elif selection == "kick a lucky block":
            embed = discord.Embed(title="kick a lucky block Script", color=discord.Color.red())
            embed.add_field(
                name="Script (Chiyo - Key Needed)", 
                value='```lua\nloadstring(game:HttpGet("https://raw.githubusercontent.com/kaisenlmao/loader/refs/heads/main/chiyo.lua"))()\n```\n**Key Link:** https://chiyodev.vercel.app/getkey', 
                inline=False
            )
            await interaction.response.send_message(embed=embed, ephemeral=False)

        elif selection == "blade ball":
            embed = discord.Embed(title="blade ball Script", color=discord.Color.red())
            embed.add_field(
                name="How to get script:", 
                value="You can only obtain this script by joining their server:\n👉 https://discord.gg/zqhEDRYB55", 
                inline=False
            )
            await interaction.response.send_message(embed=embed, ephemeral=False)

        elif selection == "survive zombie arena":
            embed = discord.Embed(title="survive zombie arena Script", color=discord.Color.red())
            embed.add_field(
                name="Script (Key Needed)", 
                value='```lua\nloadstring(game:HttpGet("https://api.luarmor.net/files/v4/loaders/359e97f8618e9008afe5f496184ebb7c.lua"))()\n```\n**Key Link:** https://ajjans-hub-eta.vercel.app/getkey', 
                inline=False
            )
            await interaction.response.send_message(embed=embed, ephemeral=False)

        elif selection == "➕ Request a Script":
            # Show the modal using the exact class
            await interaction.response.send_modal(ScriptRequestModal())

class DropdownView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None) # Keeps the dropdown active indefinitely
        self.add_item(ScriptDropdown())
# --- BACKGROUND TASKS ---

@tasks.loop(seconds=30)
async def monitor_neural_integrity():
    now = time.time()
    to_delete = [cid for cid, s in active_audits.items() if now - s.get("start_time", 0) > 1200]
    for cid in to_delete:
        del active_audits[cid]

class SovereignBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=discord.Intents.all())

    async def setup_hook(self):
        self.treasury_drops.start()
        await self.tree.sync()
        print(f"### {S_GOLD} SOVEREIGN SYSTEMS ONLINE.")

    @tasks.loop(hours=12) # Runs exactly twice a day
    async def treasury_drops(self):
        await self.execute_treasury_drop()

    async def execute_treasury_drop(self):
        ch = self.get_channel(DROP_CHANNEL_ID) or await self.fetch_channel(DROP_CHANNEL_ID)
        if not ch: return

        val = random.randint(1, 20)
        embed = discord.Embed(
            title="📦 DREADNOUGHT SUPPLY DROP",
            description=(
                f"# {S_GOLD} 🔓 INCOMING ASSETS\n"
                f"{L_DIV}\n"
                f"### 💰 TREASURY YIELD: `{val} RBX`\n"
                f"### 📡 STATUS: :green_circle: ESCROW OPEN\n"
                f"{L_DIV}\n"
                f"**OPERATIONAL INTEL:**\n"
                f"A high-value asset crate has entered the sector.\n\n"
                f"**THE SWIFT PREVAIL.**"
            ),
            color=0xB8860B
        )
        embed.set_image(url="https://i.postimg.cc/wMyC59F7/erfrf4g.jpg")
        
        # Use self.user instead of bot.user inside the class
        icon = self.user.avatar.url if self.user.avatar else None
        embed.set_footer(text="SOVEREIGN TREASURY | v15.0.2", icon_url=icon)

        await ch.send(embed=embed, view=DropClaimView(val))

# --- [5] INITIALIZATION ---
# This creates the 'bot' variable so the commands below can find it
bot = SovereignBot()
@bot.tree.command(name="crack_code", description="ADMIN ONLY: Deploy the Sovereign Vault Decryption Event")
async def crack_code(interaction: discord.Interaction):
    if interaction.user.id not in ADMIN_IDS:
        return await interaction.response.send_message("❌ ACCESS DENIED.", ephemeral=True)

    event_body = (
        f"### {S_GOLD} 🔓 PROTOCOL: VAULT BREACH\n"
        f"> **OBJECTIVE:** Bypass the firewall to claim the **R$ 100** bounty.\n\n"
        f"{L_DIV}\n\n"
        f"### 📊 TREASURY DATA\n"
        f"**YIELD:** `R$ 100` | **COST:** `5 INVITES / FRAGMENT`\n\n"
        f"### 🔍 DECRYPTION STATUS\n"
        f"`[ ▓ ▓ ▓ ? ? ? ? ? ? ? ? ? ]`\n"
        f"*Status: 12% Decrypted — Firewall Active.*\n\n"
        f"{L_DIV}\n\n"
        f"**THE SWIFT PREVAIL.** Use the button below to initialize."
    )

    embed = discord.Embed(
        title="DREADNOUGHT SOVEREIGN EVENT",
        description=event_body,
        color=0x2F3136 
    )
    embed.set_thumbnail(url="https://i.postimg.cc/cJd26RnK/Capture.png")
    embed.set_footer(text="SOVEREIGN DREADNOUGHT | PROTOCOL v15.0.2")

    await interaction.response.send_message(f"{S_GOLD} EVENT DEPLOYED.", ephemeral=True)
    await interaction.channel.send(embed=embed, view=CrackCodeView())

@bot.tree.command(name="rules", description="Display the Sovereign Dreadnought Codex")
async def rules_cmd(interaction: discord.Interaction):
    codex = (
        f"### {S_GOLD} THE IMPERIAL CODEX\n"
        f"{L_DIV}\n\n"  # Added double space after the divider
        "★1. ALL TRANSACTIONS ARE FINAL ONCE ESCROW IS SEALED.\n\n"
        "★2. ADMINS RESERVE THE RIGHT TO AUDIT VOLATILE MARKETS.\n\n"
        "★3. GAMEPASS LINKS MUST BE VALID TO RECEIVE DROPS.\n\n"
        "★4. CROSS-BETTING TO MANIPULATE XP IS STRICTLY PROHIBITED.\n\n"
        "★5. SYSTEM LEVY (3%) IS APPLIED TO MAINTAIN THE TREASURY DROPS.\n\n"
        "★6. AFTER AN END OF THE MATCH, THE WINNER WILL NOT BE DECLARED SOON DUE TO TIMEZONE ISSUES. SO THE RESULTS ARE DISPLAYED THE DAY AFTER.\n\n"
        f"{L_DIV}"
    )
    await interaction.response.send_message(embed=DreadnoughtUI.embed("SYSTEM RULES", codex))

@bot.tree.command(name="upcoming", description="View massive tactical intel on upcoming matches")
@app_commands.choices(cat=[
    app_commands.Choice(name="NBA", value="NBA"), 
    app_commands.Choice(name="MLB", value="MLB"), 
    app_commands.Choice(name="WEEKLY", value="WEEKLY")
])
async def upcoming_cmd(interaction: discord.Interaction, cat: str):
    matches = vault.load(MATCH_CORE).get(cat, [])
    if not matches:
        return await interaction.response.send_message("NO ACTIVE MARKETS IN THIS CATEGORY.", ephemeral=True)
    
    full_intel = ""
    for m in matches:
        full_intel += (
            f"**{m['teams']}** (x{m['mult']})\n"
            f"> ID: `{m['id']}` | PROB: {m['win_prob']}\n"
            f"> LOCK: {m['discord_time']}\n"
            f"> *{m['intel'][:120]}...*\n{S_DIV}\n"
        )
    
    await interaction.response.send_message(embed=DreadnoughtUI.embed(f"UPCOMING {cat} MARKETS", full_intel))

@bot.tree.command(name="bet", description="Initiate a Market Entry")
@app_commands.choices(amt=[app_commands.Choice(name=f"{i} RBX", value=i) for i in range(10, 101, 10)])
@app_commands.choices(cat=[
    app_commands.Choice(name="NBA", value="NBA"), 
    app_commands.Choice(name="MLB", value="MLB"), 
    app_commands.Choice(name="WEEKLY", value="WEEKLY")
])
async def bet_cmd(interaction: discord.Interaction, amt: int, cat: str):
    u = vault.get_user(interaction.user.id)
    if u["bal"] < amt:
        return await interaction.response.send_message(f"INSUFFICIENT ASSETS. CURRENT BALANCE: {u['bal']} RBX", ephemeral=True)
    
    v = discord.ui.View()
    v.add_item(MarketSelect(cat, amt))
    await interaction.response.send_message(f"{S_GOLD} ACCESSING {cat} ORACLE...", view=v, ephemeral=True)

@bot.tree.command(name="blackjack", description="Host a multiplayer Blackjack table (5-10 RBX)")
async def blackjack(interaction: discord.Interaction):
    lobby = BlackjackLobby(interaction.user)
    embed = discord.Embed(title="🎰 NEW BLACKJACK TABLE", color=GREY_SIDEBAR)
    embed.description = f"{L_DIV}\n**Hosted by:** {interaction.user.mention}\n**Bets Allowed:** 5 - 10 Robux\n\nClick the button below to join the table! The host can start the game once everyone is ready.\n{L_DIV}"
    embed.set_footer(text="Lobby expires in 45 seconds.")
    await interaction.response.send_message(embed=embed, view=lobby)

@bot.tree.command(name="leaderboard", description="Imperial Wealth Rankings")
async def lb_cmd(interaction: discord.Interaction):
    data = vault.load(DATA_CORE)
    registry = data.get("registry", {})
    sorted_u = sorted(registry.items(), key=lambda x: x[1].get('bal', 0), reverse=True)[:10]
    
    table = "```\nRANK | LVL | STRATEGIST     | ASSETS\n" + ("-" * 40) + "\n"
    for i, (uid, u) in enumerate(sorted_u, 1):
        rank = str(i).zfill(2)
        lvl = str(u.get('lvl', 1)).zfill(2)
        name = u.get('name', 'STRATEGIST')[:12].ljust(12)
        bal = f"{u.get('bal', 0)}".rjust(6)
        table += f"[{rank}] | {lvl}  | {name} | {bal} RBX\n"
    table += "```"
    
    await interaction.response.send_message(embed=DreadnoughtUI.embed("GLOBAL RANKINGS", table))

@bot.command(name="rbx")
async def rbx_ai(ctx, *, question: str = None):
    # Only allow in specific channels
    if ctx.channel.id not in ALLOWED_CHANNELS:
        return

    if not question:
        await ctx.send(f"{ctx.author.mention} Yo, you gotta actually ask something after !rbx g.")
        return

    user_id = ctx.author.id
    
    if user_id not in message_history:
        message_history[user_id] = deque(maxlen=50)
        rondy_ping_tracker[user_id] = 0

    message_history[user_id].append({"role": "user", "content": question})
    messages = [{"role": "system", "content": SYSTEM_INSTRUCTIONS}]
    messages.extend(list(message_history[user_id]))

    try:
        async with ctx.typing():
            completion = CLIENT.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=messages,
                temperature=0.7,
                max_tokens=500
            )

            response_text = completion.choices[0].message.content

            # --- 🛡️ CRITICAL SAFETY STRIKE FILTER (FIXED) ---
            # This logic destroys any attempt to ping @everyone or @here regardless of what the AI says.
            forbidden_pings = ["@everyone", "@here", "everyone", "here"]
            for ping in forbidden_pings:
                # Case-insensitive replacement to be 100% safe
                response_text = re.sub(re.escape(ping), "homies", response_text, flags=re.IGNORECASE)

            # --- 📡 RONDY PING PROTECTION ---
            if "@rondy2k8" in response_text or "<@1444021832599474196>" in response_text:
                if rondy_ping_tracker[user_id] >= 1:
                    response_text = response_text.replace("@rondy2k8", "Rondy").replace("<@1444021832599474196>", "Rondy")
                else:
                    # Allow one ping, then track it
                    rondy_ping_tracker[user_id] += 1

            # --- 🚀 FINAL SECURE REPLY ---
            # We use allowed_mentions to ensure the bot physically CANNOT ping everyone
            await ctx.send(
                f"{ctx.author.mention} {response_text}", 
                allowed_mentions=discord.AllowedMentions(everyone=False, users=True, roles=False)
            )
            
            message_history[user_id].append({"role": "assistant", "content": response_text})

    except Exception as e:
        print(f"Error: {e}")
        await ctx.send("My bad g, the brain is lagging. Groq might be down or your key is trippin.")

@bot.tree.command(name="inv_rew", description="Deploy Rewards Hub")
async def inv_rew(interaction: discord.Interaction):
    if interaction.user.id not in ADMIN_IDS:
        return await interaction.response.send_message("❌ ACCESS DENIED", ephemeral=True)

    main_embed = discord.Embed(title="🏆 INVITE REWARDS", color=GREY_SIDEBAR)
    main_embed.description = (
        f"# INVITE REWARDS\n{L_DIV}\n"
        f"• **Boost Rewards**\n• **Rivals**\n• **Steal a Brainrot**\n• **Pet Simulator 99**\n• **JJS**\n• **Blox Fruits**\n• **Adopt Me**\n\n"
        f"**Check the dropdown below!**"
    )
    main_embed.set_image(url="https://i.postimg.cc/yNjWpHh3/Capture2.png")
    
    await interaction.channel.send(embed=main_embed, view=InviteRewardHub())
    await interaction.response.send_message("Hub Deployed.", ephemeral=True)
@bot.command(name="audit")
async def start_imperial_audit(ctx, target: discord.Member = None):
    # --- INSERT STAFF LOCK HERE ---
    staff_role = ctx.guild.get_role(STAFF_ROLE_ID)
    if staff_role not in ctx.author.roles:
        error_permissions = discord.Embed(
            title="❌ ACCESS DENIED",
            description="You do not possess the required staff permissions to execute this utility command.",
            color=RED_ALERT
        )
        return await ctx.send(embed=error_permissions, delete_after=10)
    # ------------------------------

    if not target:
        fail = discord.Embed(title="⚠️ SECURITY ALERT: INVALID SYNTAX", description="**The Imperial Scour requires a valid target subject.**\nUsage: `!audit @user` or `!audit [USER_ID]`", color=RED_ALERT)
        return await ctx.send(embed=fail, delete_after=15)

    handshake_payload = f"-invited {target.id}"
    active_audits[ctx.channel.id] = {
        "target_id": target.id, "total_pages": 0, "current_page": 1,
        "scanned_uids": [], "all_results": [], "status": "INITIAL_DEPLOYMENT", "start_time": time.time(),
        "first_msg": None, "last_processed_content": ""
    }
    
    deploy = discord.Embed(title="🛡️ AUDIT DEPLOYED", color=WHITE_COLOR)
    deploy.set_thumbnail(url=target.display_avatar.url)
    deploy.description = (
        f"Greetings {target.mention},\n\n"
        "The Audit embed has been deployed. "
        "The bot is waiting for an falcon handshake to process verification.\n\n"
        f"**🔹 PAYLOAD (DESKTOP):**\n```\n{handshake_payload}\n```\n"
        f"**📱 MOBILE PAYLOAD (TAP TO COPY):**\n`{handshake_payload}`"
    )
    deploy.add_field(name="🧬 ENGINE", value=f"`{SYSTEM_VERSION}`", inline=True)
    deploy.add_field(name="📡 STATUS", value="`AWAITING_SIGNAL`", inline=True)
    deploy.set_footer(text=f"Node Time: {datetime.datetime.now().strftime('%H:%M:%S')} | Latency: {storage_engine.get_system_health_report()['latency']}")
    await ctx.send(embed=deploy)

@bot.event
async def on_message(message):
    if message.author.id == FALCON_BOT_ID and message.embeds:
        await synchronize_zenith_interaction(message)
    await bot.process_commands(message)

# --- CRITICAL HANDSHAKE FIX START ---
@bot.event
async def on_message_edit(before, after):
    """Detects Falcon bot page flips which are usually message edits."""
    if after.author.id == FALCON_BOT_ID and after.embeds:
        await synchronize_zenith_interaction(after)

@bot.tree.command(name="history", description="View your 15 most recent market logs")
async def history_cmd(interaction: discord.Interaction):
    u = vault.get_user(interaction.user.id)
    logs = "\n".join(u["history"]) if u["history"] else "NO DATA FOUND."
    stats = f"WIN/LOSS RATIO: {u['stats']['w']}/{u['stats']['l']}"
    await interaction.response.send_message(
        embed=DreadnoughtUI.embed("TRANSACTION LOG", f"### {S_GOLD} ARCHIVE\n{logs}\n\n{stats}"), 
        ephemeral=True
    )

@bot.tree.command(name="resolve_market", description="ADMIN ONLY: Finalize an audit and disburse assets")
@app_commands.describe(
    audit_id="The unique ID of the market (e.g., DRD-ABC123)",
    score="Final game score (e.g., 104-102)",
    winner="Select the member who won the bet",
    analysis="Provide a detailed post-game match analysis"
)
async def resolve_market(
    interaction: discord.Interaction, 
    audit_id: str, 
    score: str, 
    winner: discord.Member, 
    analysis: str
):
    """Sovereign Admin System: High-detail market settlement."""
    
    # STRICT ADMIN_IDS CHECK
    if interaction.user.id not in ADMIN_IDS:
        return await interaction.response.send_message("❌ ACCESS DENIED: IMPERIAL CLEARANCE REQUIRED.", ephemeral=True)

    await interaction.response.defer()

    data = vault.load(DATA_CORE)
    w = data["market_active"].get(audit_id)

    if not w:
        return await interaction.followup.send(f"{S_GOLD} AUDIT ID `{audit_id}` NOT FOUND.")
    
    if "opponent" not in w:
        return await interaction.followup.send(f"{S_GOLD} CANNOT RESOLVE: NO OPPONENT MATCHED.")

    w_id = str(winner.id)
    creator_id = str(w["creator"])
    creator_name = w.get("c_name", "Host")
    opponent_id = str(w["opponent"])
    
    if w_id == creator_id:
        l_id = opponent_id
    elif w_id == opponent_id:
        l_id = creator_id
    else:
        return await interaction.followup.send("❌ ERROR: Selected winner was not in this match.")

    pot = w["amt"] * 2
    tax = int(pot * 0.03)
    payout = pot - tax

    vault.update_user(w_id, "VICTOR", payout, w=True, m=w["match"])
    vault.update_user(l_id, "DEFEATED", 0, l=True, m=w["match"])

    data = vault.load(DATA_CORE)
    data["global_stats"]["vol"] += pot
    data["global_stats"]["tax"] += tax
    del data["market_active"][audit_id]
    vault.save(DATA_CORE, data)

    is_nba = "NBA" in w['match'].upper() or "vs" in w['match']
    sport_type = "BASKETBALL | POST-SEASON" if is_nba else "BASEBALL | REGULAR SEASON"
    
    report_content = (
        f"### {S_GOLD} FINAL AUDIT RESOLUTION\n\n"
        f"**AUDIT ID:** `{audit_id}`\n\n"
        f"**MATCH:** `{w['match']}`\n\n"
        f"{L_DIV}\n\n"
        f"**WINNER:** <@{w_id}>\n\n"
        f"**PAYOUT:** {payout} RBX (SYSTEM LEVY: {tax})\n\n"
        f"**SYSTEM VOL:** {data['global_stats']['vol']} RBX\n\n"
        f"{L_DIV}\n\n"
        f"### {S_GOLD} {sport_type} ANALYSIS\n\n"
        f"**SCOREBOARD:** `{score}`\n\n"
        f"**MATCH PERFORMANCE:**\n"
        f"{analysis}\n\n"
        f"{L_DIV}\n\n"
        f"**STATUS:** ARCHIVED & SEALED."
    )

    final_embed = DreadnoughtUI.embed("ADMIN AUDIT COMPLETE", report_content, color=0xFFD700)
    if "image" in w:
        final_embed.set_image(url=w["image"])

    await interaction.followup.send(embed=final_embed)

@bot.command(name="prg")
async def advanced_purge_command(ctx):
    """
    Cleans up chat messages, pictures, or links using buttons and a form setup.
    """
    # Check if the person typing the command has the staff role
    staff_role = ctx.guild.get_role(STAFF_ROLE_ID)
    if staff_role not in ctx.author.roles:
        error_permissions = discord.Embed(
            title="❌ ACCESS DENIED",
            description="You do not possess the required staff permissions to execute this utility command.",
            color=COLOR_RED
        )
        return await ctx.send(embed=error_permissions, delete_after=10)

    # Delete the staff's original command message
    try:
        await ctx.message.delete()
    except:
        pass

    # Build the main interface panel
    dashboard_embed = discord.Embed(
        title="🛡️ SYSTEM CLEAN UP TOOL",
        description="Choose what type of content you want to delete from this channel using the buttons below.\n\n"
                    "**⚙️ OPTIONS:**\n"
                    "• **Purge Messages** — Deletes normal chat logs.\n"
                    "• **Purge Images Only** — Deletes images and keeps text.\n"
                    "• **Purge Links Only** — Deletes messages with website links.\n"
                    f"{LINE_BREAK}",
        color=COLOR_DARK_GREY
    )
    dashboard_embed.set_footer(text="Waiting for your selection...", icon_url=ctx.guild.icon.url if ctx.guild.icon else None)

    # Send the panel to the staff member (disappears after 60 seconds if not used)
    await ctx.send(embed=dashboard_embed, view=PurgeControlView(), delete_after=60)
@bot.command(name="proof")
async def single_proof_automation(ctx, target_user: discord.Member = None, *message_ids: int):
    """
    All-in-one transaction tool. Moves proof image, renames the ticket,
    shifts the category, pings the user, and waits for a vouch. Locked to Staff.
    """
    # Grab the exact time the command started with a 2-second buffer to catch fast responses
    command_start_time = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(seconds=2)

    # ROLE CHECK: Find out if the person typing the command has the specific staff role
    staff_role = ctx.guild.get_role(STAFF_ROLE_ID)
    if staff_role not in ctx.author.roles:
        error_permissions = discord.Embed(
            title="❌ ACCESS DENIED",
            description="You do not possess the required staff permissions to execute this utility command.",
            color=COLOR_RED
        )
        return await ctx.send(embed=error_permissions, delete_after=10)

    # Check if parameters were typed correctly
    if not target_user or not message_ids:
        error_embed = discord.Embed(
            title="⚠️ MISSING INFORMATION",
            description="Please use the correct layout:\n"
                        "```\n!proof @user [message_id_1] [message_id_2] ...\n```",
            color=COLOR_RED
        )
        return await ctx.send(embed=error_embed)

    # Delete the staff's original command message to keep it clean
    try:
        await ctx.message.delete()
    except:
        pass

    # --- AUTO ASSIGN & REMOVE ROLES SYSTEM ---
    role_status_text = "⏳ Processing role changes..."
    assign_success = False
    remove_success = False
    had_queued_role = False

    try:
        role_to_give = ctx.guild.get_role(ASSIGN_ROLE_ID)
        role_to_remove = ctx.guild.get_role(REMOVE_ROLE_ID)
        
        # Check if the user has the Queued Role before modifying anything
        if role_to_remove and role_to_remove in target_user.roles:
            had_queued_role = True

        # Handle assigning the claimed role
        if role_to_give:
            await target_user.add_roles(role_to_give)
            assign_success = True
            
        # Handle removing the queued role
        if role_to_remove and had_queued_role:
            await target_user.remove_roles(role_to_remove)
            remove_success = True

        # Text generation matching your instructions with silent role tags
        status_lines = []
        if assign_success:
            status_lines.append(f"✅ Assigned <@&{ASSIGN_ROLE_ID}> role to {target_user.mention}.")
        else:
            status_lines.append(f"❌ Failed to assign <@&{ASSIGN_ROLE_ID}>: Role ID missing.")

        if had_queued_role:
            if remove_success:
                status_lines.append(f"🧹 Removed <@&{REMOVE_ROLE_ID}> role from {target_user.mention}.")
            else:
                status_lines.append(f"❌ Failed to remove <@&{REMOVE_ROLE_ID}> from {target_user.mention}.")
        else:
            status_lines.append(f"ℹ️ User did not possess the <@&{REMOVE_ROLE_ID}>.")

        role_status_text = "\n".join(status_lines)

    except discord.Forbidden:
        role_status_text = "❌ **Role Error:** Put the Bot's Role HIGHER than your other roles in server settings!"
    except Exception as e:
        role_status_text = f"❌ **Role Error:** {e}"
        print(f"Failed to complete role sequence: {e}")
    # -----------------------------------------------------

    # STEP 1 & 2: Loop through all message IDs and extract all attachments
    all_files_to_send = []
    processed_attachments_count = 0

    for msg_id in message_ids:
        try:
            old_message = await ctx.channel.fetch_message(msg_id)
            if old_message.attachments:
                for attachment in old_message.attachments:
                    image_file = await attachment.to_file()
                    all_files_to_send.append(image_file)
                    processed_attachments_count += 1
        except Exception as e:
            return await ctx.send(f"❌ **Error:** Could not process or read message ID `{msg_id}`.", delete_after=10)

    if not all_files_to_send:
        return await ctx.send("❌ **Error:** None of the provided message IDs contain valid picture attachments.", delete_after=10)

    # Transfer all found attachments to the official proofs channel
    proofs_channel = ctx.guild.get_channel(PROOFS_CHANNEL_ID)
    if proofs_channel:
        log_embed = discord.Embed(
            title="📥 PAYOUT LOG TRANSFERRED",
            description=f"**Payout Given to User:** {target_user.mention}\n"
                        f"• Total Images Uploaded: `{processed_attachments_count}`",
            color=COLOR_DARK_GREY
        )
        log_embed.set_thumbnail(url=target_user.display_avatar.url)
        
        # --- FIXED PIPELINE: SEND EMBED FIRST, THEN ATTACHMENTS TO FORCE UNDERNEATH ---
        await proofs_channel.send(embed=log_embed)
        await proofs_channel.send(files=all_files_to_send)

    # STEP 3: Change the ticket channel name
    new_name = f"paid-needs-vouch-{target_user.name}"
    await ctx.channel.edit(name=new_name)

    # STEP 4: Move the channel to the paid category automatically
    paid_category = ctx.guild.get_channel(TARGET_CATEGORY_ID)
    if paid_category and isinstance(paid_category, discord.CategoryChannel):
        await ctx.channel.edit(category=paid_category)

    # STEP 5: Send the initial RED message and real text ping
    vouch_channel_tag = f"<#{VOUCH_CHANNEL_ID}>"
    rondy_tag = f"<@{RONDY_USER_ID}>"

    waiting_embed = discord.Embed(
        title="🛑 TRANSACTION SENT ➔ AWAITING YOUR VOUCH",
        description=f"Hello {target_user.mention},\n\n"
                    f"Your vouch is required to end the transaction. "
                    f"Please complete the final step by leaving a vouch.\n\n"
                    f"**🤖 SYSTEM STATUS:**\n"
                    f"{role_status_text}\n\n"
                    f"**👉 DIRECTIONS:**\n"
                    f"Go to the vouch channel {vouch_channel_tag} and send your message using this exact format:\n"
                    f"```\nVouch {rondy_tag} [your review text here]\n```\n"
                    f"{LINE_BREAK}\n"
                    f"This message will instantly update to confirmation once your vouch is posted.",
        color=COLOR_RED
    )
    waiting_embed.set_thumbnail(url=target_user.display_avatar.url)
    waiting_embed.set_footer(text="Awaiting review submission...", icon_url=ctx.guild.icon.url if ctx.guild.icon else None)
    
    # Sending the real user mention directly in the content string so it triggers a mobile notification ping
    dashboard_message = await ctx.send(content=f"🔔 {target_user.mention} Please see your instructions below:", embed=waiting_embed)

    # --- SECURE POLLING HOOK ENGINE REGISTER ---
    pending = load_pending_vouches()
    pending[str(target_user.id)] = {
        "ticket_channel_id": ctx.channel.id,
        "dashboard_message_id": dashboard_message.id
    }
    save_pending_vouches(pending)
    # --------------------------------------------
BANNER_GIF   = "https://i.postimg.cc/qqSrdSZV/5dd80fe00a06651f3200aea753987f50.gif"
IMG_PRIVACY  = "https://i.postimg.cc/NjBK3KyH/135775-security.png"
IMG_RESPECT  = "https://i.postimg.cc/Gmd4W4BP/1876-handshake-vaporwave.png"
IMG_NAMES    = "https://i.postimg.cc/Yq14D6S3/2229-rules-badge.png"
IMG_TOPIC    = "https://i.postimg.cc/XY4rRrZf/735090-stafficonpink.png"
IMG_NSFW     = "https://i.postimg.cc/c4QKkRJh/739666-scribblecross.png"
IMG_SELFHARM = "https://i.postimg.cc/tCh1v3gN/959336-muted.png"
IMG_SPAM     = "https://i.postimg.cc/cL0vpvKQ/986147-typing.gif"
IMG_HARMFUL  = "https://i.postimg.cc/c4QKkRJh/739666-scribblecross.png"
 
DARK_GREY = discord.Color.dark_grey()
 
# (description, thumbnail_url)
# set_image() = huge banner below text  ← old, bad
# set_thumbnail() = small icon to the right ← new, clean
RULE_EMBEDS = [
    # ── HEADER ────────────────────────────────────────────────────────
    (
        "# 📋  S E R V E R   R U L E S\n"
        "**Welcome. Read carefully and respect the community.**",
        BANNER_GIF,
        True   # True = use set_image (only for the banner at the top)
    ),
    # ── RULE 1 ── RESPECT ─────────────────────────────────────────────
    (
        "### 🤝  R E S P E C T   O T H E R S\n"
        "> Be kind. No trolling, harassment, or disrespect of any kind.",
        IMG_RESPECT,
        False
    ),
    # ── RULE 2 ── NO NSFW ─────────────────────────────────────────────
    (
        "### 🔞  N O   N S F W\n"
        "> No explicit, violent, or inappropriate content. **Instant ban.**",
        IMG_NSFW,
        False
    ),
    # ── RULE 3 ── NO SPAM ─────────────────────────────────────────────
    (
        "### 📵  N O   S P A M  /  P R O M O\n"
        "> No spam, mass tags, or ads outside approved channels.",
        IMG_SPAM,
        False
    ),
    # ── RULE 4 ── STAY ON TOPIC ───────────────────────────────────────
    (
        "### 💬  S T A Y   O N   T O P I C\n"
        "> Use channels correctly. Off‑topic posts get removed.",
        IMG_TOPIC,
        False
    ),
    # ── RULE 5 ── NO HARMFUL ACTS ─────────────────────────────────────
    (
        "### ⚠️  N O   H A R M F U L   A C T S\n"
        "> Threats, malicious links, or harmful behavior = **permaban.**",
        IMG_HARMFUL,
        False
    ),
    # ── RULE 6 ── CLEAN NAMES ─────────────────────────────────────────
    (
        "### 🪪  C L E A N   N A M E S  /  A V A T A R S\n"
        "> Keep usernames and profile pictures respectful. Staff may request changes.",
        IMG_NAMES,
        False
    ),
    # ── RULE 7 ── PRIVACY ─────────────────────────────────────────────
    (
        "### 🔒  P R I V A C Y   M A T T E R S\n"
        "> Don't share personal info without consent.",
        IMG_PRIVACY,
        False
    ),
    # ── RULE 8 ── NO SELF-HARM ────────────────────────────────────────
    (
        "### 🤍  N O   S E L F‑H A R M   T A L K\n"
        "> This isn't the place for it. Please seek real support.",
        IMG_SELFHARM,
        False
    ),
    # ── FOOTER ────────────────────────────────────────────────────────
    (
        "### ⚖️  B R E A K I N G   R U L E S\n"
        "> **Warnings  •  Tempbans  •  Permabans**\n"
        "> Staff have full discretion. Stay respectful and enjoy the server. 🖤",
        None,
        False
    ),
]
 
 
@bot.command(name="rules2")
@commands.has_permissions(manage_messages=True)
async def rules2(ctx: commands.Context):
    try:
        await ctx.message.delete()
    except (discord.Forbidden, discord.HTTPException):
        pass
 
    embeds = []
    for description, image_url, is_banner in RULE_EMBEDS:
        e = discord.Embed(description=description, color=DARK_GREY)
        if image_url:
            if is_banner:
                e.set_image(url=image_url)       # big banner for header only
            else:
                e.set_thumbnail(url=image_url)   # small icon right side for rules
        embeds.append(e)
 
    # All sent in one call = no gaps, looks like a single embed
    await ctx.send(embeds=embeds)
 
 
@rules2.error
async def rules2_error(ctx: commands.Context, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("🚫 You don't have permission to use this command.", delete_after=5)
    else:
        raise error
@bot.command(name="robux")
async def send_robux_ways(ctx):
    """
    Sends the "Ways to get Robux" guide inside a single, unified yellow embed box.
    The text spacing has been reduced, and the big banner image sits at the top.
    """
    # Delete the command message to keep the channel clean
    try:
        await ctx.message.delete()
    except:
        pass

    # Custom animated emoji structures using your exact IDs
    e_lightning = "<a:x:1516074708121157784>"
    e_arrow = "<a:x:1516074541762478181>"
    
    # Gold banner URL provided by you
    banner_url = "https://i.postimg.cc/YCrTXDLJ/f3g34t3h4.png"

    # --- SINGLE UNIFIED EMBED ---
    robux_embed = discord.Embed(
        description=(
            f"# {e_lightning}  W A Y S   T O   G E T   R O B U X  {e_lightning}\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            
            f"### {e_lightning} Following Rondy on Roblox\n"
            f"> Roblox user will be in his Discord Bio\n"
            f"> {e_arrow} 10 robux each account\n"
            f"> {e_arrow} (Can be alts, only if they don’t look like bots)\n"
            f"> {e_arrow} Stackable\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            
            f"### {e_lightning} Server Boosting\n"
            f"> {e_arrow} 50 robux per boost\n"
            f"> {e_arrow} 100 robux if 2 boosts\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            
            f"### {e_lightning} Inviting People\n"
            f"> {e_arrow} 1 invite = 20 robux\n"
            f"> {e_arrow} Minimum to claim is 100 robux (Which is 5 invites)\n"
            f"> {e_arrow} Maximum to claim is 500 robux EACH TIME\n"
            f"> {e_arrow} Max claim can vary on what the owner decides. You can still claim more.\n"
            f"> {e_arrow} Large claims (500+ robux) are paid in parts, robux plus or if the member wants in-game rewards\n"
            f"> {e_arrow} Go to <#invite-rewards> for more info\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            
            f"### {e_lightning} Joining Servers Promoted in Announcements\n"
            f"> {e_arrow} 10 robux as reward for joining\n"
            f"> {e_arrow} 10 robux for raiding servers rondy mentions in announcement\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            
            f"### {e_lightning} Hosted Games\n"
            f"> {e_arrow} We host minigames on weekends with Robux as rewards. Stay active so you don’t miss out!"
        ),
        color=0xffd700  # Changes the embed border color to Gold/Yellow
    )

    # Sets the banner image to display at full width
    robux_embed.set_image(url=banner_url)

    # Footer setup
    footer_icon = ctx.guild.icon.url if ctx.guild.icon else None
    robux_embed.set_footer(text="earn robux", icon_url=footer_icon)

    await ctx.send(embed=robux_embed)

@bot.command(name="reset_proof")
async def reset_proof_automation(ctx):
    """
    Scans channels to reconstruct the cache. If a user already vouched while
    the bot was dead, it instantly validates it and clears them from tracking.
    """
    staff_role = ctx.guild.get_role(STAFF_ROLE_ID)
    if staff_role not in ctx.author.roles:
        error_permissions = discord.Embed(
            title="❌ ACCESS DENIED",
            description="You do not possess the required staff permissions to execute this utility command.",
            color=COLOR_RED
        )
        return await ctx.send(embed=error_permissions, delete_after=10)

    rebuild_alert = await ctx.send("🔄 *Scanning channels and checking history for completed offline vouches...*")
    pending = load_pending_vouches()
    rebuild_counter = 0
    offline_validated_counter = 0

    # Gather target tickets inside the designated Category
    target_category = ctx.guild.get_channel(TARGET_CATEGORY_ID)
    if not target_category or not isinstance(target_category, discord.CategoryChannel):
        return await rebuild_alert.edit(content="❌ **Error:** Target category channel container not found.")

    vouch_channel = ctx.guild.get_channel(VOUCH_CHANNEL_ID)
    recent_vouches = []
    if vouch_channel:
        # Fetching the last 100 messages from the vouch channel to scan for offline submissions
        try:
            async for msg in vouch_channel.history(limit=100):
                if not msg.author.bot:
                    recent_vouches.append(msg)
        except Exception as e:
            print(f"Error fetching history from vouch channel: {e}")

    for channel in target_category.text_channels:
        # Check channel history for active tracking dashboard targets
        async for msg in channel.history(limit=25):
            if msg.author.id == bot.user.id and msg.embeds:
                embed = msg.embeds[0]
                if embed.title == "🛑 TRANSACTION SENT ➔ AWAITING YOUR VOUCH":
                    # Extract the member target from the instructions or mentions array
                    if msg.mentions:
                        target_member = msg.mentions[0]
                        user_id_str = str(target_member.id)
                        
                        # --- DEEP ANALYSIS ENGINE: CHECK IF THEY VOUCHED OFFLINE ---
                        found_offline_vouch = None
                        normal_ping = f"<@{RONDY_USER_ID}>"
                        old_style_ping = f"<@!{RONDY_USER_ID}>"

                        for v_msg in recent_vouches:
                            if str(v_msg.author.id) == user_id_str:
                                msg_content_lower = v_msg.content.lower()
                                if "vouch" in msg_content_lower and (normal_ping in v_msg.content or old_style_ping in v_msg.content):
                                    found_offline_vouch = v_msg
                                    break # Caught the most recent matching vouch string

                        if found_offline_vouch:
                            # They vouched while the bot was down! Instantly convert it to Green.
                            try:
                                success_embed = discord.Embed(
                                    title="✅ VOUCH VERIFIED ➔ CLOSE TICKET",
                                    description=f"Thank you {target_member.mention}! Your vouch has been received and recorded.\n\n"
                                                f"**📝 YOUR SUBMITTED VOUCH:**\n"
                                                f"```\n{found_offline_vouch.content}\n```\n"
                                                f"{LINE_BREAK}\n"
                                                f"All the stages have been completed.",
                                    color=COLOR_GREEN
                                )
                                success_embed.set_thumbnail(url=target_member.display_avatar.url)
                                success_embed.add_field(
                                    name="🔒 STAFF ACTION REQUIRED",
                                    value="The user successfully vouched while the engine was rebuilding. Staff may now safely close this ticket.",
                                    inline=False
                                )
                                success_embed.set_footer(text="Transaction complete", icon_url=target_member.display_avatar.url)
                                
                                await msg.edit(content=f"✅ Payout and Vouch completed for {target_member.mention}.", embed=success_embed)
                                offline_validated_counter += 1

                                # Clean it out of memory file if it was lingering there
                                if user_id_str in pending:
                                    del pending[user_id_str]
                            except Exception as e:
                                print(f"Error handling instant recovery validation: {e}")
                        else:
                            # No offline vouch detected yet, safely connect them back to live memory tracking arrays
                            pending[user_id_str] = {
                                "ticket_channel_id": channel.id,
                                "dashboard_message_id": msg.id
                            }
                            rebuild_counter += 1
                        
                        break # Found the active embed, move to the next channel

    save_pending_vouches(pending)
    
    success_recovery = discord.Embed(
        title="♻️ RECOVERY COMPLETED",
        description=f"The proof embed has been resetted\n\n"
                    f"• **Recovered/Synced Channels:** `{rebuild_counter}` active sessions connected.\n"
                    f"• **Instant Offline Validations:** `{offline_validated_counter}` completed transactions verified.\n"
                    f"• **Total Tracked Count:** `{len(pending)}` user sessions waiting infinitely.\n\n"
                    f"All pending channels are now fully connected back to life!",
        color=COLOR_GREEN
    )
    await rebuild_alert.delete()
    await ctx.send(embed=success_recovery)

@bot.command(name="scripts", aliases=["script"])
async def scripts(ctx):
    embed = discord.Embed(
        title="Script Hub",
        description="Pick a game from the list below to get your executor script. Request me a game for a new script class.",
        color=discord.Color.red()
    )
    await ctx.send(embed=embed, view=DropdownView())
@bot.command(name="sng")
@commands.has_permissions(administrator=True)
async def save_positions(ctx):
    try:
        await ctx.message.delete()
    except:
        pass

    save_current_layout(ctx.guild)
    
    embed = discord.Embed(
        title="💾 Positions Saved",
        description="successfully locked in all current channel locations as your layout (i love whatever is wrong with itachi)!",
        color=0xFF0000
    )
    await ctx.send(embed=embed)


# --- COMMAND 2: CHECK CHANGES ---
@bot.command(name="cng")
@commands.has_permissions(administrator=True)
async def check_positions(ctx):
    try:
        await ctx.message.delete()
    except:
        pass

    if not os.path.exists(DATA_FILE):
        await ctx.send("❌ No saved layout found! Run `!sng` first to lock in your base layout.")
        return

    with open(DATA_FILE, "r") as f:
        saved_layout = json.load(f)

    changed_channels = []
    live_channels = sorted(ctx.guild.channels, key=lambda c: c.position)

    for channel in live_channels:
        if channel.category and channel.category.id in IGNORED_CATEGORIES:
            continue
        if channel.id in IGNORED_CATEGORIES:
            continue

        channel_id_str = str(channel.id)

        if channel_id_str in saved_layout:
            old_data = saved_layout[channel_id_str]
            current_category = channel.category.name if channel.category else "No Category"

            if channel.position != old_data["position"] or current_category != old_data["category"]:
                
                above_channel = "None (Top)"
                below_channel = "None (Bottom)"
                
                for i, ch in enumerate(live_channels):
                    if ch.id == channel.id:
                        if i > 0:
                            above_channel = f"<#{live_channels[i-1].id}>" if hasattr(live_channels[i-1], 'mention') else live_channels[i-1].name
                        if i < len(live_channels) - 1:
                            below_channel = f"<#{live_channels[i+1].id}>" if hasattr(live_channels[i+1], 'mention') else live_channels[i+1].name
                        break

                changed_channels.append({
                    "id": channel.id,
                    "name": channel.name,
                    "old_cat": old_data["category"],
                    "new_cat": current_category,
                    "above": above_channel,
                    "below": below_channel,
                    "live_obj": channel
                })

    if not changed_channels:
        embed = discord.Embed(
            title="✅ Channels Secure",
            description="All channels match their saved layout locations perfectly. Nothing has changed!",
            color=0xFF0000
        )
        await ctx.send(embed=embed, view=HistoryView())
        return

    # Wait for discord audit logs to populate fully
    await asyncio.sleep(2.0)

    # Gather recent channel update audit entries
    audit_entries = []
    try:
        async for entry in ctx.guild.audit_logs(limit=20, action=discord.AuditLogAction.channel_update):
            if hasattr(entry.after, "position") or hasattr(entry.after, "parent"):
                audit_entries.append(entry)
    except Exception as e:
        print(f"Error scanning audit logs: {e}")

    history_data = load_history()
    embed_chunks = []
    current_chunk = ""
    
    # Track unique movers processed in THIS single command run
    movers_in_this_run = set()

    # Process every detected channel change individually
    for change in changed_channels:
        channel_mover = ctx.author.mention
        for entry in audit_entries:
            if entry.target and entry.target.id == change["id"]:
                if entry.user:
                    channel_mover = entry.user.mention
                    break
        else:
            if audit_entries and audit_entries[0].user:
                channel_mover = audit_entries[0].user.mention

        # Add to our unique set instead of changing total numbers instantly
        movers_in_this_run.add(channel_mover)

        category_mention_str = f"`{change['old_cat']}` ➔ `{change['new_cat']}`"

        # Record individual log lines cleanly
        history_data["logs"].append({
            "id": change["id"],
            "name": change["name"],
            "mover": channel_mover,
            "old_cat": change["old_cat"],
            "new_cat": change["new_cat"],
            "time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

        # Format individual entry block text
        entry_text = (
            f"**Channel:** <#{change['id']}>\n"
            f"👤 **Who Moved It:** {channel_mover}\n"
            f"📁 **Category:** {category_mention_str}\n"
            f"🗺️ **Location Details:**\n"
            f"  ↳ Channel Above: {change['above']}\n"
            f"  ↳ Channel Below: {change['below']}\n"
            f"━━━━━━━━━━━━━━━━━━\n"
        )

        if len(current_chunk) + len(entry_text) > 3500:
            embed_chunks.append(current_chunk)
            current_chunk = entry_text
        else:
            current_chunk += entry_text

    if current_chunk:
        embed_chunks.append(current_chunk)

    # ✨ THE FIX: Tally exactly +1 per unique person who caused a shift in this check run
    for unique_mover in movers_in_this_run:
        history_data["user_counts"][unique_mover] = history_data["user_counts"].get(unique_mover, 0) + 1

    save_history(history_data)

    # Send out the embeds cleanly
    for idx, chunk in enumerate(embed_chunks):
        title = "🚨 Channel Position Changes Detected!" if idx == 0 else "🚨 Continuation of Changes..."
        alert_embed = discord.Embed(
            title=title,
            description=chunk,
            color=0xFF0000
        )
        if idx == len(embed_chunks) - 1:
            await ctx.send(embed=alert_embed, view=HistoryView())
        else:
            await ctx.send(embed=alert_embed)
@bot.command(name="migrate_proofs")
async def migrate_proofs_command(ctx):
    """
    Scans the source proofs channel, downloads all historical image attachments, 
    and transfers ONLY the raw images to the destination channel in chunks of 10.
    """
    # Role or permission checkpoint
    staff_role = ctx.guild.get_role(STAFF_ROLE_ID)
    if staff_role not in ctx.author.roles and not ctx.author.guild_permissions.administrator:
        return await ctx.send("❌ **Access Denied:** Staff privileges required.", delete_after=10)

    source_channel = bot.get_channel(SOURCE_CHANNEL_ID)
    dest_channel = bot.get_channel(DESTINATION_CHANNEL_ID)

    if not source_channel or not dest_channel:
        return await ctx.send("❌ **Configuration Error:** Could not locate source or destination channel.")

    status_msg = await ctx.send("⚙️ *Processing image transfer archive pipeline...*")
    pending_files = []

    try:
        async for message in source_channel.history(limit=MIGRATION_LIMIT, oldest_first=True):
            if message.attachments:
                for attachment in message.attachments:
                    # Target only standard image extensions
                    if any(attachment.filename.lower().endswith(ext) for ext in ['.png', '.jpg', '.jpeg', '.webp', '.gif']):
                        try:
                            file_object = await attachment.to_file()
                            pending_files.append(file_object)
                        except:
                            continue

                        # Send completely raw images once the buffer hits Discord's 10-file maximum cap
                        if len(pending_files) == 10:
                            await dest_channel.send(files=pending_files)
                            pending_files.clear()
                            await asyncio.sleep(1.5) # Protects against aggressive global rate limits

        # Dump any remaining raw images left over in the array buffer
        if pending_files:
            await dest_channel.send(files=pending_files)
            pending_files.clear()

        await status_msg.edit(content="✅ **Transfer complete.** All previous images have been securely transferred.")

    except Exception as e:
        await ctx.send(f"❌ **Critical Error:** `{e}`")
# ==============================================================================
# PHASE 7: INITIALIZATION
# ==============================================================================

if __name__ == "__main__":
    # Ensure all data files exist before bot start
    for file in [DATA_CORE, MATCH_CORE, TREASURY_CORE]:
        if not os.path.exists(file):
            with open(file, 'w') as f:
                json.dump({"registry": {}, "market_active": {}, "pending_claims": [], "processed_claims": []}, f)
    
    # WARNING: Keep your token secure.
    bot.run("MTUwMTYwMTQyMDU5ODU3NTI4NA.GZaXmy.GB8aCKk52w_C-wLF-i9j8RKwQWtj-w_Iex9bVI")
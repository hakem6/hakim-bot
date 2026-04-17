from telethon import TelegramClient, events, functions, types
import re
import asyncio
import os
import requests
import base64

# --- بياناتك اللي ما تتغير ---
api_id = 33641667
api_hash = 'fe7406cfbffaad5fefd1727d9c01689e'
CLARIFAI_KEY = '3bf62c7f4c104c8caac7f1c22a93bd83'

# الجلسة محفوظة باسم hakim_session
client = TelegramClient('hakim_session', api_id, api_hash)

# --- دالة كشف الصور ---
def check_image_safety_lite(file_path):
    try:
        with open(file_path, "rb") as f:
            base64_image = base64.b64encode(f.read()).decode('utf-8')
        headers = {'Authorization': f'Key {CLARIFAI_KEY}', 'Content-Type': 'application/json'}
        payload = {"inputs": [{"data": {"image": {"base64": base64_image}}}]}
        url = "https://api.clarifai.com/v2/models/moderation-recognition/outputs"
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        if response.status_code == 200:
            concepts = response.json()['outputs'][0]['data']['concepts']
            for concept in concepts:
                if concept['name'] in ['nsfw', 'nude', 'gore', 'identity_document'] and concept['value'] > 0.85:
                    return True
        return False
    except: return False

@client.on(events.NewMessage(outgoing=True))
async def hakim_supreme_engine(event):
    text = event.raw_text
    chat_id = event.chat_id

    if text.startswith("يا حاكم"):
        # 1. قائمة الأوامر
        if "الأوامر" in text or "اوامر" in text:
            await event.edit(
                "🔱 أوامر السيادة المطلقة (نسخة الحاكم):**\n\n"
                "• يا حاكم احذف [عدد]\n"
                "• يا حاكم احذف خاصي مع الكل\n"
                "• يا حاكم ذيع بكل الكروبات [الرسالة]\n"
                "• يا حاكم شلونك\n\n"
                "🛡 **الرادار شغال يا بطل."
            )

        # 2. حذف الخاص مع الكل
        elif "احذف خاصي مع الكل" in text:
            await event.edit("🌪 جاري تصفية الخاص طرفين ببطء...")
            count = 0
            async for dialog in client.iter_dialogs():
                if dialog.is_user and not dialog.entity.bot:
                    try:
                        async for msg in client.iter_messages(dialog.id, from_user='me'):
                            await msg.delete(revoke=True)
                        await client.delete_dialog(dialog.id)
                        count += 1
                        await asyncio.sleep(2.5) 
                    except: continue
            await client.send_message('me', f"✅ تمت تصفية {count} محادثة.")

        # 3. إذاعة
        elif "ذيع بكل الكروبات" in text:
            msg_to_send = text.replace("يا حاكم ذيع بكل الكروبات", "").strip()
            await event.edit("📢 جاري الإذاعة...")
            async for dialog in client.iter_dialogs():
                if dialog.is_group:
                    try:
                        await client.send_message(dialog.id, msg_to_send)
                        await asyncio.sleep(2)
                    except: continue
            await event.respond("✅ تمت الإذاعة.")

        # 4. حذف عدد
        elif "احذف" in text and any(char.isdigit() for char in text):
            nums = re.findall(r'\d+', text)
            if nums:
                count = int(nums[0])
                await event.edit(f"🚀 جاري حذف {count} رسالة...")
                async for msg in client.iter_messages(chat_id, limit=count, from_user='me'):
                    await msg.delete()

        # 5. فحص الحالة
        elif "شلونك" in text:
            await event.edit("🔥 بخير ما دامك بخير يا حاكم، الأوامر جاهزة!")

# --- هذا الجزء هو اللي كان ناقصك (المحرك) ---
print("🔱 سكربت الحاكم بدأ العمل الآن.. أرسل (يا حاكم الاوامر) في أي محادثة.")
client.start()
client.run_until_disconnected()
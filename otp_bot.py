import logging
import random
import time
from telegram import Update, ForceReply
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

# --- ১. গুরুত্বপূর্ণ ভেরিয়েবল সেটআপ করুন ---
# @BotFather থেকে পাওয়া আপনার টোকেন এখানে দিন
BOT_TOKEN = "7948434788:AAGSgrG3hJXBcQ5VeYEg7LW0FuGCURU0qWM" 

# OTP এবং সময় সংরক্ষণের জন্য একটি ডিকশনারি (এটি ডাটাবেসের বিকল্প হিসেবে ব্যবহার করা হয়েছে)
# আসল প্রজেক্টে MongoDB/PostgreSQL ব্যবহার করা উচিত।
user_data = {} 
OTP_EXPIRY_SECONDS = 300 # OTP 5 মিনিট (300 সেকেন্ড) পরে শেষ হবে

# লোগিং সেটআপ (ত্রুটি বা তথ্য দেখার জন্য)
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# --- ২. OTP তৈরির ফাংশন ---
def generate_otp():
    # একটি সহজ 6-সংখ্যার র্যান্ডম OTP তৈরি করা
    return str(random.randint(100000, 999999))

# --- ৩. /start কমান্ডের জন্য হ্যান্ডলার ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    await update.message.reply_html(
        f"হাই {user.mention_html()}! 👋\n"
        "আমি আপনার OTP এবং টিম নম্বর বট।\n"
        "OTP পেতে /getotp টাইপ করুন।",
        reply_markup=ForceReply(selective=True),
    )

# --- ৪. /getotp কমান্ডের জন্য হ্যান্ডলার (OTP জেনারেশন) ---
async def get_otp(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.message.chat_id
    
    # নতুন OTP তৈরি করুন
    new_otp = generate_otp()
    expiry_time = time.time() + OTP_EXPIRY_SECONDS # বর্তমান সময়ের সাথে মেয়াদ যোগ করা

    # ডেটাবেসে (এখানে ডিকশনারিতে) OTP এবং মেয়াদ সেভ করা
    user_data[chat_id] = {
        'otp': new_otp,
        'expiry': expiry_time,
        'team_number': "T-475" # এখানে আপনি ইউজারের জন্য একটি টিম নম্বর সেট করতে পারেন
    }

    # ইউজারের কাছে OTP এবং টিম নম্বর পাঠানো
    await update.message.reply_text(
        f"আপনার ওয়ান টাইম পাসওয়ার্ড (OTP) হল: **{new_otp}**\n"
        f"আপনার টিম নম্বর (Team Number) হল: **{user_data[chat_id]['team_number']}**\n"
        f"এই OTP টি ৫ মিনিটের জন্য বৈধ থাকবে।",
        parse_mode="Markdown"
    )
    logging.info(f"OTP generated for Chat ID {chat_id}: {new_otp}")

# --- ৫. /verify [OTP] কমান্ডের জন্য হ্যান্ডলার (OTP ভেরিফিকেশন) ---
async def verify_otp(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.message.chat_id
    
    if len(context.args) < 1:
        await update.message.reply_text("অনুগ্রহ করে OTP টি টাইপ করুন। উদাহরণ: /verify 123456")
        return

    user_input_otp = context.args[0]
    
    # ইউজারের ডেটা চেক করা
    if chat_id not in user_data:
        await update.message.reply_text("দয়া করে আগে /getotp কমান্ড ব্যবহার করে একটি OTP তৈরি করুন।")
        return
        
    saved_data = user_data[chat_id]
    
    # মেয়াদ শেষ হয়েছে কিনা তা দেখা
    if time.time() > saved_data['expiry']:
        await update.message.reply_text("দুঃখিত! এই OTPটির মেয়াদ শেষ হয়ে গেছে। নতুন OTP পেতে /getotp টাইপ করুন।")
        del user_data[chat_id] # মেয়াদ শেষ হলে ডাটাবেস থেকে মুছে ফেলা
        return
        
    # OTP মেলানো
    if user_input_otp == saved_data['otp']:
        await update.message.reply_text("✅ OTP সফলভাবে যাচাই করা হয়েছে! আপনি সিস্টেমে লগইন করতে পারেন।")
        # সফল ভেরিফিকেশনের পর OTP মুছে ফেলা
        del user_data[chat_id] 
    else:
        await update.message.reply_text("❌ ভুল OTP! দয়া করে সঠিক কোডটি লিখুন অথবা নতুন OTP পেতে /getotp টাইপ করুন।")


# --- ৬. বোট রান করার মূল ফাংশন ---
def main() -> None:
    # অ্যাপ্লিকেশন তৈরি করা
    application = ApplicationBuilder().token(BOT_TOKEN).build()

    # কমান্ড হ্যান্ডলার যোগ করা
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("getotp", get_otp))
    application.add_handler(CommandHandler("verify", verify_otp))

    # বোট শুরু করা (Polling ব্যবহার করে)
    logging.info("বোট শুরু হচ্ছে...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from bomber import SMSBomber

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "💣 SMS Bomber v4.0\n"
        "🛠️ با 24 سرویس مختلف\n"
        "برای شروع دستور زیر رو بزن:\n"
        "`/bomb 09123456789 3`\n"
        "عدد آخر تعداد دور حمله‌ست (اختیاری، پیش‌فرض 1)",
        parse_mode="Markdown"
    )

async def bomb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    args = context.args
    if len(args) == 0:
        await update.message.reply_text("❌ شماره رو وارد کن. مثال: `/bomb 09123456789 3`", parse_mode="Markdown")
        return

    phone = args[0]
    count = int(args[1]) if len(args) > 1 else 1

    if not phone.startswith("09") or len(phone) != 11:
        await update.message.reply_text("❌ شماره تلفن نامعتبره!")
        return

    if count < 1 or count > 10:
        await update.message.reply_text("❌ تعداد دور باید بین 1 تا 10 باشه!")
        return

    bomber = SMSBomber(phone)
    await update.message.reply_text(
        f"🚀 شروع حمله به شماره: {phone}\n"
        f"📞 تعداد درخواست‌ها: {count}\n"
        f"🛠️ تعداد سرویس‌ها: {len(bomber.services)}\n"
        + "=" * 20
    )

    successful_attacks = 0
    total_attacks = 0

    for i in range(count):
        round_success = 0
        round_total = 0
        round_report = f"\n🌀 دور {i+1} از {count}\n"

        for service in bomber.services:
            try:
                http_code = service["function"]()
                round_total += 1
                total_attacks += 1
                if http_code in [200, 201, 204]:
                    round_success += 1
                    successful_attacks += 1
                    status = "✅"
                else:
                    status = "❌"
            except:
                round_total += 1
                total_attacks += 1
                status = "❌"

            round_report += f"{service['name']}: {status}\n"

        round_report += f"✅ موفق این دور: {round_success}\n📤 کل این دور: {round_total}"
        await update.message.reply_text(round_report)

        if i < count - 1:
            await update.message.reply_text("⏳ منتظر 2 ثانیه برای دور بعدی...")
    
    # گزارش نهایی
    final_report = (
        f"\n🎯 نتیجه نهایی\n"
        + "=" * 20 + "\n"
        f"📞 شماره: {phone}\n"
        f"🌀 دورهای انجام شده: {count}\n"
        f"✅ درخواست‌های موفق: {successful_attacks}\n"
        f"📤 کل درخواست‌ها: {total_attacks}\n"
    )

    if total_attacks > 0:
        success_rate = (successful_attacks / total_attacks) * 100
        final_report += f"📊 درصد موفقیت: {success_rate:.1f}%\n"

    final_report += f"🛠️ تعداد سرویس‌ها: {len(bomber.services)}\n✅ حمله پایان یافت"
    await update.message.reply_text(final_report)

# اجرای ربات
app = ApplicationBuilder().token("8330920367:AAEaZBMJuhb3KW7z47QfOWVIFMF790mm69E").build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("bomb", bomb))
app.run_polling()
import asyncio

from utils.db_api import Database


async def test():
    db = Database()
    await db.create_pool()

    print("------------------ Jadval yaratamiz -------------------------")
    await db.create_table_users()
    print("------------------ Jadval yaratildi ----------------------")

    print("------------------ Foydalanuvchilar qo'shamiz! ---------------------")
    resp = await db.add_user("12345", "Rahimov Ilhomjon", "input Rahimov Ilhomjon", tg_username=None, phone_number="+998916589340")
    print(resp)
    print("------------- USER qo'shildi! ---------------")

    users = await db.select_users()
    print("Barcha foydalanuvchilar!\n", users)

    user = await db.select_user(fullname="Rahimov Ilhomjon")  # xatolik bo'lmoqda!
    print(f"fullname Rahimov Ilhomjon bo'lgan foydalanuvchi: {user}")

asyncio.run(test())
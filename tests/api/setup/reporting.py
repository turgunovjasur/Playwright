"""API setup runneri va alohida qadamlar uchun umumiy Allure nomlari."""
import allure


STEP_NAMES = {
    "00": "Yangi kompaniya yaratish shartlarini tekshirish",
    "01": "Yuridik shaxs yaratish",
    "02": "Filial yaratish va yuridik shaxsga bog‘lash",
    "03": "Filialda ish zonasini yaratish",
    "04": "Shtatni ish zonasi va administrator roliga bog‘lash",
    "05": "Foydalanuvchi uchun jismoniy shaxs yaratish",
    "06": "Foydalanuvchi yaratish va filialga bog‘lash",
    "07": "Foydalanuvchiga shakl va hisobotlarni biriktirish",
    "08": "Administrator rolining huquqlarini sozlash",
    "09": "Administrator roliga shakllarni biriktirish",
    "10": "ERP litsenziyasini sotib olish",
    "11": "ERP litsenziyasini foydalanuvchiga biriktirish",
    "12": "Foydalanuvchi parolini tasdiqlash va qayta kirish",
    "13": "So‘mdagi narx turini ish zonasiga bog‘lash",
    "14": "Dollardagi narx turini ish zonasiga bog‘lash",
    "15": "Bugungi valyuta kursini saqlash va tekshirish",
    "16": "To‘lov turlarini filialga biriktirish",
    "17": "Ish zonasi uchun TMZ to‘plamini yaratish",
    "18": "Mahsulot yaratish va so‘mdagi narxini belgilash",
    "19": "Mahsulot yaratish va dollardagi narxini belgilash",
    "20": "Jismoniy shaxsni mijoz sifatida ro‘yxatdan o‘tkazish",
    "21": "Ish zonasiga ombor, kassa va savdo ma’lumotlarini biriktirish",
    "22": "Filialning asosiy omborini tekshirish",
    "23": "Boshlang‘ich ombor qoldiqlarini kirim qilish",
    "24": "Ikki mahsulotning ombordagi qoldig‘ini tekshirish",
    "25": "Qabul qiluvchi filial va uning operatorini tayyorlash",
}

SETUP_LABELS = {"epic": "API", "feature": "API · Setup", "story": "API · Muhitni tayyorlash"}


def setup_title(test_name):
    _, number, _ = test_name.split("_", 2)
    return f"API-{number} · {STEP_NAMES[number]}"


def api_setup_case(function):
    allure.title(setup_title(function.__name__))(function)
    for label, value in SETUP_LABELS.items():
        allure.label(label, value)(function)
    return function

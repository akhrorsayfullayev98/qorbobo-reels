"""Har bir manzaraning o'z izohi. Ro'yxatda yo'q rasmga izoh.txt dagi umumiy matn qo'yiladi."""
OXIRI = """

Yangi yilingiz bilan! 2027-yil uyingizga sogʻliq, baraka va quvonch olib kelsin 🎄✨

Video sunʼiy intellekt yordamida yaratildi.

#yangiyil #2027 #qorbobo #qish #tabiat"""
IZOHLAR = {
    "Moraine Lake (Unsplash xr5whzQaers).jpg":
        "Togʻlar bagʻridagi Moraine koʻli sekin-asta muzlaydi ❄️\nSuv toʻlqinlaridan jimjit muzgacha, oxirigacha tomosha qiling.",
    "Picturesque mountain valley (Unsplash).jpg":
        "Ulugʻvor choʻqqi va uning etagiga tushgan birinchi qor 🏔️\nBahordan qishga bir lahzada.",
    "Zelenci 2014 (2).jpg":
        "Sloveniyadagi Zelenci koʻli: oltin kuzdan oppoq qishga 🍂❄️\nSuv qanday muzlashiga eʼtibor bering.",
    "Peaceful Austrian valley (Unsplash).jpg":
        "Yam-yashil Avstriya vodiysiga qish kirib keldi 🏡❄️\nShunday joyda Yangi yilni kim bilan kutib olardingiz?",
    "Mountain lake (Unsplash).jpg":
        "Tilla rang kuz koʻz oʻngingizda qishga aylanadi 🍁❄️\nKoʻl toʻliq muzlaguncha kuzating.",
    "Coastal green mountains valley (Unsplash).jpg":
        "Yashil togʻlar va toʻlqinlar ustiga qor yogʻsa-chi? 🌊❄️\nTasavvurdagi qish ertagi.",
    "Lake in a mountain valley (Unsplash).jpg":
        "Baland togʻdagi sokin koʻl ❄️\nAvval qor, keyin muz, keyin sukunat.",
    "Mountain reflection in a lake (Unsplash).jpg":
        "Togʻ aksi muz ostida asta gʻoyib boʻladi 🏔️❄️\nQishning eng sokin lahzasi.",
    "Serene green mountains (Unsplash).jpg":
        "Yashil yonbagʻirlar oppoq libos kiydi ⛰️❄️\n2026 ketdi, 2027 keldi.",
}


def izoh(nom):
    return IZOHLAR[nom] + OXIRI if nom in IZOHLAR else None

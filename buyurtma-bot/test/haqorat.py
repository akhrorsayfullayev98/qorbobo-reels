"""So'kinish filtri: tutilishi kerak va tutilmasligi kerak bo'lgan matnlar."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); from haqorat import bormi
YOMON = """jalab
Jalablar!
J@lab
жалаб
ahmoq odam ekansan
аҳмоқ
axmoqsan
tentakmisan
qo‘toq
қўтоғим
кўтингга
sikaman
onangni skay
onangni ami
сука
s.u.k.a
s u k a
suuuukaaa
блять
иди нахуй
xuy senga
пошел на хуй
пиздец какой-то
заебал уже
отъебись
долбоёб
dalbayob
гандон
haromi
pidaras
мудак
fuck you
bitch
🖕""".splitlines()
YAXSHI = """Assalomu alaykum, aziz mijozlar! Kirib kelayotgan 2027-yil bilan sizni chin dildan tabriklaymiz! Yangi yil xonadoningizga tinchlik, sog‘lik va baraka olib kelsin. Yangi yilingiz muborak bo‘lsin!
Narxini ko‘taribsiz, ko‘tarmang
Kotib bilan gaplashdim, kotibaga ayting
Mijozlarni jalb qilish, jalabiya sotamiz
Ishlab chiqarish sikli, siklon
Aminga aytdim, amakim, amaliyot
Hujjat, huquq, xudo xohlasa, Huawei, hujum, huddi
Aldoqchi ekansiz, pulimni qaytaring, video yomon chiqibdi
Onangni tabriklayman
Onangizni sizning nomingizdan tabriklaymiz
Nima yebotsan, yeb bo‘ldim, yebo‘ldim
Mudofaa vazirligi
Ebay, ebook, Ebru, EBU, Zebo, Sebil, Ekaterinburg, ебург
Себе, тебе, ребёнок, хлеб, небо, учеба, хуже, художник, хулиган, хутор
Товар, мороз, команда, оскорблять, употреблять, рубля, педикюр, педиатр
Скипидар, страхуй, застрахуйте, сукно, барсук
Murod, Doston, Sikandar, Dilbar, Lola, Loha
A B C klinikasi, 1-variant, +998 90 123 45 67
Qatog‘on, qotib qoldi, qutqaring, o‘toq, qo‘tir
Harom emas, halol taom
Shu matnda «it» va «mol» so‘zlari bor
Assassin, class, Scunthorpe, pashshot""".splitlines()
xato = [("TUTILMADI", s) for s in YOMON if not bormi(s)] + [("BEKORGA TUTILDI", s) for s in YAXSHI if bormi(s)]
for x in xato: print("XATO", *x)
print("OK   haqorat filtri:" if not xato else "XATO haqorat filtri:", len(YOMON), "yomon,", len(YAXSHI), "yaxshi matn"); sys.exit(bool(xato))

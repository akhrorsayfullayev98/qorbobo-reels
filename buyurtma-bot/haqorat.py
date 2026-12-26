"""So'kinish va haqoratli so'zlarni topadi: o'zbekcha (lotin, kirill), ruscha (kirill, lotin) va inglizcha.

Matn avval bitta ko'rinishga keltiriladi (kirill -> lotin, x -> h, «j@lab», «s.u.k.a», «sukaaaa»), keyin so'zma-so'z solishtiriladi.
Butun so'z solishtiriladi, shuning uchun «ko'tarish», «kotib», «jalb», «sikl» kabi oddiy so'zlar tutilmaydi.
Norozilik («aldoqchi», «yomon ishladingiz») haqorat hisoblanmaydi."""
import re
KIRILL = dict(zip("абвгдезийклмнопрстуфхыэқҳ", "abvgdeziyklmnoprstufhieqh")) | {"ж": "j", "ё": "yo", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "sh", "ъ": "", "ь": "", "ю": "yu", "я": "ya", "ў": "o'", "ғ": "g'"}
OTKAZ = str.maketrans(KIRILL | {"x": "h", "@": "a", "$": "s", "0": "o", "3": "e"} | {b: "'" for b in "ʻʼ‘’`´′"})
SOZ = re.compile("|".join((
    # o'zbekcha
    r"jala[bp](?!iy)\w*", r"[qk](o'|o|u)t[oa](q|g')[\w']*", r"ko't(ing(ni|ga|dan)?|inga|ini|iga)?", r"koting(ni|ga)",
    r"sik(ay\w*|am\w*|al\w*|di\w*|ib\w*|ish\w*|ing\w*|tir\w*|e[yl]\w*|sa\w*|ma\w*|kan\w*|vor\w*|yap\w*)?", r"aming(ni|ga)",
    r"harom(i|ilar|zoda\w*)", r"manjalaqi\w*", r"dayy?u[sz]\w*", r"hezalak\w*", r"fohisha\w*", r"it(vachcha|bachcha)\w*",
    r"ahmoq\w*", r"tentak\w*", r"galvars\w*", r"ablah\w*", r"yaramas(lar|san)?", r"besharaf\w*", r"pastkash\w*", r"esh?shak(lar|san|misan)?", r"jinni(san|misan)", r"maraz(san)?",
    # ruscha
    r"d[oa]lb[oa]y?[eo][bp]\w*", r"d[oa]lban\w*", r"g[ao]ndon\w*", r"suk[ai]", r"such(ka|ki|ara)", r"blya(t|d\w*)?", r"(na|po|o|ni)?hu(y|ya|yu|ye|yo|i)(nya|nyu|lo|la|sos\w*|v\w+|ila\w*)?", r"huesos\w*", r"huev\w*",
    r"\w*pizd\w*", r"pezdes", r"p[ie]d[ao]r\w*", r"pidr\w*", r"pedik", r"mudak\w*", r"mudil\w*",
    r"(za|na|vi|u|pri|do|ot|raz|pod)?y?eb(at\w*|al\w*|an\w*|ash\w*|uch\w*|lan\w*|lo|is\w*|nut\w*|ok)", r"(za|vi|na|ot|u)eb(i|u|et)?",
    r"mraz(i|ota)?", r"tvari?", r"ublyud\w*", r"shly?uh\w*", r"debil\w*", r"idiot\w*", r"kretin\w*", r"pridur\w*", r"durak\w*", r"urod(i|ina)?", r"chmo(shnik\w*)?", r"loh(i|san)?", r"zalup\w*", r"g[oa]vno\w*", r"jop(a|u|e|i|oy)", r"svoloch\w*", r"gnida",
    # inglizcha
    r"\w*fuck\w*", r"(bull)?shit(ty)?", r"bitch\w*", r"assholes?", r"cunts?", r"bastards?", r"whores?", r"sluts?")))
IBORA = re.compile(r"\b(onang|enang|opang|singling)\w*\s+(sik|sk[aey]|am[ie]?\b|ko't)|\bit\s+emgan|\byob\s+tv|\bpadar\w*\s+(ga\s+)?la'?nat")

def sodda(matn):
    m = matn.lower().translate(OTKAZ)
    m = re.sub(r"([a-z])\1{2,}", r"\1", m)
    # «s.u.k.a», «s u k a»: bittalab ajratilgan harflar qo'shiladi
    return re.sub(r"(?<![\w'])[a-z](?:[\s.,*_\-]+[a-z](?![\w'])){2,}", lambda t: re.sub(r"[^a-z]", "", t[0]), m)

def bormi(matn):
    if "🖕" in matn: return True
    m = sodda(matn)
    return bool(IBORA.search(m)) or any(SOZ.fullmatch(s.strip("'")) for s in re.findall(r"[a-z']+", m))

#!/usr/bin/env python3
"""Генератор многостраничного демо-сайта Regia Flowers."""
import json, os, html

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs")
WA = "77004312008"
IG = "https://www.instagram.com/regia/"
GIS = "https://2gis.kz/almaty/search/%D0%96%D0%B0%D0%BC%D0%B1%D1%8B%D0%BB%D0%B0%20172%D0%B2"

def e(s): return html.escape(s, quote=True)
def t(ru, kz, tag="span", cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} data-kz="{e(kz)}">{e(ru)}</{tag}>'

def money(n): return f"{n:,}".replace(",", " ") + " ₸"

# ---------------- данные ----------------
CATS = [
  dict(id="roses", ru="Розы", kz="Раушандар", img="b4",
       lede=("Классические, кустовые и французские розы — в фирменной упаковке с атласной лентой.",
             "Классикалық, бұталы және француз раушандары — фирмалық қаптамада, атлас таспамен.")),
  dict(id="mixed", ru="Сборные букеты", kz="Аралас гүл шоқтары", img="b6",
       lede=("Авторские сочетания роз, хризантем и эвкалипта — для любого повода.",
             "Раушан, хризантема және эвкалипттің авторлық үйлесімдері — кез келген себепке.")),
  dict(id="in-box", ru="В коробке", kz="Қораптағы", img="b5",
       lede=("Цветы в нашей брендированной коробке — подарок, который не нужно ставить в вазу.",
             "Біздің фирмалық қораптағы гүлдер — вазаға қоюдың қажеті жоқ сыйлық.")),
  dict(id="peonies", ru="Пионы", kz="Пиондар", img="b8",
       lede=("Ароматные пионы в сезон — беспроигрышный выбор.", "Маусымдағы хош иісті пиондар — ұтылмайтын таңдау.")),
]
CAT = {c["id"]: c for c in CATS}

P = [
  dict(slug="kak-ona", cats=["roses"], price=41000, imgs=["b7"], flag=("Хит", "Хит"),
       ru="Букет «Как она»", kz="«Ол сияқты» гүл шоғы",
       d=("Нежный, неповторимый и изысканный — пионовидные кустовые розы с фирменной лентой", "Нәзік, қайталанбас, талғампаз — фирмалық таспасы бар пион тәрізді бұталы раушандар"),
       who=["love","mom"], pop=10),
  dict(slug="french-roses", cats=["roses","in-box"], price=21000, imgs=["b5"], flag=("В коробке", "Қорапта"),
       ru="Французские розы в коробке", kz="Қораптағы француз раушандары",
       d=("Французские розы с эвкалиптом в нашей брендированной коробке", "Біздің фирмалық қораптағы эвкалипті француз раушандары"),
       who=["love","mom","colleague"], pop=9),
  dict(slug="eileen", cats=["roses"], price=20700, imgs=["b4"],
       ru="Кустовые розы «Эйлин»", kz="«Эйлин» бұталы раушандары",
       d=("Яркая сборка из кустовых роз сорта Эйлин", "Эйлин сортты бұталы раушандардан жасалған жарқын шоқ"),
       who=["love","friend"], pop=8),
  dict(slug="nezhneyshiy", cats=["roses"], price=18900, imgs=["b1"],
       ru="Нежнейший букет", kz="Ең нәзік гүл шоғы",
       d=("Кремовые розы с эвкалиптом в крафтовой упаковке", "Крафт қаптамадағы эвкалипті кремді раушандар"),
       who=["mom","colleague","friend"], pop=8),
  dict(slug="aromatnye-piony", cats=["peonies"], price=37500, imgs=["b8"], flag=("Сезонный", "Маусымдық"),
       ru="Ароматные пионы", kz="Хош иісті пиондар",
       d=("Розовые пионы с ромашкой — беспроигрышный выбор", "Түймедақ қосылған қызғылт пиондар — ұтылмайтын таңдау"),
       who=["love","mom"], pop=8),
  dict(slug="persikovoe-oblako", cats=["mixed"], price=32900, imgs=["b6"],
       ru="Персиковое облако", kz="Шабдалы бұлты",
       d=("Пионовидные розы, белые хризантемы и эвкалипт с фирменной лентой", "Пион тәрізді раушандар, ақ хризантемалар және эвкалипт"),
       who=["mom","love","colleague"], pop=7),
  dict(slug="teplye-priznaniya", cats=["mixed"], price=15000, imgs=["b3"], flag=("Открытка в подарок", "Ашықхат сыйлыққа"),
       ru="Букет для тёплых признаний", kz="Жылы сезімдерге арналған шоқ",
       d=("Коралловые розы и хризантемы. Витамины и открытка в подарок", "Маржан түсті раушандар мен хризантемалар. Витаминдер мен ашықхат сыйлыққа"),
       who=["love","friend","mom"], pop=9),
  dict(slug="rozy-i-hrizantemy", cats=["mixed"], price=15000, imgs=["b2"],
       ru="Розы и хризантемы", kz="Раушандар мен хризантемалар",
       d=("Красивое сочетание пионовидных роз и белых хризантем", "Пион тәрізді раушандар мен ақ хризантемалардың әдемі үйлесімі"),
       who=["friend","colleague","self"], pop=7),
  dict(slug="bouquet", cats=["mixed"], price=15000, frm=True, imgs=["b6"], type="bouquet", flag=("Под ваш бюджет", "Бюджетіңізге"),
       ru="Букет под ваш бюджет", kz="Бюджетіңізге сай гүл шоғы",
       d=("Флорист соберёт авторский букет под вашу сумму и пожелания", "Флорист сіздің сомаңыз бен тілегіңізге сай авторлық шоқ жинайды"),
       who=["love","mom","colleague","friend","self"], pop=6),
]
PS = {p["slug"]: p for p in P}
STRAW = []
CAKES = []
BUDGETS = [15000,20000,25000,30000,40000,50000]
FLAVORS = []
ADDONS = []

DATA = dict(wa=WA, products=[dict(slug=p["slug"], ru=p["ru"], kz=p["kz"], price=p["price"], frm=p.get("frm",False), img=p["imgs"][0],
            type=p.get("type","fixed"), who=p["who"], pop=p["pop"], cats=p["cats"]) for p in P],
            straw=STRAW, cakes=CAKES, budgets=BUDGETS, flavors=FLAVORS)

# ---------------- общие куски ----------------
def svg(name):
    S = {
      "pin":'<svg viewBox="0 0 24 24"><path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/></svg>',
      "bag":'<svg viewBox="0 0 24 24"><path d="M5 8h14l-1 12H6L5 8z"/><path d="M9 8a3 3 0 0 1 6 0"/></svg>',
      "gift":'<svg viewBox="0 0 24 24"><rect x="3" y="8" width="18" height="4"/><path d="M5 12v8h14v-8M12 8v12M12 8S10 3 7.5 4.5 9 8 12 8zm0 0s2-5 4.5-3.5S15 8 12 8z"/></svg>',
      "burger":'<svg viewBox="0 0 24 24" fill="none"><path d="M3 7h18M3 12h18M3 17h18"/></svg>',
      "l":'<svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg>',
      "r":'<svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg>',
      "ig":'<svg viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".6"/></svg>',
      "wa":'<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm4.5 12.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.3 2.2 2.2 0 0 0 .1-1.3c0-.1-.2-.2-.4-.3z"/></svg>',
      "filter":'<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M4 6h16M7 12h10M10 18h4"/></svg>',
    }
    return S[name]

NAV = [
  ("catalog", "Все букеты", "Барлық шоқтар"),
  ("roses", "Розы", "Раушандар"),
  ("mixed", "Сборные", "Аралас"),
  ("in-box", "В коробке", "Қорапта"),
  ("peonies", "Пионы", "Пиондар"),
  ("p/bouquet", "Под ваш бюджет", "Бюджетке сай"),
  ("delivery", "Доставка", "Жеткізу"),
]

def mega(R, cur):
    def li(href, ru, kz): return f'<li><a href="{R}{href}">{t(ru,kz)}</a></li>'
    cols = (
      f'<div><h6>{t("Каталог","Каталог")}</h6><ul>'
      + li("catalog.html","Все букеты","Барлық шоқтар")
      + "".join(li(c["id"]+".html", c["ru"], c["kz"]) for c in CATS) + "</ul></div>"
      f'<div><h6>{t("По бюджету","Бюджет бойынша")}</h6><ul>'
      + li("catalog.html?max=20000","До 20 000 ₸","20 000 ₸-ге дейін")
      + li("catalog.html?min=20000&max=30000","20 000–30 000 ₸","20 000–30 000 ₸")
      + li("catalog.html?min=30000&max=40000","30 000–40 000 ₸","30 000–40 000 ₸")
      + li("catalog.html?min=40000","От 40 000 ₸","40 000 ₸-ден бастап") + "</ul></div>"
      f'<div><h6>{t("Особенное","Ерекше")}</h6><ul>'
      + li("gift-finder.html","Букет за 30 секунд","30 секундта гүл шоғы")
      + li("p/bouquet.html","Букет под бюджет","Бюджетке сай гүл шоғы")
      + li("in-box.html","Цветы в коробке","Қораптағы гүлдер") + "</ul></div>"
    )
    feat = (f'<div class="feat"><a href="{R}p/kak-ona.html"><img src="{R}img/b7.webp" alt="" loading="lazy">{t("Хит: «Как она»","Хит: «Ол сияқты»")}</a>'
            f'<a href="{R}in-box.html"><img src="{R}img/b5.webp" alt="" loading="lazy">{t("Цветы в коробке","Қораптағы гүлдер")}</a></div>')
    return f'<div class="mega"><div class="wrap">{cols}{feat}</div></div>'

def header(R, cur):
    navs = ""
    for i,(href, ru, kz) in enumerate(NAV):
        c = ' class="cur"' if href == cur else ""
        m = mega(R, cur) if i == 0 else ""
        navs += f'<div><a href="{R}{href}.html"{c}>{t(ru,kz)}</a>{m}</div>'
    dnav = "".join(f'<a href="{R}{h}.html">{t(ru,kz)}</a>' for h,ru,kz in NAV[:5])
    dnav += f'<a href="{R}gift-finder.html">{t("Букет за 30 секунд","30 секундта гүл шоғы")}</a><a href="{R}delivery.html">{t("Доставка","Жеткізу")}</a><a href="{R}about.html">{t("О нас и контакты","Біз туралы және байланыс")}</a>'
    return f'''<div class="ann" role="region" aria-label="Объявления"><div class="wrap"><p class="ann-msg" id="ann"></p></div></div>
<header class="hdr">
  <div class="wrap hdr-top">
    <div class="hdr-l">
      <button class="burger" id="burger" type="button" aria-label="Меню">{svg("burger")}</button>
      <a class="hdr-info" href="{R}about.html">{svg("pin")}{t("Доставка по Алматы","Алматы бойынша жеткізу")}<span>{t("Заказ онлайн в любое время","Кез келген уақытта онлайн тапсырыс")}</span></a>
    </div>
    <a class="logo" href="{R}index.html" aria-label="Regia Flowers — главная"><span class="logo-box">REGIA</span><span class="logo-sub">FLOWERS · ALMATY</span></a>
    <div class="hdr-r">
      <div class="lang" role="group" aria-label="Язык"><button type="button" data-lang="ru">RU</button><button type="button" data-lang="kz">KZ</button></div>
      <a class="ico" href="{R}gift-finder.html" aria-label="Подобрать букет" title="Букет за 30 секунд">{svg("gift")}</a>
      <a class="ico" href="{R}cart.html" aria-label="Корзина">{svg("bag")}<span class="cnt" id="cnt"></span></a>
    </div>
  </div>
  <nav class="nav wrap" aria-label="Разделы">{navs}</nav>
</header>
<div class="drawer" id="drawer" aria-hidden="true"><div class="bg" data-close></div><div class="pane"><button class="x" type="button" data-close aria-label="Закрыть">✕</button><nav>{dnav}</nav>
<div class="meta">{t("Доставка цветов по Алматы","Алматы бойынша гүл жеткізу")}<br><a class="u" href="https://wa.me/{WA}">{t("Написать в WhatsApp","WhatsApp-қа жазу")}</a></div></div></div>'''

def footer(R):
    cat = "".join(f'<li><a href="{R}{c["id"]}.html">{t(c["ru"],c["kz"])}</a></li>' for c in CATS)
    return f'''<footer class="ftr"><div class="wrap">
  <div class="cols">
    <div><h5>{t("Каталог","Каталог")}</h5><ul>{cat}<li><a href="{R}catalog.html">{t("Весь каталог","Барлық каталог")}</a></li></ul></div>
    <div><h5>{t("Покупателям","Сатып алушыларға")}</h5><ul>
      <li><a href="{R}gift-finder.html">{t("Букет за 30 секунд","30 секундта гүл шоғы")}</a></li>
      <li><a href="{R}p/bouquet.html">{t("Букет под ваш бюджет","Бюджетке сай гүл шоғы")}</a></li>
      <li><a href="{R}delivery.html">{t("Доставка и оплата","Жеткізу және төлем")}</a></li>
      <li><a href="{R}about.html">{t("О нас и контакты","Біз туралы және байланыс")}</a></li>
      <li><a href="{R}cart.html">{t("Корзина","Себет")}</a></li></ul></div>
    <div><h5>{t("Есть вопрос?","Сұрағыңыз бар ма?")}</h5>
      <p>{t("Нужен особый букет, свадебная флористика или цветы для мероприятия? Напишите — ответим в WhatsApp.","Ерекше гүл шоғы, үйлену тойы флористикасы немесе іс-шараға гүл керек пе? Жазыңыз — WhatsApp-та жауап береміз.")}</p>
      <a class="btn wa" href="https://wa.me/{WA}" target="_blank" rel="noopener">{svg("wa")}{t("Спросить в WhatsApp","WhatsApp-та сұрау")}</a>
      <div class="soc"><a href="{IG}" target="_blank" rel="noopener">{svg("ig")}@regia</a></div>
    </div>
  </div>
  <div class="base"><span>© Regia Flowers · Алматы</span><span>{t("Демо-версия сайта · Kodtau Tech","Сайттың демо-нұсқасы · Kodtau Tech")}</span></div>
</div></footer>
<div class="toast" id="toast" role="status" aria-live="polite"></div>'''

def page(path, title, desc, body, cur="", R=""):
    doc = f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#FFFFFF">
<meta name="robots" content="noindex">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Jost:wght@300;400;500;600&family=Caveat:wght@500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{R}assets/style.css">
</head>
<body data-root="{R}">
{header(R, cur)}
<main>
{body}
</main>
{footer(R)}
<script src="{R}assets/data.js"></script>
<script src="{R}assets/app.js"></script>
</body>
</html>
'''
    full = os.path.join(OUT, path); os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(doc)

def tile(p, R):
    fl = f'<span class="flag">{t(*p["flag"])}</span>' if p.get("flag") else ""
    pr = ("от " if p.get("frm") else "") + money(p["price"])
    prk = ("" if not p.get("frm") else "") + money(p["price"]) + (" бастап" if p.get("frm") else "")
    return (f'<a class="tile" href="{R}p/{p["slug"]}.html" data-price="{p["price"]}" data-pop="{p["pop"]}" data-cats="{" ".join(p["cats"])}">'
            f'<div class="ph"><img src="{R}img/{p["imgs"][0]}.webp" alt="{e(p["ru"])}" loading="lazy">{fl}</div>'
            f'<div class="nm">{t(p["ru"],p["kz"])}</div><div class="pr">{t(pr, prk)}</div></a>')

# ---------------- главная ----------------
def home():
    R = ""
    slides = [
      (("Авторские букеты","Авторлық гүл шоқтары"), ("Смотреть букеты","Шоқтарды көру"), "catalog.html", ["b7","b5","b2"]),
      (("Розы в фирменной упаковке","Фирмалық қаптамадағы раушандар"), ("Выбрать розы","Раушан таңдау"), "roses.html", ["b4","b1","b7"]),
      (("Сборные букеты","Аралас гүл шоқтары"), ("Смотреть","Көру"), "mixed.html", ["b6","b3","b8"]),
    ]
    sl = ""
    for i,(h,a,href,imgs) in enumerate(slides):
        lz = ' loading="lazy"' if i else ""
        pics = "".join(f'<img src="img/l/{im}.webp" alt=""{lz}>' for im in imgs)
        sl += f'<div class="slide{" on" if i==0 else ""}"><div class="pics">{pics}</div><div class="txt"><h2>{t(*h)}</h2><a href="{href}">{t(*a)}</a></div></div>'
    dots = "".join(f'<button type="button" class="{"on" if i==0 else ""}" aria-label="Слайд {i+1}"></button>' for i in range(len(slides)))
    picks = sorted([p for p in P if p.get("type") != "bouquet"], key=lambda p: -p["pop"])[:8]
    rail = "".join(tile(p, R) for p in picks)
    cats = "".join(f'<a class="cat" href="{c["id"]}.html"><div class="ph"><img src="img/{c["img"]}.webp" alt="" loading="lazy"></div><b>{t(c["ru"],c["kz"])}</b>{t("Смотреть","Көру")}</a>' for c in CATS)
    body = f'''
<section class="hero" aria-label="Главное">
  <div class="slides" id="slides">{sl}</div>
  <button class="harr l" type="button" data-sl="-1" aria-label="Назад">{svg("l")}</button>
  <button class="harr r" type="button" data-sl="1" aria-label="Вперёд">{svg("r")}</button>
  <div class="dots" id="dots">{dots}</div>
</section>

<section class="blk"><div class="wrap">
  <div class="rail-h"><h2 class="h-sec">{t("Regia Flowers picks: хиты недели","Regia Flowers picks: апта хиттері")}</h2>
    <div class="rail-ctrl"><button type="button" data-rail="-1" aria-label="Назад">{svg("l")}</button><button type="button" data-rail="1" aria-label="Вперёд">{svg("r")}</button></div></div>
  <div class="rail" id="rail">{rail}</div>
</div></section>

<section class="blk" style="padding-top:0"><div class="wrap"><div class="cats">{cats}</div></div></section>

<section class="band">
  <p class="k">{t("не знаете, какой букет выбрать?","қай шоқты таңдарыңызды білмейсіз бе?")}</p>
  <h2 class="h-big">{t("Букет за 30 секунд","30 секундта гүл шоғы")}</h2>
  <p>{t("Ответьте на три вопроса — кому, по какому поводу и на какую сумму. Мы предложим букет и текст открытки.","Үш сұраққа жауап беріңіз — кімге, қандай себеппен және қанша сомаға. Біз гүл шоғы мен ашықхат мәтінін ұсынамыз.")}</p>
  <a class="btn" href="gift-finder.html">{t("Подобрать букет","Шоқ таңдау")}</a>
</section>

<section class="blk"><div class="wrap">
  <h2 class="h-big" style="text-align:center;margin-bottom:34px">{t("Мир Regia Flowers","Regia Flowers әлемі")}</h2>
  <div class="ed">
    <div><a href="p/bouquet.html" class="ph"><img src="img/l/b6.webp" alt="" loading="lazy"></a><h3>{t("Букет под ваш бюджет","Бюджетіңізге сай шоқ")}</h3><p>{t("Назовите сумму и любимые цветы — флорист соберёт авторский букет.","Соманы және сүйікті гүлдерді айтыңыз — флорист авторлық шоқ жинайды.")}</p><a class="link" href="p/bouquet.html">{t("Заказать","Тапсырыс беру")}</a></div>
    <div><a href="cart.html" class="ph"><img src="img/l/b3.webp" alt="" loading="lazy"></a><h3>{t("Открытка с вашими словами","Сіздің сөздеріңізбен ашықхат")}</h3><p>{t("Напишите текст при заказе — и сразу увидите, как будет выглядеть открытка.","Тапсырыс кезінде мәтінді жазыңыз — ашықхаттың қалай көрінетінін бірден көресіз.")}</p><a class="link" href="cart.html">{t("Попробовать","Байқап көру")}</a></div>
    <div><a href="delivery.html" class="ph"><img src="img/l/b5.webp" alt="" loading="lazy"></a><h3>{t("Доставка по Алматы","Алматы бойынша жеткізу")}</h3><p>{t("Укажите дату, время и адрес — привезём букет точно к нужному моменту.","Күнді, уақытты және мекенжайды көрсетіңіз — шоқты дәл уақытында жеткіземіз.")}</p><a class="link" href="delivery.html">{t("Подробнее","Толығырақ")}</a></div>
  </div>
</div></section>

<section class="blk" style="background:var(--cream)"><div class="wrap split">
  <div class="ph"><img src="img/l/b4.webp" alt="" loading="lazy"></div>
  <div class="tx">
    <h2 class="h-big">{t("Знакомьтесь: Regia Flowers","Танысыңыз: Regia Flowers")}</h2>
    <p>{t("Авторские букеты из роз, пионов и хризантем в нашей фирменной упаковке — брендированные коробки, бумага и атласные ленты.","Біздің фирмалық қаптамадағы раушан, пион және хризантемадан жасалған авторлық шоқтар.")}</p>
    <p>{t("Особый букет или цветы для мероприятия обсудим в WhatsApp.","Ерекше шоқ немесе іс-шараға гүлдерді WhatsApp-та талқылаймыз.")}</p>
    <a class="btn" href="catalog.html">{t("Смотреть каталог","Каталогты көру")}</a>
  </div>
</div></section>

<section class="blk"><div class="wrap"><div class="trust">
  <div><b>{t("Онлайн-заказ","Онлайн тапсырыс")}</b>{t("в любое время","кез келген уақытта")}</div>
  <div><b>{t("Фирменная упаковка","Фирмалық қаптама")}</b>{t("коробки и ленты","қораптар мен таспалар")}</div>
  <div><b>{t("Доставка","Жеткізу")}</b>{t("по всему Алматы","бүкіл Алматы бойынша")}</div>
  <div><b>{t("Открытка","Ашықхат")}</b>{t("с вашим текстом","сіздің мәтініңізбен")}</div>
</div></div></section>'''
    page("index.html", "Regia Flowers — букеты с доставкой по Алматы",
         "Авторские букеты из роз, пионов и хризантем в фирменной упаковке. Заказ онлайн с доставкой по Алматы.", body)

# ---------------- каталог ----------------
def listing(cid):
    R = ""
    allp = cid == "catalog"
    c = None if allp else CAT[cid]
    items = P if allp else [p for p in P if cid in p["cats"]]
    items = sorted(items, key=lambda p: -p["pop"])
    title = ("Все букеты","Барлық шоқтар") if allp else (c["ru"], c["kz"])
    lede = ("Все букеты Regia Flowers: розы, сборные букеты, цветы в коробке и пионы.","Regia Flowers-дың барлық шоқтары: раушандар, аралас шоқтар, қораптағы гүлдер және пиондар.") if allp else c["lede"]
    catf = ""
    if allp:
        catf = f'<div class="fgroup"><b>{t("Раздел","Бөлім")}</b>' + "".join(f'<label><input type="checkbox" name="cat" value="{x["id"]}">{t(x["ru"],x["kz"])}</label>' for x in CATS) + "</div>"
    pf = (f'<div class="fgroup"><b>{t("Цена","Баға")}</b>'
          f'<label><input type="checkbox" name="pr" value="0-20000">{t("До 20 000 ₸","20 000 ₸-ге дейін")}</label>'
          f'<label><input type="checkbox" name="pr" value="20000-30000">20 000 – 30 000 ₸</label>'
          f'<label><input type="checkbox" name="pr" value="30000-40000">30 000 – 40 000 ₸</label>'
          f'<label><input type="checkbox" name="pr" value="40000-999999">{t("От 40 000 ₸","40 000 ₸-ден бастап")}</label></div>')
    extra = ""
    seo = ""
    if allp:
        seo = f'''<div class="seo"><h3>{t("Цветы с доставкой по Алматы","Алматы бойынша гүл жеткізу")}</h3>
<p>{t("Выберите букет, укажите дату, время и адрес — заказ сразу придёт флористу в WhatsApp, он подтвердит детали.","Шоқты таңдап, күнді, уақытты және мекенжайды көрсетіңіз — тапсырыс флористке бірден WhatsApp-қа келеді, ол мәліметтерді растайды.")}</p></div>'''
    body = f'''<div class="wrap">
  <div class="crumbs"><a href="index.html">{t("Главная","Басты бет")}</a><i>/</i>{t(*title)}</div>
  <div class="list-h"><h1 class="h-title">{t(*title)}</h1><p class="lede">{t(*lede)}</p>{extra}</div>
  <div class="lst">
    <aside class="filt" id="filt"><h4>{t("Фильтр","Сүзгі")}</h4>{catf}{pf}</aside>
    <div>
      <div class="ftop"><button class="fbtn" type="button" id="fbtn">{svg("filter")}{t("Фильтр","Сүзгі")}</button><span id="fcount">{len(items)} {t("товаров","тауар")}</span>
        <select id="sort" aria-label="Сортировка"><option value="pop" data-kz="Танымал">Популярные</option><option value="asc" data-kz="Арзанынан">Сначала дешевле</option><option value="desc" data-kz="Қымбатынан">Сначала дороже</option></select></div>
      <div class="pgrid" id="pgrid">{"".join(tile(p, R) for p in items)}<p class="none" id="none" hidden>{t("Ничего не нашлось — попробуйте другой фильтр","Ештеңе табылмады — басқа сүзгіні байқап көріңіз")}</p></div>
    </div>
  </div>
  {seo}
</div>'''
    fn = "catalog.html" if allp else f"{cid}.html"
    page(fn, f"{title[0]} — Regia Flowers, Алматы", f"{title[0]} в Regia Flowers: {lede[0]}", body, cur=("" if allp else cid))

# ---------------- товар ----------------
def product(p):
    R = "../"
    cat = CAT[p["cats"][0]]
    typ = p.get("type", "fixed")
    imgs = p["imgs"]
    thumbs = ""
    if len(imgs) > 1:
        thumbs = '<div class="thumbs">' + "".join(f'<button type="button" class="{"on" if i==0 else ""}" data-img="{R}img/l/{im}.webp"><img src="{R}img/{im}.webp" alt=""></button>' for i,im in enumerate(imgs)) + "</div>"
    price_ru = ("от " if p.get("frm") else "") + money(p["price"])
    price_kz = money(p["price"]) + (" бастап" if p.get("frm") else "")
    opts = ""
    if typ == "straw":
        b = "".join(f'<button type="button" data-v="{n}" data-p="{pr}" class="{"on" if i==0 else ""}">{n} {t("шт","дана")}<small>{money(pr)}</small></button>' for i,(n,pr) in enumerate(STRAW))
        opts = f'<div class="opt"><div class="opt-h"><b>{t("Количество ягод","Жидек саны")}</b><span id="optLbl"></span></div><div class="sizes" data-opt="straw">{b}</div></div>'
    elif typ == "cake":
        b = "".join(f'<button type="button" data-v="{s}" data-p="{pr}" data-w="{w}" data-s="{pp}" class="{"on" if i==1 else ""}">{s}<small>{pp} {t("порц.","үлес")}</small></button>' for i,(s,w,pp,pr) in enumerate(CAKES))
        opts = (f'<div class="opt"><div class="opt-h"><b>{t("Размер","Өлшемі")}</b><span id="optLbl"></span></div><div class="sizes" data-opt="cake">{b}</div></div>'
                f'<div class="opt"><label class="field" style="margin:0"><span>{t("Надпись или пожелания к дизайну","Жазу немесе дизайнға тілек")}</span><input class="inp" id="txt" maxlength="60" placeholder="С днём рождения, мама!" data-kz-ph="Туған күніңмен, анашым!"></label></div>')
    elif typ == "bento":
        opts = (f'<div class="opt"><label class="field" style="margin:0"><span>{t("Надпись на бенто","Бентодағы жазу")}</span><input class="inp" id="txt" maxlength="28" placeholder="Happy birthday" data-kz-ph="Happy birthday"></label>'
                f'<div class="bento-prev"><div class="bento-cake"><span id="bentoTxt">Happy birthday</span></div><p>{t("Так надпись будет выглядеть на торте. Шрифт и цвет крема кондитер подберёт под дизайн.","Жазу тортта осылай көрінеді. Қаріп пен кремнің түсін кондитер дизайнға сай таңдайды.")}</p></div></div>')
    elif typ == "bouquet":
        b = "".join(f'<button type="button" data-v="{v}" data-p="{v}" class="{"on" if i==0 else ""}">{money(v)}</button>' for i,v in enumerate(BUDGETS))
        opts = (f'<div class="opt"><div class="opt-h"><b>{t("Бюджет букета","Гүл шоғының бюджеті")}</b></div><div class="sizes" data-opt="bouquet">{b}</div></div>'
                f'<div class="opt"><label class="field" style="margin:0"><span>{t("Пожелания к букету","Гүл шоғына тілектер")}</span><input class="inp" id="txt" maxlength="120" placeholder="Пионы, нежные оттенки, без лилий" data-kz-ph="Пиондар, нәзік реңктер, лалагүлсіз"></label></div>')
    adds = ""
    if typ != "bouquet" and ADDONS:
        ab = ""
        for s in ADDONS:
            if s == p["slug"]: continue
            a = PS[s]
            ab += f'<button type="button" data-add="{s}" data-p="{a["price"] if s!="strawberry-box" else 4500}"><span class="c"><img src="{R}img/{a["imgs"][-1] if s=="strawberry-box" else a["imgs"][0]}.webp" alt=""></span>{t(a["ru"] if s!="strawberry-box" else "Клубника 9 шт", a["kz"] if s!="strawberry-box" else "Құлпынай 9 дана")}<br>+{money(a["price"] if s!="strawberry-box" else 4500)}</button>'
        adds = f'<div class="opt"><div class="opt-h"><b>{t("Дополните подарок","Сыйлықты толықтырыңыз")}</b><span id="addLbl">+0 ₸</span></div><div class="adds">{ab}</div></div>'
    # вкладки
    desc_ru, desc_kz = p["d"]
    about = f'<p>{t(desc_ru+".", desc_kz+".")}</p><p style="margin-top:8px">{t("Хотите заменить цветы или упаковку? Напишите нам в WhatsApp — подберём.","Гүлдерді немесе қаптаманы ауыстырғыңыз келе ме? WhatsApp-қа жазыңыз — таңдаймыз.")}</p>'
    size = ""
    if typ == "cake":
        rows = "".join(f"<tr><td>{s}</td><td>{w}</td><td>{pp}</td><td>{money(pr)}</td></tr>" for s,w,pp,pr in CAKES)
        size = f'<table><tr><th>{t("Размер","Өлшем")}</th><th>{t("Вес","Салмақ")}</th><th>{t("Порций","Үлес")}</th><th>{t("Цена","Баға")}</th></tr>{rows}</table>'
    elif typ == "straw":
        rows = "".join(f"<tr><td>{n}</td><td>{money(pr)}</td></tr>" for n,pr in STRAW)
        size = f'<table><tr><th>{t("Ягод","Жидек")}</th><th>{t("Цена","Баға")}</th></tr>{rows}</table>'
    deliv = f'''<ul><li>{t("Доставка по всему Алматы — стоимость флорист сообщит при подтверждении.","Бүкіл Алматы бойынша жеткізу — құнын флорист растау кезінде айтады.")}</li>
<li>{t("Укажите дату и удобный интервал — привезём к нужному времени.","Күн мен ыңғайлы аралықты көрсетіңіз — қажетті уақытқа жеткіземіз.")}</li>
<li>{t("Можно доставить анонимно и вложить открытку с вашим текстом.","Жасырын жеткізуге және сіздің мәтініңізбен ашықхат салуға болады.")}</li></ul>'''
    tabs = [("desc", "Описание", "Сипаттама", about)]
    if size: tabs.append(("size", "Размеры и цены", "Өлшемдер мен бағалар", size))
    tabs.append(("del", "Доставка", "Жеткізу", deliv))
    tl = "".join(f'<button type="button" class="{"on" if i==0 else ""}" data-tab="{k}">{t(ru,kz)}</button>' for i,(k,ru,kz,_) in enumerate(tabs))
    tp = "".join(f'<div class="tp" data-tp="{k}"{"" if i==0 else " hidden"}>{c}</div>' for i,(k,_,_,c) in enumerate(tabs))
    related = [x for x in sorted(P, key=lambda x:-x["pop"]) if x["slug"] != p["slug"] and set(x["cats"]) & set(p["cats"])][:4]
    if len(related) < 4: related += [x for x in sorted(P, key=lambda x:-x["pop"]) if x["slug"] != p["slug"] and x not in related][:4-len(related)]
    body = f'''<div class="wrap">
  <div class="crumbs"><a href="{R}index.html">{t("Главная","Басты бет")}</a><i>/</i><a href="{R}{cat["id"]}.html">{t(cat["ru"],cat["kz"])}</a><i>/</i>{t(p["ru"],p["kz"])}</div>
  <div class="pp" id="pp" data-slug="{p["slug"]}" data-type="{typ}" data-price="{p["price"]}" data-frm="{1 if p.get("frm") else 0}">
    <div class="gal"><div class="main"><img id="mainImg" src="{R}img/l/{imgs[0]}.webp" alt="{e(p["ru"])}"></div>{thumbs}</div>
    <div class="pinfo">
      <h1 class="h-title">{t(p["ru"],p["kz"])}</h1>
      <p class="price">{t(price_ru, price_kz)}</p>
      <p class="sub">{t(desc_ru, desc_kz)}</p>
      {opts}{adds}
      <div class="qtyrow"><div class="qty"><button type="button" id="qm" aria-label="Меньше">−</button><span id="qv">1</span><button type="button" id="qp" aria-label="Больше">+</button></div>
        <button class="btn" type="button" id="buy"></button></div>
      <p class="urgent"><i></i><span id="urgent"></span></p>
      <div class="tabs"><div class="tl">{tl}</div>{tp}</div>
    </div>
  </div>
  <section class="blk"><h2 class="h-sec" style="margin-bottom:20px">{t("Вам может понравиться","Сізге ұнауы мүмкін")}</h2><div class="pgrid">{"".join(tile(x, R) for x in related[:3])}</div></section>
</div>'''
    page(f"p/{p['slug']}.html", f"{p['ru']} — {price_ru} · Regia Flowers Алматы", f"{p['ru']}: {desc_ru}. {price_ru}. Regia Flowers, доставка цветов по Алматы.", body, cur=cat["id"], R=R)

# ---------------- собрать бокс ----------------
def build_box():
    fl = "".join(f'''<div class="fv" data-f="{i}"><div class="t"><span class="dotc" style="background:{c}"></span><b style="flex:1">{t(ru,kz)}</b><small>{money(pr)}</small></div>
<div class="st"><button type="button" data-d="-1" aria-label="Убрать">−</button><span>0</span><button type="button" data-d="1" aria-label="Добавить">+</button></div></div>''' for i,(ru,kz,pr,c) in enumerate(FLAVORS))
    body = f'''<div class="wrap">
  <div class="crumbs"><a href="index.html">{t("Главная","Басты бет")}</a><i>/</i><a href="art-desserts.html">{t("Арт-десерты","Арт-десерттер")}</a><i>/</i>{t("Собрать свой бокс","Өз боксыңызды жинау")}</div>
  <div class="list-h"><h1 class="h-title">{t("Собрать свой бокс","Өз боксыңызды жинау")}</h1><p class="lede">{t("Выберите вкусы арт-десертов — по 65 г каждый. Справа видно, как наполняется коробка.","Арт-десерт дәмдерін таңдаңыз — әрқайсысы 65 г. Оң жақта қораптың қалай толатыны көрінеді.")}</p></div>
  <div class="bx">
    <div class="flv" id="flv">{fl}</div>
    <aside class="boxv">
      <h3 class="h-sec">{t("Ваш бокс","Сіздің боксыңыз")}</h3>
      <div class="boxgrid" id="boxgrid"></div>
      <div class="tot"><span id="bxN">0</span><b id="bxSum">0 ₸</b></div>
      <p class="tip" id="bxTip"></p>
      <button class="btn full" type="button" id="bxAdd">{t("В корзину","Себетке")}</button>
      <p class="small" style="margin-top:12px">{t("Готовые наборы на 4 и 9 десертов выходят выгоднее — ","4 және 9 десерттік дайын жиынтықтар тиімдірек — ")}<a class="u" href="art-desserts.html">{t("смотреть","көру")}</a></p>
    </aside>
  </div>
</div>'''
    page("build-box.html", "Собрать свой бокс арт-десертов — Si Amor", "Соберите бокс из 15 вкусов арт-десертов Si Amor: лимон, манго, малина, фисташка и другие. Цена считается сразу.", body, cur="build-box")

# ---------------- подарок за 30 секунд ----------------
def finder():
    body = f'''<div class="wrap"><section class="blk"><div class="gf" id="gf">
  <p class="k">{t("букет за 30 секунд","30 секундта гүл шоғы")}</p>
  <div class="gf-steps" id="gfSteps"><i></i><i></i><i></i></div>
  <div id="gfBody"></div>
</div></section></div>'''
    page("gift-finder.html", "Букет за 30 секунд — Regia Flowers", "Ответьте на три вопроса — Regia Flowers подберёт букет и текст открытки.", body)

# ---------------- корзина ----------------
def cart():
    body = f'''<div class="wrap">
  <div class="crumbs"><a href="index.html">{t("Главная","Басты бет")}</a><i>/</i>{t("Корзина","Себет")}</div>
  <h1 class="h-title" style="margin-bottom:10px">{t("Ваш заказ","Сіздің тапсырысыңыз")}</h1>
  <div class="co" id="co"></div>
</div>'''
    page("cart.html", "Корзина — Regia Flowers", "Оформление заказа Regia Flowers: доставка или самовывоз, открытка, отправка в WhatsApp.", body)

# ---------------- доставка ----------------
def delivery():
    body = f'''<section class="banner"><img src="img/l/b5.webp" alt=""><h1>{t("Доставка","Жеткізу")}</h1></section>
<div class="wrap info" style="margin:0 auto">
  <div class="crumbs"><a href="index.html">{t("Главная","Басты бет")}</a><i>/</i>{t("Доставка и оплата","Жеткізу және төлем")}</div>
  <div class="cards3">
    <div><b>{t("Доставка","Жеткізу")}</b><p>{t("По всему Алматы к нужной дате и времени. Стоимость флорист сообщит при подтверждении.","Бүкіл Алматы бойынша қажетті күн мен уақытқа. Құнын флорист растау кезінде айтады.")}</p></div>
    <div><b>{t("Самовывоз","Өзі алып кету")}</b><p>{t("Можно забрать букет самостоятельно — адрес и время подтвердим в WhatsApp.","Шоқты өзіңіз алып кетуге болады — мекенжай мен уақытты WhatsApp-та растаймыз.")}</p></div>
    <div><b>{t("Анонимно","Жасырын")}</b><p>{t("Не скажем получателю, от кого букет, — отметьте это при заказе.","Алушыға шоқтың кімнен екенін айтпаймыз — тапсырыс кезінде белгілеңіз.")}</p></div>
  </div>
  <h2>{t("Как оформить заказ","Тапсырысты қалай рәсімдеу керек")}</h2>
  <ul><li>{t("Выберите букет в каталоге или закажите букет под ваш бюджет.","Каталогтан шоқ таңдаңыз немесе бюджетіңізге сай шоқ тапсырыс беріңіз.")}</li>
  <li>{t("В корзине укажите дату, время, адрес и текст открытки.","Себетте күнді, уақытты, мекенжайды және ашықхат мәтінін көрсетіңіз.")}</li>
  <li>{t("Нажмите «Отправить в WhatsApp» — заказ придёт флористу готовым сообщением.","«WhatsApp-қа жіберу» батырмасын басыңыз — тапсырыс флористке дайын хабарлама болып келеді.")}</li>
  <li>{t("Флорист подтвердит заказ и пришлёт способ оплаты.","Флорист тапсырысты растап, төлем тәсілін жібереді.")}</li></ul>
  <h2>{t("Особые заказы","Ерекше тапсырыстар")}</h2>
  <p>{t("Свадебные букеты, оформление мероприятий и большие заказы рассчитываются отдельно. Напишите нам — обсудим.","Үйлену тойы шоқтары, іс-шараларды безендіру және үлкен тапсырыстар бөлек есептеледі. Жазыңыз — талқылаймыз.")}</p>
  <p style="margin-top:22px"><a class="btn wa" href="https://wa.me/{WA}" target="_blank" rel="noopener">{svg("wa")}{t("Написать в WhatsApp","WhatsApp-қа жазу")}</a></p>
</div>'''
    page("delivery.html", "Доставка и оплата — Regia Flowers, Алматы", "Доставка цветов Regia Flowers по Алматы к нужной дате и времени, самовывоз, анонимная доставка.", body, cur="delivery")

def about():
    body = f'''<section class="banner"><img src="img/l/b7.webp" alt=""><h1>Regia Flowers</h1></section>
<div class="wrap info" style="margin:0 auto">
  <div class="crumbs"><a href="index.html">{t("Главная","Басты бет")}</a><i>/</i>{t("О нас и контакты","Біз туралы және байланыс")}</div>
  <p>{t("Regia Flowers — авторские букеты из роз, пионов и хризантем в фирменной упаковке.","Regia Flowers — фирмалық қаптамадағы раушан, пион және хризантемадан жасалған авторлық шоқтар.")}</p>
  <h2>{t("Контакты","Байланыс")}</h2>
  <ul><li>WhatsApp: <a class="u" href="https://wa.me/{WA}" target="_blank" rel="noopener">{t("написать флористу","флористке жазу")}</a></li>
  <li>Instagram: <a class="u" href="{IG}" target="_blank" rel="noopener">@regia</a></li></ul>
  <p style="margin-top:24px"><a class="btn" href="catalog.html">{t("Смотреть каталог","Каталогты көру")}</a></p>
</div>'''
    page("about.html", "О нас и контакты — Regia Flowers, Алматы", "Regia Flowers: авторские букеты с доставкой по Алматы. WhatsApp, Instagram @regia.", body)

if __name__ == "__main__":
    os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
    open(os.path.join(OUT, "assets", "data.js"), "w", encoding="utf-8").write("window.SA=" + json.dumps(DATA, ensure_ascii=False) + ";\n")
    home()
    listing("catalog")
    for c in CATS: listing(c["id"])
    for p in P: product(p)
    finder(); cart(); delivery(); about()
    print("ok", len(P), "products")

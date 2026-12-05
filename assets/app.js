/* Si Amor — общий скрипт: язык, корзина, баннер, каталог, товар, конструктор, подбор подарка, оформление */
(function () {
  "use strict";
  var SA = window.SA, R = document.body.getAttribute("data-root") || "";
  var $ = function (id) { return document.getElementById(id); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  function el(tag, cls, txt) { var e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }
  var store = {
    get: function (k, d) { try { var v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  };
  function fmt(n) { return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, " ") + " ₸"; }

  /* ---------- язык ---------- */
  var lang = store.get("sa_lang", "ru");
  function L(ru, kz) { return lang === "kz" ? kz : ru; }
  function priceTxt(n, frm) { return frm ? L("от " + fmt(n), fmt(n) + " бастап") : fmt(n); }
  function applyLang() {
    document.documentElement.lang = lang === "kz" ? "kk" : "ru";
    $$("[data-kz]").forEach(function (e) {
      if (e.dataset.ru == null) e.dataset.ru = e.textContent;
      e.textContent = lang === "kz" ? e.dataset.kz : e.dataset.ru;
    });
    $$("[data-kz-ph]").forEach(function (e) {
      if (e.dataset.ruPh == null) e.dataset.ruPh = e.placeholder;
      e.placeholder = lang === "kz" ? e.dataset.kzPh : e.dataset.ruPh;
    });
    $$(".lang button").forEach(function (b) { b.classList.toggle("on", b.dataset.lang === lang); b.setAttribute("aria-pressed", b.dataset.lang === lang); });
    document.dispatchEvent(new Event("langchange"));
  }
  $$(".lang button").forEach(function (b) { b.addEventListener("click", function () { lang = b.dataset.lang; store.set("sa_lang", lang); applyLang(); }); });

  /* ---------- время Алматы (UTC+5) ---------- */
  function almaty() { var d = new Date(); return new Date(d.getTime() + (d.getTimezoneOffset() + 300) * 60000); }
  function urgentText() {
    var n = almaty(), m = n.getHours() * 60 + n.getMinutes();
    if (m >= 540) {   /* 09:00–24:00: успеем сегодня до полуночи */
      var left = 1440 - m, h = Math.floor(left / 60), mm = left % 60;
      var tl = (h ? h + L(" ч ", " сағ ") : "") + mm + L(" мин", " мин");
      return L("Оформите заказ онлайн — флорист сразу получит его в WhatsApp", "Онлайн тапсырыс беріңіз — флорист оны бірден WhatsApp-та алады");
    }
    if (m < 60) return L("Оставьте заказ — флорист ответит и подтвердит", "Тапсырыс қалдырыңыз — флорист жауап беріп, растайды");
    return L("Оставьте заказ сейчас — подтвердим утром", "Тапсырысты қазір қалдырыңыз — таңертең растаймыз");
  }

  /* ---------- бегущая строка ---------- */
  var annI = 0, annT;
  function annMsgs() {
    return [
      urgentText(),
      L("Доставка цветов по всему Алматы", "Бүкіл Алматы бойынша гүл жеткізу"),
      L("Букет под ваш бюджет — соберём по вашим пожеланиям", "Бюджетіңізге сай шоқ — тілегіңіз бойынша жинаймыз")
    ];
  }
  function showAnn() {
    var a = $("ann"); if (!a) return;
    var msgs = annMsgs(); a.style.opacity = 0;
    setTimeout(function () {
      a.textContent = msgs[annI % msgs.length];
      if (annI % msgs.length === 2) { a.innerHTML = ""; var l = el("a", "", msgs[2]); l.href = R + "p/bouquet.html"; a.appendChild(l); }
      a.style.opacity = 1;
    }, 250);
  }
  function rotAnn() { clearInterval(annT); showAnn(); annT = setInterval(function () { annI++; showAnn(); }, 5000); }

  /* ---------- меню ---------- */
  var dr = $("drawer");
  if ($("burger")) $("burger").addEventListener("click", function () { dr.classList.add("on"); dr.setAttribute("aria-hidden", "false"); });
  $$("[data-close]", dr).forEach(function (b) { b.addEventListener("click", function () { dr.classList.remove("on"); dr.setAttribute("aria-hidden", "true"); }); });
  addEventListener("keydown", function (e) { if (e.key === "Escape") dr.classList.remove("on"); });

  /* ---------- корзина ---------- */
  var cart = store.get("sa_cart", []);
  function saveCart() { store.set("sa_cart", cart); updCount(); }
  function updCount() { var n = cart.reduce(function (s, c) { return s + c.qty; }, 0), e = $("cnt"); if (e) { e.textContent = n || ""; e.dataset.n = n; } }
  function addItem(it, qty, silent) {
    var ex = cart.filter(function (c) { return c.key === it.key; })[0];
    if (ex) ex.qty += qty || 1; else { it.qty = qty || 1; cart.push(it); }
    saveCart(); if (!silent) toast(it);
  }
  var toT;
  function toast(it) {
    var t = $("toast"); if (!t) return;
    t.innerHTML = "";
    var im = el("img"); im.src = R + "img/" + it.img + ".webp"; im.alt = ""; t.appendChild(im);
    var d = el("div"); d.appendChild(el("b", "", L("Добавлено в корзину", "Себетке қосылды"))); d.appendChild(el("span", "", L(it.ru, it.kz)));
    var a = el("a", "", L("Оформить заказ →", "Тапсырысты рәсімдеу →")); a.href = R + "cart.html"; d.appendChild(a); t.appendChild(d);
    t.classList.add("on"); clearTimeout(toT); toT = setTimeout(function () { t.classList.remove("on"); }, 3200);
  }
  function prod(slug) { return SA.products.filter(function (p) { return p.slug === slug; })[0]; }

  /* ---------- главная: слайдер и подборка ---------- */
  (function () {
    var sl = $$(".slide"), dots = $$("#dots button"); if (!sl.length) return;
    var i = 0, tm;
    function go(n) { i = (n + sl.length) % sl.length; sl.forEach(function (s, k) { s.classList.toggle("on", k === i); }); dots.forEach(function (d, k) { d.classList.toggle("on", k === i); }); }
    function auto() { clearInterval(tm); tm = setInterval(function () { go(i + 1); }, 6000); }
    dots.forEach(function (d, k) { d.addEventListener("click", function () { go(k); auto(); }); });
    $$("[data-sl]").forEach(function (b) { b.addEventListener("click", function () { go(i + +b.dataset.sl); auto(); }); });
    var x0 = null, box = $("slides");
    box.addEventListener("touchstart", function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    box.addEventListener("touchend", function (e) { if (x0 == null) return; var dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 40) { go(i + (dx < 0 ? 1 : -1)); auto(); } x0 = null; });
    auto();
  })();
  $$("[data-rail]").forEach(function (b) { b.addEventListener("click", function () { var r = $("rail"); r.scrollBy({ left: +b.dataset.rail * r.clientWidth * 0.8, behavior: "smooth" }); }); });

  /* ---------- каталог: фильтры и сортировка ---------- */
  (function () {
    var grid = $("pgrid"); if (!grid) return;
    var tiles = $$(".tile", grid), q = new URLSearchParams(location.search);
    var mn = +q.get("min") || 0, mx = +q.get("max") || 0;
    if (mn || mx) $$('input[name="pr"]').forEach(function (c) { var a = c.value.split("-").map(Number); if (a[0] >= mn && (!mx || a[1] <= mx)) c.checked = true; });
    function run() {
      var cats = $$('input[name="cat"]:checked').map(function (c) { return c.value; });
      var prs = $$('input[name="pr"]:checked').map(function (c) { return c.value.split("-").map(Number); });
      var n = 0;
      tiles.forEach(function (t) {
        var p = +t.dataset.price, tc = t.dataset.cats.split(" ");
        var ok = (!cats.length || cats.some(function (c) { return tc.indexOf(c) > -1; })) && (!prs.length || prs.some(function (r) { return p >= r[0] && p < r[1]; }));
        t.hidden = !ok; if (ok) n++;
      });
      var s = $("sort").value;
      tiles.slice().sort(function (a, b) { return s === "asc" ? a.dataset.price - b.dataset.price : s === "desc" ? b.dataset.price - a.dataset.price : b.dataset.pop - a.dataset.pop; })
        .forEach(function (t) { grid.insertBefore(t, $("none")); });
      $("none").hidden = n > 0;
      $("fcount").textContent = n + " " + L(n % 10 === 1 && n % 100 !== 11 ? "товар" : (n % 10 >= 2 && n % 10 <= 4 && (n % 100 < 12 || n % 100 > 14)) ? "товара" : "товаров", "тауар");
    }
    $$(".filt input").forEach(function (c) { c.addEventListener("change", run); });
    $("sort").addEventListener("change", run);
    $("fbtn").addEventListener("click", function () { $("filt").classList.toggle("on"); });
    document.addEventListener("langchange", run);
    run();
  })();

  /* ---------- страница товара ---------- */
  (function () {
    var pp = $("pp"); if (!pp) return;
    var p = prod(pp.dataset.slug), typ = pp.dataset.type;
    var st = { price: p.price, v: null, qty: 1, adds: {}, txt: "" };
    var optBtns = $$(".sizes button", pp);
    function pick(b) { optBtns.forEach(function (x) { x.classList.toggle("on", x === b); }); st.v = b.dataset.v; st.price = +b.dataset.p; render(); }
    optBtns.forEach(function (b) { b.addEventListener("click", function () { pick(b); }); });
    if (optBtns.length) { var on = optBtns.filter(function (b) { return b.classList.contains("on"); })[0] || optBtns[0]; st.v = on.dataset.v; st.price = +on.dataset.p; }
    $$(".adds button", pp).forEach(function (b) { b.addEventListener("click", function () { var k = b.dataset.add; if (st.adds[k]) delete st.adds[k]; else st.adds[k] = +b.dataset.p; b.classList.toggle("on", !!st.adds[k]); render(); }); });
    var txt = $("txt");
    if (txt) txt.addEventListener("input", function () { st.txt = txt.value; if ($("bentoTxt")) $("bentoTxt").textContent = txt.value.trim() || "Happy birthday"; });
    $("qm").addEventListener("click", function () { st.qty = Math.max(1, st.qty - 1); render(); });
    $("qp").addEventListener("click", function () { st.qty = Math.min(20, st.qty + 1); render(); });
    $$(".thumbs button").forEach(function (b) { b.addEventListener("click", function () { $("mainImg").src = b.dataset.img; $$(".thumbs button").forEach(function (x) { x.classList.toggle("on", x === b); }); }); });
    $$(".tl button").forEach(function (b) { b.addEventListener("click", function () { $$(".tl button").forEach(function (x) { x.classList.toggle("on", x === b); }); $$(".tp").forEach(function (x) { x.hidden = x.dataset.tp !== b.dataset.tab; }); }); });
    function addsSum() { return Object.keys(st.adds).reduce(function (s, k) { return s + st.adds[k]; }, 0); }
    function render() {
      var frm = typ === "bento";
      var total = st.price * st.qty + addsSum();
      $("buy").textContent = L("В корзину · ", "Себетке · ") + (frm || (typ === "fixed" && p.frm) ? L("от ", "") : "") + fmt(total) + (frm ? L("", " бастап") : "");
      $("qv").textContent = st.qty;
      if ($("addLbl")) $("addLbl").textContent = "+" + fmt(addsSum());
      if ($("optLbl")) {
        var b = optBtns.filter(function (x) { return x.classList.contains("on"); })[0];
        $("optLbl").textContent = typ === "straw" ? st.v + L(" шт · ", " дана · ") + fmt(st.price) : typ === "cake" ? b.dataset.w + " · " + b.dataset.s + L(" порций · ", " үлес · ") + fmt(st.price) : "";
      }
      $("urgent").textContent = urgentText();
    }
    $("buy").addEventListener("click", function () {
      var w = (st.txt || "").trim(), it = { slug: p.slug, img: p.img, price: st.price, frm: false };
      if (typ === "straw") { it.key = "straw-" + st.v; it.ru = "Клубника в шоколаде, " + st.v + " шт"; it.kz = "Шоколадтағы құлпынай, " + st.v + " дана"; it.img = "straw9"; }
      else if (typ === "cake") { it.key = "cake-" + st.v + "-" + w; it.ru = "Ягодный торт " + st.v; it.kz = "Жидекті торт " + st.v; if (w) { it.dru = "Надпись: «" + w + "»"; it.dkz = "Жазу: «" + w + "»"; } }
      else if (typ === "bento") { it.key = "bento-" + w; it.ru = p.ru; it.kz = p.kz; it.frm = true; it.dru = w ? "Надпись: «" + w + "»" : "Надпись обсудим"; it.dkz = w ? "Жазу: «" + w + "»" : "Жазуды талқылаймыз"; }
      else if (typ === "bouquet") { it.key = "bouquet-" + st.price + "-" + w; it.ru = "Букет на " + fmt(st.price); it.kz = fmt(st.price) + " гүл шоғы"; if (w) { it.dru = w; it.dkz = w; } }
      else { it.key = p.slug; it.ru = p.ru; it.kz = p.kz; }
      addItem(it, st.qty);
      Object.keys(st.adds).forEach(function (k) {
        var a = prod(k);
        if (k === "strawberry-box") addItem({ key: "straw-9", slug: k, img: "straw9", price: 4500, ru: "Клубника в шоколаде, 9 шт", kz: "Шоколадтағы құлпынай, 9 дана" }, 1, true);
        else if (k === "bento") addItem({ key: "bento-", slug: k, img: a.img, price: a.price, frm: true, ru: a.ru, kz: a.kz, dru: "Надпись обсудим", dkz: "Жазуды талқылаймыз" }, 1, true);
        else addItem({ key: k, slug: k, img: a.img, price: a.price, ru: a.ru, kz: a.kz }, 1, true);
      });
    });
    document.addEventListener("langchange", render);
    render(); setInterval(function () { $("urgent").textContent = urgentText(); }, 30000);
  })();

  /* ---------- собрать бокс ---------- */
  (function () {
    var flv = $("flv"); if (!flv) return;
    var cnt = SA.flavors.map(function () { return 0; });
    $$(".fv", flv).forEach(function (row) {
      var i = +row.dataset.f, v = row.querySelector(".st span");
      $$("button", row).forEach(function (b) { b.addEventListener("click", function () { cnt[i] = Math.max(0, Math.min(20, cnt[i] + +b.dataset.d)); v.textContent = cnt[i]; row.classList.toggle("has", cnt[i] > 0); draw(); }); });
    });
    function draw() {
      var n = 0, sum = 0, colors = [];
      cnt.forEach(function (c, i) { n += c; sum += c * SA.flavors[i][2]; for (var k = 0; k < c; k++) colors.push(SA.flavors[i][3]); });
      var cells = Math.max(9, Math.ceil(n / 3) * 3), g = $("boxgrid"); g.innerHTML = "";
      for (var k = 0; k < cells; k++) { var c = el("i", k < n ? "f" : ""); if (k < n) c.style.background = colors[k]; g.appendChild(c); }
      $("bxN").textContent = n + " " + L("шт", "дана");
      $("bxSum").textContent = fmt(sum);
      $("bxTip").textContent = !n ? L("Нажмите «+» у любимых вкусов.", "Сүйікті дәмдеріңіздің «+» белгісін басыңыз.")
        : n === 4 ? L("Готовый набор из 4 десертов — 7 500 ₸.", "4 десерттен тұратын дайын жиынтық — 7 500 ₸.")
        : n === 9 ? L("Ассорти из 9 десертов — 12 000 ₸ в подарочной коробке.", "9 десерттен ассорти — сыйлық қорабында 12 000 ₸.")
        : L("Отличный выбор! Можно добавить ещё.", "Тамаша таңдау! Тағы қосуға болады.");
    }
    $("bxAdd").addEventListener("click", function () {
      var n = cnt.reduce(function (a, b) { return a + b; }, 0); if (!n) { $("bxTip").textContent = L("Выберите хотя бы один вкус", "Кемінде бір дәм таңдаңыз"); return; }
      var ru = [], kz = [], sum = 0;
      cnt.forEach(function (c, i) { if (c) { ru.push(SA.flavors[i][0] + " ×" + c); kz.push(SA.flavors[i][1] + " ×" + c); sum += c * SA.flavors[i][2]; } });
      addItem({ key: "box-" + ru.join(","), slug: "build-box", img: "assorti", price: sum, ru: "Свой бокс арт-десертов, " + n + " шт", kz: "Өз арт-десерт боксыңыз, " + n + " дана", dru: ru.join(", "), dkz: kz.join(", ") });
    });
    document.addEventListener("langchange", draw); draw();
  })();

  /* ---------- подарок за 30 секунд ---------- */
  (function () {
    var body = $("gfBody"); if (!body) return;
    var WHO = [["mom", "Маме", "Анаға", "или бабушке", "немесе әжеге"], ["love", "Любимому человеку", "Сүйікті адамға", "девушке, жене, мужу", "қызға, жарға"], ["friend", "Другу или подруге", "Досқа", "без особого повода", "ерекше себепсіз"],
      ["colleague", "Коллеге", "Әріптеске", "или учителю", "немесе мұғалімге"], ["kid", "Ребёнку", "Балаға", "яркий сюрприз", "жарқын тосынсый"], ["self", "Себе", "Өзіме", "вы это заслужили", "сіз соған лайықсыз"]];
    var OCC = [["bday", "День рождения", "Туған күн"], ["thanks", "Сказать спасибо", "Рахмет айту"], ["sorry", "Извиниться", "Кешірім сұрау"], ["date", "Свидание", "Кездесу"], ["just", "Просто так", "Жай ғана"], ["holiday", "Праздник", "Мереке"]];
    var BUD = [[0, 20000, "До 20 тысяч", "20 мыңға дейін"], [20000, 30000, "20–30 тысяч", "20–30 мың"], [30000, 40000, "30–40 тысяч", "30–40 мың"], [40000, 999999, "Больше 40 тысяч", "40 мыңнан көп"]];
    var CARD = {
      bday: ["С днём рождения! Пусть этот год будет таким же ярким, как эти цветы.", "Туған күніңмен! Бұл жыл осы гүлдер сияқты жарқын болсын."],
      thanks: ["Спасибо, что ты есть. Эти цветы — моё «спасибо» от всего сердца.", "Бар болғаның үшін рахмет. Бұл гүлдер — шын жүректен айтқан «рахметім»."],
      sorry: ["Прости меня. Пусть эти цветы скажут то, что мне сложно сказать словами.", "Кешір мені. Сөзбен айту қиын нәрсені осы гүлдер айтсын."],
      date: ["Для самого нежного человека. Жду нашей встречи.", "Ең нәзік адамға. Кездесуімізді асыға күтемін."],
      just: ["Просто так. Потому что ты делаешь мои дни лучше.", "Жай ғана. Себебі сен менің күндерімді жақсартасың."],
      holiday: ["С праздником! Пусть поводов для радости будет как можно больше.", "Мерекең құтты болсын! Қуанышқа себеп көп болсын."]
    };
    var CARDCOL = { bday: ["С днём рождения! Желаем вдохновения, радости и ярких моментов.", "Туған күніңізбен! Шабыт, қуаныш және жарқын сәттер тілейміз."], thanks: ["Спасибо за вашу помощь и поддержку! С уважением.", "Көмегіңіз бен қолдауыңыз үшін рахмет! Құрметпен."], holiday: ["С праздником! Спасибо, что работаем вместе.", "Мерекеңізбен! Бірге жұмыс істейтініміз үшін рахмет."] };
    var BENTO = { bday: ["Happy birthday", "Туған күніңмен!"], thanks: ["Спасибо!", "Рахмет!"], sorry: ["Прости ♡", "Кешір ♡"], date: ["Ты моя радость", "Сен — қуанышым"], just: ["Просто так ♡", "Жай ғана ♡"], holiday: ["С праздником!", "Мерекеңмен!"] };
    var s = { step: 0, who: null, occ: null, bud: null };
    function steps() { $$("#gfSteps i").forEach(function (x, k) { x.classList.toggle("on", k <= s.step); }); }
    function opts(list, onPick) {
      var g = el("div", "gf-opts");
      list.forEach(function (o) { var b = el("button"); b.type = "button"; b.appendChild(document.createTextNode(L(o[1], o[2]))); if (o[3]) b.appendChild(el("small", "", L(o[3], o[4]))); b.addEventListener("click", function () { onPick(o); }); g.appendChild(b); });
      return g;
    }
    function back() { var b = el("button", "link gf-back", L("← Назад", "← Артқа")); b.type = "button"; b.addEventListener("click", function () { s.step--; draw(); }); return b; }
    function variantFor(p, lo, hi) {   /* настраиваемые товары — подбираем вариант под бюджет */
      if (p.type === "straw") { var v = SA.straw.filter(function (x) { return x[1] >= lo && x[1] < hi; }).pop(); return v ? { price: v[1], ru: "Клубника в шоколаде, " + v[0] + " шт", kz: "Шоколадтағы құлпынай, " + v[0] + " дана", key: "straw-" + v[0], img: "straw9" } : null; }
      if (p.type === "cake") { var c = SA.cakes.filter(function (x) { return x[3] >= lo && x[3] < hi; }).pop(); return c ? { price: c[3], ru: "Ягодный торт " + c[0], kz: "Жидекті торт " + c[0], key: "cake-" + c[0] + "-" } : null; }
      if (p.type === "bouquet") { var b = SA.budgets.filter(function (x) { return x >= lo && x < hi; }).pop(); return b ? { price: b, ru: "Букет на " + fmt(b), kz: fmt(b) + " гүл шоғы", key: "bouquet-" + b + "-" } : null; }
      return p.price >= lo && p.price < hi ? { price: p.price, ru: p.ru, kz: p.kz, key: p.slug, frm: p.type === "bento" } : null;
    }
    function results() {
      var lo = s.bud[0], hi = s.bud[1], picks = [];
      SA.products.forEach(function (p) {
        var v = variantFor(p, lo, hi); if (!v) return;
        var score = p.pop + (p.who.indexOf(s.who[0]) > -1 ? 10 : 0) + (s.occ[0] === "date" && p.who.indexOf("love") > -1 ? 3 : 0);
        picks.push({ p: p, v: v, score: score });
      });
      picks.sort(function (a, b) { return b.score - a.score; });
      return picks.slice(0, 3);
    }
    function draw() {
      steps(); body.innerHTML = "";
      if (s.step === 0) { body.appendChild(el("h2", "h-big", L("Кому подарок?", "Сыйлық кімге?"))); body.appendChild(opts(WHO, function (o) { s.who = o; s.step = 1; draw(); })); }
      else if (s.step === 1) { body.appendChild(el("h2", "h-big", L("Какой повод?", "Қандай себеп?"))); body.appendChild(opts(OCC, function (o) { s.occ = o; s.step = 2; draw(); })); body.appendChild(back()); }
      else if (s.step === 2) { body.appendChild(el("h2", "h-big", L("Какой бюджет?", "Бюджет қандай?"))); body.appendChild(opts(BUD.map(function (b) { return [b[0], b[2], b[3]]; }), function (o) { s.bud = BUD.filter(function (b) { return b[0] === o[0]; })[0]; s.step = 3; draw(); })); body.appendChild(back()); }
      else {
        body.appendChild(el("h2", "h-big", L("Вот что мы предлагаем", "Біздің ұсынысымыз")));
        var res = results(), g = el("div", "gf-res");
        if (!res.length) g.appendChild(el("p", "none", L("Под этот бюджет готовых наборов нет — напишите нам, соберём индивидуально.", "Бұл бюджетке дайын жиынтық жоқ — бізге жазыңыз, жеке жинаймыз.")));
        res.forEach(function (r) {
          var w = el("div"), a = el("a", "tile"); a.href = R + "p/" + r.p.slug + ".html";
          var ph = el("div", "ph"), im = el("img"); im.src = R + "img/" + (r.v.img || r.p.img) + ".webp"; im.alt = ""; ph.appendChild(im); a.appendChild(ph);
          a.appendChild(el("div", "nm", L(r.v.ru, r.v.kz))); a.appendChild(el("div", "pr", priceTxt(r.v.price, r.v.frm))); w.appendChild(a);
          var b = el("button", "btn full", L("В корзину", "Себетке")); b.type = "button"; b.style.marginTop = "10px";
          b.addEventListener("click", function () { addItem({ key: r.v.key, slug: r.p.slug, img: r.v.img || r.p.img, price: r.v.price, frm: !!r.v.frm, ru: r.v.ru, kz: r.v.kz }); b.textContent = L("Добавлено ✓", "Қосылды ✓"); });
          w.appendChild(b); g.appendChild(w);
        });
        body.appendChild(g);
        var occ = s.occ[0], card = (s.who[0] === "colleague" && CARDCOL[occ]) || CARD[occ];
        var cardTxt = (s.who[0] === "mom" && s.who[0] !== "colleague" ? L("Мама! ", "Анашым! ") : "") + L(card[0], card[1]);
        var n = el("div", "gf-note");
        var c1 = el("div"); c1.appendChild(el("b", "", L("Текст для открытки", "Ашықхатқа мәтін"))); c1.appendChild(el("p", "", cardTxt)); n.appendChild(c1);
        var c2 = el("div"); c2.appendChild(el("b", "", L("Короткая подпись", "Қысқа жазу"))); c2.appendChild(el("p", "", L(BENTO[occ][0], BENTO[occ][1]))); n.appendChild(c2);
        body.appendChild(n);
        store.set("sa_card", cardTxt);
        body.appendChild(el("p", "small", L("Текст открытки уже перенесён в корзину — его можно изменить при оформлении.", "Ашықхат мәтіні себетке ауыстырылды — рәсімдеу кезінде өзгертуге болады.")));
        var row = el("p"); row.style.marginTop = "18px";
        var again = el("button", "link", L("Подобрать заново", "Қайта таңдау")); again.type = "button"; again.addEventListener("click", function () { s = { step: 0 }; draw(); });
        var go = el("a", "btn", L("Перейти в корзину", "Себетке өту")); go.href = R + "cart.html"; go.style.marginLeft = "18px";
        row.appendChild(again); row.appendChild(go); body.appendChild(row);
      }
    }
    document.addEventListener("langchange", draw); draw();
  })();

  /* ---------- корзина и оформление ---------- */
  (function () {
    var co = $("co"); if (!co) return;
    var F = store.get("sa_form", { mode: "delivery", asap: false, date: "", time: "", addr: "", phone: "", name: "", card: "", style: "cream" });
    var sug = store.get("sa_card", ""); if (sug && !F.card) F.card = sug;
    function saveF() { store.set("sa_form", F); }
    function today() { var d = almaty(); return d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2); }
    function total() { return cart.reduce(function (s, c) { return s + c.price * c.qty; }, 0); }
    function anyFrm() { return cart.some(function (c) { return c.frm; }); }
    function field(lbl, node) { var l = el("label", "field"); l.appendChild(el("span", "", lbl)); l.appendChild(node); return l; }
    function inp(type, key, ph) { var i = el(type === "area" ? "textarea" : "input", "inp"); if (type !== "area") i.type = type; i.value = F[key] || ""; if (ph) i.placeholder = ph; i.addEventListener("input", function () { F[key] = i.value; saveF(); var e = $("err"); if (e) e.textContent = ""; if (key === "card") prev(); }); return i; }
    function prev() { var m = $("pmsg"); if (!m) return; var v = (F.card || "").trim(); m.textContent = v || L("Здесь будет ваш текст…", "Мұнда сіздің мәтініңіз болады…"); m.classList.toggle("ph", !v); }
    function draw() {
      co.innerHTML = "";
      if (!cart.length) {
        var e = el("div", "empty"); e.style.gridColumn = "1/-1"; e.appendChild(el("p", "", L("Корзина пока пустая", "Себет әзірге бос")));
        var a = el("a", "btn", L("Перейти в каталог", "Каталогқа өту")); a.href = R + "catalog.html"; e.appendChild(a);
        var a2 = el("a", "link", L("или подобрать подарок за 30 секунд", "немесе 30 секундта сыйлық таңдау")); a2.href = R + "gift-finder.html"; a2.style.display = "block"; a2.style.marginTop = "18px"; e.appendChild(a2);
        co.appendChild(e); return;
      }
      var list = el("div");
      cart.forEach(function (c) {
        var r = el("div", "ci"), im = el("img"); im.src = R + "img/" + c.img + ".webp"; im.alt = ""; r.appendChild(im);
        var d = el("div"); d.appendChild(el("b", "", L(c.ru, c.kz))); if (c.dru) d.appendChild(el("small", "", L(c.dru, c.dkz)));
        var q = el("div", "qty"), mi = el("button", "", "−"), v = el("span", "", c.qty), pl = el("button", "", "+");
        mi.type = pl.type = "button"; mi.setAttribute("aria-label", L("Меньше", "Азайту")); pl.setAttribute("aria-label", L("Больше", "Көбейту"));
        mi.addEventListener("click", function () { if (c.qty > 1) { c.qty--; saveCart(); draw(); } });
        pl.addEventListener("click", function () { c.qty++; saveCart(); draw(); });
        q.appendChild(mi); q.appendChild(v); q.appendChild(pl); d.appendChild(q);
        var rm = el("button", "rm", L("Удалить", "Жою")); rm.type = "button"; rm.addEventListener("click", function () { cart.splice(cart.indexOf(c), 1); saveCart(); draw(); }); d.appendChild(rm);
        r.appendChild(d); r.appendChild(el("div", "r", priceTxt(c.price * c.qty, c.frm))); list.appendChild(r);
      });
      var more = el("a", "link", L("← Продолжить покупки", "← Сатып алуды жалғастыру")); more.href = R + "catalog.html"; more.style.display = "inline-block"; more.style.marginTop = "18px"; list.appendChild(more);
      co.appendChild(list);

      var sd = el("aside", "side");
      sd.appendChild(el("h3", "", L("Оформление", "Рәсімдеу")));
      var seg = el("div", "seg");
      [["delivery", L("Доставка", "Жеткізу"), L("по Алматы", "Алматы бойынша")], ["pickup", L("Самовывоз", "Өзі алып кету"), L("адрес подтвердим", "мекенжайды растаймыз")]].forEach(function (o) {
        var b = el("button", F.mode === o[0] ? "on" : ""); b.type = "button"; b.appendChild(document.createTextNode(o[1])); b.appendChild(el("small", "", o[2]));
        b.addEventListener("click", function () { F.mode = o[0]; saveF(); draw(); }); seg.appendChild(b);
      });
      sd.appendChild(field(L("Как получить", "Қалай алу"), seg));
      var seg2 = el("div", "seg");
      [[true, L("Как можно скорее", "Мүмкіндігінше тез"), L("срочный заказ", "шұғыл тапсырыс")], [false, L("К дате и времени", "Күн мен уақытқа"), ""]].forEach(function (o) {
        var b = el("button", F.asap === o[0] ? "on" : ""); b.type = "button"; b.appendChild(document.createTextNode(o[1])); if (o[2]) b.appendChild(el("small", "", o[2]));
        b.addEventListener("click", function () { F.asap = o[0]; saveF(); draw(); }); seg2.appendChild(b);
      });
      sd.appendChild(field(L("Когда", "Қашан"), seg2));
      if (!F.asap) {
        var two = el("div", "two"), di = inp("date", "date"); di.min = today(); di.setAttribute("aria-label", L("Дата", "Күні"));
        var ts = el("select", "inp"); ts.setAttribute("aria-label", L("Время", "Уақыты"));
        var o0 = el("option", "", L("Время", "Уақыт")); o0.value = ""; ts.appendChild(o0);
        for (var h = 9; h <= 24; h++) { var tv = (h === 24 ? "00" : ("0" + h).slice(-2)) + ":00", o = el("option", "", tv); o.value = tv; if (F.time === tv) o.selected = true; ts.appendChild(o); }
        ts.addEventListener("change", function () { F.time = ts.value; saveF(); });
        two.appendChild(di); two.appendChild(ts); sd.appendChild(two);
      }
      if (F.mode === "delivery") {
        sd.appendChild(field(L("Адрес доставки", "Жеткізу мекенжайы"), inp("text", "addr", L("Улица, дом, квартира, ориентир", "Көше, үй, пәтер, бағдар"))));
        sd.appendChild(field(L("Телефон получателя (по желанию)", "Алушының телефоны (қаласаңыз)"), inp("tel", "phone", "+7 7__ ___ __ __")));
      }
      /* открытка с живым превью */
      var cw = el("div", "card-wrap"), pc = el("div", "pcard"); pc.dataset.s = F.style;
      var msg = el("div", "msg"); msg.id = "pmsg"; pc.appendChild(msg);
      var stp = el("div", "stamp"); stp.appendChild(el("b", "", "REGIA FLOWERS")); stp.appendChild(document.createTextNode("flowers · almaty")); pc.appendChild(stp);
      cw.appendChild(pc);
      var sw = el("div", "swatch");
      [["cream", "#FBF5EC"], ["blush", "#F8E3E3"], ["wine", "#4F7463"]].forEach(function (x) { var b = el("button", F.style === x[0] ? "on" : ""); b.type = "button"; b.style.background = x[1]; b.setAttribute("aria-label", x[0]); b.addEventListener("click", function () { F.style = x[0]; saveF(); pc.dataset.s = x[0]; $$("button", sw).forEach(function (y) { y.classList.toggle("on", y === b); }); }); sw.appendChild(b); });
      var cf = field(L("Открытка (по желанию)", "Ашықхат (қаласаңыз)"), inp("area", "card", L("Напишите пожелание — оно сразу появится на открытке", "Тілегіңізді жазыңыз — ол бірден ашықхатта пайда болады")));
      cf.appendChild(cw); cf.appendChild(sw); sd.appendChild(cf);
      sd.appendChild(field(L("Ваше имя", "Сіздің атыңыз"), inp("text", "name", L("Имя", "Аты"))));
      var tr = el("div", "tot-row"); tr.appendChild(el("span", "", L("Итого", "Барлығы"))); tr.appendChild(el("b", "", priceTxt(total(), anyFrm()))); sd.appendChild(tr);
      sd.appendChild(el("p", "small", F.mode === "delivery" ? L("Стоимость доставки флорист сообщит при подтверждении и пришлёт способ оплаты.", "Жеткізу құнын флорист растау кезінде айтып, төлем тәсілін жібереді.") : L("Менеджер подтвердит наличие и время готовности.", "Менеджер бар-жоғын және дайын болу уақытын растайды.")));
      var er = el("p", "err"); er.id = "err"; er.setAttribute("role", "alert"); sd.appendChild(er);
      var go = el("button", "btn wa full"); go.type = "button"; go.style.marginTop = "12px"; go.textContent = L("Отправить заказ в WhatsApp", "Тапсырысты WhatsApp-қа жіберу");
      go.addEventListener("click", send); sd.appendChild(go);
      co.appendChild(sd); prev();
    }
    function send() {
      var miss = !F.asap && !F.date ? L("Выберите дату", "Күнді таңдаңыз") : !F.asap && !F.time ? L("Выберите время", "Уақытты таңдаңыз") : F.mode === "delivery" && !(F.addr || "").trim() ? L("Укажите адрес доставки", "Жеткізу мекенжайын көрсетіңіз") : "";
      if (miss) { $("err").textContent = miss; $("err").scrollIntoView({ block: "center", behavior: "smooth" }); return; }
      var sp = function (x) { return x.replace(/ /g, " "); };
      var Ln = [L("Здравствуйте! Заказ с сайта Regia Flowers:", "Сәлеметсіз бе! Regia Flowers сайтынан тапсырыс:"), ""];
      cart.forEach(function (c, i) { Ln.push((i + 1) + ". " + L(c.ru, c.kz) + (c.qty > 1 ? " ×" + c.qty : "") + " — " + sp(priceTxt(c.price * c.qty, c.frm))); if (c.dru) Ln.push("   " + L(c.dru, c.dkz)); });
      Ln.push("", L("Итого: ", "Барлығы: ") + sp(priceTxt(total(), anyFrm())));
      Ln.push(F.mode === "delivery" ? L("Доставка: ", "Жеткізу: ") + F.addr.trim() : L("Самовывоз", "Өзі алып кету"));
      if (F.mode === "delivery" && (F.phone || "").trim()) Ln.push(L("Телефон получателя: ", "Алушының телефоны: ") + F.phone.trim());
      if (F.asap) Ln.push(L("Когда: как можно скорее", "Қашан: мүмкіндігінше тез"));
      else { var d = new Date(F.date + "T12:00:00"); Ln.push(L("Когда: ", "Қашан: ") + d.toLocaleDateString(lang === "kz" ? "kk-KZ" : "ru-RU", { day: "numeric", month: "long", weekday: "short" }) + ", " + F.time); }
      if ((F.card || "").trim()) { var SN = { cream: L("кремовая", "кремді"), blush: L("розовая", "қызғылт"), wine: L("бордовая", "бордо") }; Ln.push(L("Открытка (", "Ашықхат (") + SN[F.style] + "): " + F.card.trim()); }
      if ((F.name || "").trim()) Ln.push(L("Имя: ", "Аты: ") + F.name.trim());
      window.open("https://wa.me/" + SA.wa + "?text=" + encodeURIComponent(Ln.join("\n")), "_blank", "noopener");
    }
    document.addEventListener("langchange", draw); draw();
  })();

  updCount(); applyLang(); rotAnn();
  document.addEventListener("langchange", rotAnn);
})();

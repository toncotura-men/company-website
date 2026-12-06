/* 台湾 短期キャンプのページ（taiwan.html）の動き（2026-12-06 3回目の作り直し）
   ・中国語／日本語の切り替え（端末に pumps_tw_lang。最初の表示は head の小さなスクリプトで決める）
   ・始まり：スクロールに合わせて、台北から投げたボールが回りながら広島へ飛ぶ。着いたら見出し
   ・上の帯：始まりを過ぎたら紙の色にして申込みボタンを出す
   ・カープの写真：スクロールで少し寄る／概要の表：線が左から引かれる
   ・画面に入ったら浮いて出る／よくある質問の開け閉め
   ・スタンプは CSS だけで動く（押した数も CSS が数える）
   ・仮申込み：入力をメールの本文に入れて、メールの画面を開く（送り先 info@haki-pro.com） */
(function () {
  var html = document.documentElement;

  /* 言葉 */
  var langBtns = document.querySelectorAll(".lang button");
  function setLang(l) {
    html.classList.toggle("ui-ja", l === "ja");
    html.classList.toggle("ui-zh", l !== "ja");
    html.lang = l === "ja" ? "ja" : "zh-Hant";
    langBtns.forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-lang") === l)); });
    document.title = l === "ja" ? "2027年 夏休み 広島 短期キャンプ｜PUMPS 野球スクール" : "2027 暑假 廣島短期棒球營｜PUMPS 棒球學校";
  }
  setLang(html.classList.contains("ui-ja") ? "ja" : "zh");
  langBtns.forEach(function (b) {
    b.addEventListener("click", function () {
      var l = b.getAttribute("data-lang");
      setLang(l);
      try { localStorage.setItem("pumps_tw_lang", l); } catch (e) {}
    });
  });

  var reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reduce) html.classList.add("rm");

  /* 始まり：ボールが台北から広島へ */
  var open = document.querySelector(".open");
  var svg = open && open.querySelector(".omap");
  var route = svg && svg.querySelector(".o-route");
  var ball = svg && svg.querySelector(".ball");
  var len = route ? route.getTotalLength() : 0;
  var head = document.getElementById("head");
  var wide = document.querySelector(".wide-ph");
  function clamp(v) { return Math.max(0, Math.min(1, v)); }
  function frame() {
    var vh = innerHeight;
    if (open && !reduce) {
      var r = open.getBoundingClientRect();
      var p = clamp(-r.top / Math.max(1, r.height - vh));
      var t = clamp((p - .06) / .58);
      var e = t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
      var pt = route.getPointAtLength(e * len);
      ball.setAttribute("transform", "translate(" + pt.x.toFixed(1) + " " + pt.y.toFixed(1) + ") rotate(" + (e * 900).toFixed(0) + ") scale(" + (1 + Math.sin(e * Math.PI) * .9).toFixed(3) + ")");
      open.style.setProperty("--p", p.toFixed(4));
      svg.style.setProperty("--t", e.toFixed(4));
      svg.style.setProperty("--bo", e >= 1 ? 0 : 1);
      open.classList.toggle("arrived", e >= 1);
      open.classList.toggle("done", p > .66);
    }
    if (open) head.classList.toggle("light", scrollY > open.offsetHeight - 64);
    if (wide && !reduce) {
      var w = wide.getBoundingClientRect();
      var k = clamp((vh - w.top) / (vh + w.height));
      wide.style.setProperty("--z", (1.14 - k * .14).toFixed(4));
    }
  }
  if (reduce && open) { open.classList.add("arrived", "done"); }
  var ticking = false;
  addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(function () { ticking = false; frame(); }); } }, { passive: true });
  addEventListener("resize", frame);
  frame();

  /* 画面に入ったら浮いて出る（1回だけ） */
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -8% 0px" });
    document.querySelectorAll(".up, .o-table").forEach(function (el) { io.observe(el); });
    document.querySelectorAll(".o-row").forEach(function (el, i) { el.style.setProperty("--i", i); });
  } else {
    document.querySelectorAll(".up, .o-table").forEach(function (el) { el.classList.add("in"); });
  }

  /* よくある質問 */
  document.querySelectorAll(".qa button").forEach(function (b) {
    b.addEventListener("click", function () {
      var qa = b.parentElement, open = !qa.classList.contains("open");
      qa.classList.toggle("open", open);
      b.setAttribute("aria-expanded", String(open));
    });
  });

  /* 仮申込み */
  var form = document.getElementById("tw-form");
  if (form) form.addEventListener("submit", function (e) {
    e.preventDefault();
    if (!form.checkValidity()) { form.reportValidity(); return; }
    var lines = [], seen = {};
    form.querySelectorAll("input[name], textarea[name]").forEach(function (el) {
      if (seen[el.name] && el.type !== "radio") return;
      if ((el.type === "radio" || el.type === "checkbox") && !el.checked) return;
      var v = el.value.trim();
      if (v) { lines.push("■ " + el.name + "\n" + v); seen[el.name] = 1; }
    });
    var body = "PUMPS 台湾 短期キャンプ（2027年夏）仮申込み\n\n" + lines.join("\n\n") +
      "\n\n----------------------------------------\n請直接寄出這封郵件。／このメールをそのまま送信してください。";
    location.href = "mailto:" + form.getAttribute("data-mailto") +
      "?subject=" + encodeURIComponent(form.getAttribute("data-subject")) + "&body=" + encodeURIComponent(body);
    form.querySelector(".sent").classList.add("on");
  });
})();

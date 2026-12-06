/* 台湾 短期キャンプのページ（taiwan.html）の動き
   2026-12-06 2回目の作り直し（安部さん「AI感満載だ。やめて」）で、動きは最小限にした
   ・中国語／日本語の切り替え（端末に pumps_tw_lang。最初の表示は head の小さなスクリプトで決める）
   ・画面に入ったら少し浮いて出る（1回だけ）／よくある質問の開け閉め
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

  /* 画面に入ったら少し浮いて出る（1回だけ） */
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -8% 0px" });
    document.querySelectorAll(".up").forEach(function (el) {
      var sib = el.parentElement ? Array.prototype.indexOf.call(el.parentElement.children, el) : 0;
      if (el.classList.contains("g-item")) el.style.setProperty("--k", sib);
      io.observe(el);
    });
  } else {
    document.querySelectorAll(".up").forEach(function (el) { el.classList.add("in"); });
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

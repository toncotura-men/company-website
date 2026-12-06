/* 台湾 短期キャンプのページ（taiwan.html）の動き
   ・中国語／日本語の切り替え（端末に pumps_tw_lang で覚える。最初の表示は head の小さなスクリプトで決める）
   ・画面に入ったら少し浮いて出る（.rise）
   ・仮申込み：入力をメールの本文に入れて、メールの画面を開く（PUMPS の他のページと同じ受け方。送り先 info@haki-pro.com） */
(function () {
  var html = document.documentElement;
  var btns = document.querySelectorAll(".lang button");
  function setLang(l) {
    html.classList.toggle("ui-ja", l === "ja");
    html.classList.toggle("ui-zh", l !== "ja");
    html.lang = l === "ja" ? "ja" : "zh-Hant";
    btns.forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-lang") === l)); });
    document.title = l === "ja" ? "2027年 夏休み 広島 短期キャンプ｜PUMPS 野球スクール" : "2027 暑假 廣島短期棒球營｜PUMPS 棒球學校";
  }
  setLang(html.classList.contains("ui-ja") ? "ja" : "zh");
  btns.forEach(function (b) {
    b.addEventListener("click", function () {
      var l = b.getAttribute("data-lang");
      setLang(l);
      try { localStorage.setItem("pumps_tw_lang", l); } catch (e) {}
    });
  });

  var items = document.querySelectorAll(".rise");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -8% 0px" });
    items.forEach(function (el) { io.observe(el); });
  } else items.forEach(function (el) { el.classList.add("in"); });

  var form = document.getElementById("tw-form");
  if (form) form.addEventListener("submit", function (e) {
    e.preventDefault();
    if (!form.checkValidity()) { form.reportValidity(); return; }
    var lines = [];
    form.querySelectorAll("input[name], select[name], textarea[name]").forEach(function (el) {
      var v = el.value.trim();
      if (v) lines.push("■ " + el.name + "\n" + v);
    });
    var body = "PUMPS 台湾 短期キャンプ（2027年夏）仮申込み\n\n" + lines.join("\n\n") +
      "\n\n----------------------------------------\n請直接寄出這封郵件。／このメールをそのまま送信してください。";
    location.href = "mailto:" + form.getAttribute("data-mailto") +
      "?subject=" + encodeURIComponent(form.getAttribute("data-subject")) + "&body=" + encodeURIComponent(body);
    var sent = form.querySelector(".sent");
    if (sent) sent.classList.add("on");
  });
})();

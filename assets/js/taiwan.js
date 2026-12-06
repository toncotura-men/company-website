/* 台湾 短期キャンプのページ（taiwan.html）の動き
   2026-12-06 作り直し。動きはすべて「視差効果を減らす」の設定では止まる
   ・中国語／日本語の切り替え（端末に pumps_tw_lang。最初の表示は head の小さなスクリプトで決める）
   ・上の帯：下へ進むと白地で低くなる。台北→廣島の線が読んだ量だけ伸びる
   ・見出しが1文字ずつ下から／画面に入ったら浮く／写真が幕のように出る
   ・広島で得られる5つ：画面の真ん中を通る行だけ濃くなり、左の大きな数字が回る
   ・カープの写真：スクロールでゆっくり寄る／地図：スクロールで道すじが台北から広島へ伸びる
   ・よくある質問：開け閉め
   ・仮申込み：入力をメールの本文に入れて、メールの画面を開く（送り先 info@haki-pro.com） */
(function () {
  var html = document.documentElement;
  var reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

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

  /* 見出しを1文字ずつに分ける（読み上げは元の文のまま） */
  document.querySelectorAll(".split > span").forEach(function (box) {
    box.setAttribute("aria-label", box.textContent.replace(/​/g, ""));
    var i = 0;
    (function walk(node) {
      Array.from(node.childNodes).forEach(function (n) {
        if (n.nodeType === 3) {
          var frag = document.createDocumentFragment();
          Array.from(n.textContent.replace(/​/g, "")).forEach(function (c) {
            var s = document.createElement("span");
            s.className = "ch"; s.setAttribute("aria-hidden", "true");
            s.style.setProperty("--i", i++); s.textContent = c;
            frag.appendChild(s);
          });
          n.replaceWith(frag);
        } else if (n.nodeType === 1) walk(n);
      });
    })(box);
  });

  /* 画面に入ったら */
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
  }, { rootMargin: "0px 0px -10% 0px" });
  document.querySelectorAll(".rise, .reveal").forEach(function (el) { io.observe(el); });

  /* 5つ：真ん中を通る行 */
  var items = Array.from(document.querySelectorAll(".g-item"));
  var wheel = document.querySelector(".counter .now span");
  function setOn(el) {
    items.forEach(function (x) { x.classList.toggle("on", x === el); });
    if (wheel) wheel.style.transform = "translateY(" + (-(+el.dataset.n - 1) * 1) + "em)";
  }
  if (items.length) {
    setOn(items[0]);
    var io2 = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) setOn(e.target); });
    }, { rootMargin: "-48% 0px -48% 0px" });
    items.forEach(function (el) { io2.observe(el); });
  }

  /* よくある質問 */
  document.querySelectorAll(".qa button").forEach(function (b) {
    b.addEventListener("click", function () {
      var qa = b.parentElement, open = !qa.classList.contains("open");
      qa.classList.toggle("open", open);
      b.setAttribute("aria-expanded", String(open));
    });
  });

  /* スクロールに合わせて動く物 */
  var head = document.getElementById("head");
  var trip = head.querySelector(".trip");
  var wide = document.querySelector(".wide");
  var wideImg = wide && wide.querySelector("img");
  var mapSec = document.getElementById("trip");
  var map = mapSec && mapSec.querySelector(".map");
  var count = document.querySelector("[data-count]");
  var counted = false;
  function clamp(v) { return Math.max(0, Math.min(1, v)); }
  function onScroll() {
    var y = scrollY, vh = innerHeight;
    head.classList.toggle("scrolled", y > 40);
    trip.style.setProperty("--p", clamp(y / (document.documentElement.scrollHeight - vh)).toFixed(4));
    if (reduce) return;
    if (wide) {
      var r = wide.getBoundingClientRect();
      var t = clamp((vh - r.top) / (vh + r.height));
      wideImg.style.scale = (1.12 - t * .12).toFixed(4);
    }
    if (map) {
      var m = map.getBoundingClientRect();
      var p = clamp((vh * .85 - m.top) / (m.height * .9));
      map.style.setProperty("--draw", (1 - p).toFixed(4));
      map.classList.toggle("arrived", p > .98);
      if (count && !counted && p > .2) { counted = true; countUp(count); }
    }
  }
  function countUp(el) {
    var to = +el.dataset.count, t0 = performance.now();
    (function step(t) {
      var k = clamp((t - t0) / 900), e = 1 - Math.pow(1 - k, 3);
      el.textContent = Math.round(to * e);
      if (k < 1) requestAnimationFrame(step);
    })(t0);
  }
  if (reduce && map) { map.classList.add("arrived"); }
  var ticking = false;
  addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(function () { ticking = false; onScroll(); }); } }, { passive: true });
  addEventListener("resize", onScroll);
  onScroll();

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

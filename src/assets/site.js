// 전후 비교 슬라이더와 작업사례 분류 버튼. 스크립트가 없어도 모든 내용은 그대로 보인다.
document.querySelectorAll(".ba").forEach(function (box) {
  var range = box.querySelector("input[type=range]");
  if (!range) return;
  var set = function () { box.style.setProperty("--pos", range.value + "%"); };
  range.addEventListener("input", set);
  set();
});

document.querySelectorAll("[data-filter-group]").forEach(function (group) {
  var target = document.getElementById(group.getAttribute("data-filter-group"));
  if (!target) return;
  group.addEventListener("click", function (e) {
    var btn = e.target.closest("button[data-filter]");
    if (!btn) return;
    var f = btn.getAttribute("data-filter");
    group.querySelectorAll("button").forEach(function (b) {
      b.setAttribute("aria-pressed", String(b === btn));
    });
    target.querySelectorAll("[data-tag]").forEach(function (el) {
      el.hidden = f !== "all" && el.getAttribute("data-tag") !== f;
    });
  });
});

// 인스타그램 썸네일을 누르면 그 자리에서 영상을 재생한다. 막힌 환경에서는 링크로 새 창이 열린다.
document.querySelectorAll(".video-thumb[data-embed]").forEach(function (a) {
  a.addEventListener("click", function (ev) {
    ev.preventDefault();
    var f = document.createElement("iframe");
    f.src = a.getAttribute("data-embed");
    f.title = "인스타그램 영상";
    f.allow = "autoplay; encrypted-media; picture-in-picture";
    var box = document.createElement("div");
    box.className = "video-thumb is-playing";
    box.appendChild(f);
    a.replaceWith(box);
  }, { once: true });
});

// 문의 버튼 클릭 측정: 전화·문자·카카오톡 상담과 채널 연결을 구분한다.
// 클릭만 기록합니다. 실제 통화·상담·예약 완료를 뜻하지 않습니다. 개인정보는 보내지 않습니다.
// 이동을 막지 않도록 preventDefault를 쓰지 않고, 문서 전체에 리스너 하나만 둬서 한 번 클릭에 한 번만 기록됩니다.
// gtag(GA4)가 있으면 gtag, 없으면 dataLayer, 네이버 애널리틱스(wcs)가 있으면 wcs 까지 함께 보냅니다.
(function () {
  var body = document.body;
  var pickupKey = "gs-pickup-selection";
  function pickupSelection() {
    try {
      var selected = JSON.parse(sessionStorage.getItem(pickupKey));
      if (selected && Date.now() - selected.time < 30 * 60 * 1000 &&
          /^[a-z-]+$/.test(selected.key) && /^[a-z-]+$/.test(selected.category)) return selected;
      sessionStorage.removeItem(pickupKey);
    } catch (_) {}
    return null;
  }
  document.addEventListener("click", function (ev) {
    if (navigator.globalPrivacyControl === true || navigator.doNotTrack === "1") return;
    var a = ev.target.closest && ev.target.closest("a[href]");
    if (!a) return;
    var href = a.getAttribute("href") || "";
    // Static page link identifiers only. No customer contact or message content.
    var service = a.getAttribute("data-pickup-key");
    var category = a.getAttribute("data-pickup-category");
    if (service && category && typeof window.gtag === "function" &&
        /^[a-z-]+$/.test(service) && /^[a-z-]+$/.test(category)) {
      try { sessionStorage.setItem(pickupKey, JSON.stringify({ key: service, category: category, time: Date.now() })); } catch (_) {}
      window.gtag("event", "home_pickup_select", {
        pickup_service: service, pickup_category: category,
        page_path: location.pathname, transport_type: "beacon"
      });
    }
    var channel = /^tel:/i.test(href) ? "call" : /^sms:/i.test(href) ? "sms" : "";
    if (!channel) {
      try {
        var target = new URL(href, location.href);
        if (target.hostname === "pf.kakao.com") channel = /\/chat\/?$/.test(target.pathname) ? "kakao" : "kakao_channel";
      } catch (_) {}
    }
    if (!channel) return;
    var loc = a.getAttribute("data-loc") || (a.closest(".site-header") ? "상단" : a.closest(".actionbar") ? "고정" : a.closest(".closing, .site-footer") ? "하단" : "본문");
    var name = "click_" + channel;
    var contact = channel !== "kakao_channel";
    var params = {
      channel: channel,
      region: a.getAttribute("data-region") || "",
      page_path: location.pathname,
      button_location: loc,
      content_group: body.getAttribute("data-group") || "",
      content_topic: body.getAttribute("data-topic") || "",
      transport_type: "beacon"
    };
    if (typeof window.gtag === "function") {
      var selection = pickupSelection();
      if (selection) {
        params.pickup_service = selection.key;
        params.pickup_category = selection.category;
      }
      window.gtag("event", name, params);
      if (contact) window.gtag("event", "contact_click", params);
    } else {
      (window.dataLayer = window.dataLayer || []).push(Object.assign({ event: name }, params));
      if (contact) (window.dataLayer = window.dataLayer || []).push(Object.assign({ event: "contact_click" }, params));
    }
    if (window.wcs && typeof window.wcs.event === "function") {
      try { window.wcs.event(name, { region: params.region, channel: channel, button_location: loc }); } catch (e) {}
    }
  }, { passive: true });
})();

// 카카오톡 채널 추가 팝업: 닫으면 오늘 하루 안 보임 (2026-12-11 대표 요청)
(function () {
  var pop = document.getElementById("kakao-popup");
  if (!pop) return;
  var key = "gs-popup-hide";
  var today = new Date().toISOString().slice(0, 10);
  try { if (localStorage.getItem(key) === today) return; } catch (e) {}
  function close() {
    pop.hidden = true;
    try { localStorage.setItem(key, today); } catch (e) {}
  }
  setTimeout(function () { pop.hidden = false; }, 1200);
  pop.addEventListener("click", function (ev) {
    if (ev.target === pop || ev.target.hasAttribute("data-popup-close")) close();
  });
  pop.querySelector("a").addEventListener("click", function () { setTimeout(close, 300); });
  document.addEventListener("keydown", function (ev) { if (ev.key === "Escape" && !pop.hidden) close(); });
})();

// 캐릭터 FAQ 캐러셀: 보이는 장의 영상만 재생, 화살표·점·스와이프로 넘김
(function () {
  var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.querySelectorAll(".faqc-card").forEach(function (card) {
    var track = card.querySelector(".faqc-track");
    var slides = [].slice.call(track.children);
    var dots = [].slice.call(card.querySelectorAll(".faqc-dots button"));
    var prev = card.querySelector(".faqc-prev"), next = card.querySelector(".faqc-next");
    var cur = 0, onScreen = false;
    var timer = null;
    function go(i) { if (i === cur) { var v = slides[i].querySelector("video"); if (v) v.currentTime = 0; sync(); return; } track.scrollTo({ left: track.clientWidth * i, behavior: "smooth" }); }
    function sync() {
      cur = Math.round(track.scrollLeft / Math.max(1, track.clientWidth));
      dots.forEach(function (d, k) { d.setAttribute("aria-current", k === cur ? "true" : "false"); });
      prev.disabled = cur === 0; next.disabled = cur === slides.length - 1;
      clearTimeout(timer);
      slides.forEach(function (s, k) {
        var v = s.querySelector("video");
        s.classList.toggle("is-on", k === cur && onScreen);
        if (!v) {
          if (k === cur && onScreen && !reduce) timer = setTimeout(function () { go((cur + 1) % slides.length); }, +s.getAttribute("data-dur") || 4000);
          return;
        }
        if (k === cur && onScreen && !reduce) { var pr = v.play(); if (pr && pr.catch) pr.catch(function () { card.classList.add("needs-tap"); }); }
        else if (!v.paused) v.pause();
      });
    }
    var t; track.addEventListener("scroll", function () { clearTimeout(t); t = setTimeout(sync, 80); }, { passive: true });
    prev.addEventListener("click", function () { go(Math.max(0, cur - 1)); });
    next.addEventListener("click", function () { go(Math.min(slides.length - 1, cur + 1)); });
    dots.forEach(function (d, k) { d.addEventListener("click", function () { go(k); }); });
    track.addEventListener("keydown", function (ev) { if (ev.key === "ArrowRight") go(Math.min(slides.length - 1, cur + 1)); if (ev.key === "ArrowLeft") go(Math.max(0, cur - 1)); });
    slides.forEach(function (s, k) { var v = s.querySelector("video"); if (v) v.addEventListener("ended", function () { if (k === cur) go((cur + 1) % slides.length); }); });
    var tap = document.createElement("button"); tap.type = "button"; tap.className = "faqc-play"; tap.setAttribute("aria-label", "영상 재생"); tap.textContent = "▶";
    card.querySelector(".faqc-media").appendChild(tap);
    tap.addEventListener("click", function () { card.classList.remove("needs-tap"); onScreen = true; var v = slides[cur].querySelector("video"); if (v) v.play().catch(function () {}); sync(); });
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (es) { onScreen = es[0].isIntersecting; sync(); }, { threshold: 0.25 }).observe(card);
    } else { onScreen = true; sync(); }
    sync();
  });
})();

// 홈 전후 비교: 몇 초마다 다른 현장으로. 막대를 움직이거나 점을 누르면 잠시 멈춘다.
(function () {
  var box = document.querySelector(".ba-rot");
  if (!box) return;
  var pairs = box.querySelectorAll(".ba-pair"), fig = box.closest("figure");
  var dots = fig.querySelectorAll(".ba-dots button"), cap = fig.querySelector(".ba-cap-t");
  var n = pairs.length, cur = 0, hold = 0;
  if (n < 2) return;
  var show = function (i) {
    cur = (i + n) % n;
    pairs.forEach(function (el, k) { el.classList.toggle("on", k === cur); });
    dots.forEach(function (d, k) { if (k === cur) d.setAttribute("aria-current", "true"); else d.removeAttribute("aria-current"); });
    if (cap) cap.textContent = pairs[cur].getAttribute("data-cap");
    var nx = pairs[(cur + 1) % n].querySelectorAll("img");
    nx.forEach(function (im) { im.loading = "eager"; });
  };
  dots.forEach(function (d, k) { d.addEventListener("click", function () { hold = Date.now(); show(k); }); });
  box.querySelector("input[type=range]").addEventListener("input", function () { hold = Date.now(); });
  if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  var vis = true;
  if ("IntersectionObserver" in window) new IntersectionObserver(function (es) { vis = es[0].isIntersecting; }).observe(box);
  setInterval(function () {
    if (!vis || document.hidden || Date.now() - hold < 12000) return;
    show(cur + 1);
  }, 5000);
})();

// 홈 강산이: 자세와 말풍선이 번갈아 바뀐다. 하단 강산이는 화면에 들어오면 쏙 올라온다.
(function () {
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var m = document.querySelector(".mascot");
  if (m && !reduce) {
    var poses = m.querySelectorAll(".m-pose"), say = m.querySelector(".m-say span"), i = 0, vis = true;
    if ("IntersectionObserver" in window) new IntersectionObserver(function (es) { vis = es[0].isIntersecting; }).observe(m);
    setInterval(function () {
      if (!vis || document.hidden) return;
      poses[i].classList.remove("on");
      i = (i + 1) % poses.length;
      poses[i].classList.add("on");
      say.classList.remove("pop"); void say.offsetWidth;
      say.textContent = poses[i].getAttribute("data-say"); say.classList.add("pop");
    }, 3400);
  }
  var cc = document.querySelector(".char-closing");
  if (cc) {
    if (reduce || !("IntersectionObserver" in window)) cc.classList.add("in");
    else new IntersectionObserver(function (es, o) { if (es[0].isIntersecting) { cc.classList.add("in"); o.disconnect(); } }, { threshold: 0.5 }).observe(cc);
  }
})();

// 가로 슬라이드: 계속 천천히 흐른다(끝없이 이어짐). 마우스를 올리거나 만지면 멈추고, 화살표로 한 장씩 넘길 수 있다.
(function () {
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.querySelectorAll(".auto-rail").forEach(function (rail) {
    var items = [].slice.call(rail.children);
    if (items.length < 2) return;
    var ctrl = document.createElement("div"); ctrl.className = "rail-ctrl";
    ctrl.innerHTML = '<span class="rail-bar"><i></i></span><button type="button" aria-label="이전">‹</button><button type="button" aria-label="다음">›</button>';
    rail.parentNode.insertBefore(ctrl, rail.nextSibling);
    var bar = ctrl.querySelector(".rail-bar i"), btns = ctrl.querySelectorAll("button");
    if (!reduce) {  // 끝에서 처음으로 자연스럽게 이어지도록 같은 카드를 한 번 더 붙인다 (읽기 프로그램·키보드에는 숨김)
      items.forEach(function (el) {
        var c = el.cloneNode(true); c.setAttribute("aria-hidden", "true"); c.classList.add("rail-clone");
        c.querySelectorAll("a,button,[tabindex]").forEach(function (x) { x.setAttribute("tabindex", "-1"); });
        c.querySelectorAll("img").forEach(function (im) { im.loading = "lazy"; });
        rail.appendChild(c);
      });
      rail.style.scrollSnapType = "none";
    }
    var half = function () { return items[items.length - 1].offsetLeft + items[items.length - 1].offsetWidth - items[0].offsetLeft + (parseFloat(getComputedStyle(rail).columnGap) || 24); };
    var step = function () { return items[0].getBoundingClientRect().width + (parseFloat(getComputedStyle(rail).columnGap) || 24); };
    var pos = 0, paused = false, until = 0, vis = false, last = 0;
    var upd = function () { var h = reduce ? rail.scrollWidth - rail.clientWidth : half(); bar.style.width = (h > 0 ? ((rail.scrollLeft % h) / h) * 100 : 100) + "%"; };
    rail.addEventListener("scroll", function () { if (Math.abs(rail.scrollLeft - pos) > 2) pos = rail.scrollLeft; upd(); }, { passive: true });
    var nudge = function (d) {
      until = performance.now() + 2500;
      var h = half();
      if (!reduce && d < 0 && rail.scrollLeft < step()) { rail.scrollLeft += h; pos = rail.scrollLeft; }
      rail.scrollBy({ left: d * step(), behavior: "smooth" });
    };
    btns[0].addEventListener("click", function () { nudge(-1); });
    btns[1].addEventListener("click", function () { nudge(1); });
    rail.addEventListener("mouseenter", function () { paused = true; });
    rail.addEventListener("mouseleave", function () { paused = false; pos = rail.scrollLeft; });
    ["touchstart", "wheel", "focusin"].forEach(function (ev) { rail.addEventListener(ev, function () { until = performance.now() + 3000; }, { passive: true }); });
    if (reduce) return;
    if ("IntersectionObserver" in window) new IntersectionObserver(function (es) { vis = es[0].isIntersecting; }).observe(rail); else vis = true;
    var speed = rail.classList.contains("videos") ? 38 : 32;  // 초당 픽셀
    function tick(now) {
      var dt = last ? Math.min(64, now - last) : 16; last = now;
      if (vis && !paused && !document.hidden && now > until) {
        pos += speed * dt / 1000;
        var h = half();
        if (pos >= h) pos -= h;
        rail.scrollLeft = pos;
      } else { pos = rail.scrollLeft; var h2 = half(); if (pos >= h2) { pos -= h2; rail.scrollLeft = pos; } }
      requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  });
})();

// 카카오 상담의 '이전 페이지': 공개 페이지의 정식 주소와 지정 상담 링크만 사용한다.
(function () {
  function isPublicCanonicalPage() {
    var loc = window.location;
    var canonical = document.querySelector('link[rel="canonical"]');
    return loc.origin === "https://gangsanjawon.com" &&
      canonical && canonical.href === loc.href &&
      loc.href === loc.origin + loc.pathname;
  }
  document.addEventListener("click", function (event) {
    if (!event.isTrusted || event.defaultPrevented || !isPublicCanonicalPage()) return;
    var origin = event.target;
    var link = origin && typeof origin.closest === "function" &&
      origin.closest('a[data-channel="kakao"]');
    if (!link || link.href !== "https://pf.kakao.com/_rxnxbSX/chat") return;
    var prior = link.getAttribute("referrerpolicy");
    // URL의 쿼리·해시는 전달하지 않는다. 다른 링크와 기본 클릭 동작은 그대로 둔다.
    link.setAttribute("referrerpolicy", "no-referrer-when-downgrade");
    window.setTimeout(function () {
      if (prior === null) link.removeAttribute("referrerpolicy");
      else link.setAttribute("referrerpolicy", prior);
    }, 0);
  }, true);
})();


// 주요 품목·지역의 상단 검색 답변에서 기존 공식 상담 버튼을 바로 이용한다.
// 링크를 복제할 뿐, 기존 연락처·GA4 이벤트 처리·개인정보 및 리퍼러 정책은 변경하지 않는다.
(function () {
  var paths = [
    "/column/fitness.html", "/items/fitness.html", "/column/mattress-bed.html",
    "/items/bed-mattress.html", "/items/mattress.html", "/column/wardrobe.html",
    "/items/wardrobe.html", "/column/sofa.html", "/items/sofa.html",
    "/items/office-furniture.html", "/column/office.html", "/services/household.html",
    "/estimate.html", "/local/seoul.html", "/local/incheon.html", "/local/goyang.html",
    "/local/paju.html", "/local/gimpo.html", "/local/seongnam.html"
  ];
  if (paths.indexOf(location.pathname) < 0) return;
  var note = document.querySelector('.inquiry-strip[aria-labelledby="search-intent-answer"] .note');
  var links = note && note.querySelector(".checklist");
  var kakao = document.querySelector('.actionbar a[data-channel="kakao"]');
  var call = document.querySelector('.actionbar a[data-channel="call"]');
  if (!note || !links || !kakao || !call || note.querySelector(".quote-quick")) return;
  var panel = document.createElement("div");
  panel.className = "quote-quick";
  var row = document.createElement("div");
  row.className = "btn-row";
  function button(original, title) {
    var clone = original.cloneNode(true);
    clone.setAttribute("data-loc", "상단 견적");
    var label = clone.querySelector("span");
    if (label) label.textContent = title;
    return clone;
  }
  row.appendChild(button(kakao, "카톡으로 사진 무료견적"));
  row.appendChild(button(call, "전화 상담"));
  var hint = document.createElement("p");
  hint.className = "quote-quick-hint";
  hint.textContent = "물건 사진·동네·층수·엘리베이터 유무·희망 날짜를 알려 주세요. 견적만 받아보셔도 됩니다.";
  panel.appendChild(row);
  panel.appendChild(hint);
  note.insertBefore(panel, links);
})();

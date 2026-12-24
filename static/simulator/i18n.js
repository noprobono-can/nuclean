(function () {
  "use strict";
  var KEY = "smr-lang";
  var locale = "tr";
  var PACK = {
    tr: {
      "view.label": "Görünüm", "view.desktop": "Masaüstü", "view.phone": "Telefon",
      "brand.title": "NUCLEAN · SMR tesis simülatörü", "brand.sub": "Küçük modüler reaktör sahası · IAEA 2024–2026 katalog ve kamu planlama aralıkları",
      "tab.site": "Saha", "tab.ops": "İşletme", "tab.market": "Pazar",
      "panel.scenarios": "Senaryolar", "panel.tech": "Teknoloji", "panel.site": "Saha ülkesi",
      "panel.capacity": "Kapasite", "panel.ops": "İşletme parametreleri", "panel.econ": "Ekonomi varsayımları",
      "panel.layout": "Saha yerleşimi", "panel.calendar": "Yakıt ve işletme takvimi",
      "panel.flow": "Enerji ve saha akışı", "panel.regs": "Lisans ve saha notları",
      "panel.brief": "Planlama özeti", "panel.catalogue": "Katalog aileleri",
      "panel.econRef": "Ekonomi ve takvim referansı", "panel.marketRef": "Ülke piyasası ve otorite",
      "panel.uses": "Isı, yüzer saha ve mikro konuşlanma", "panel.sources": "Kaynaklar",
      "panel.alerts": "Uyarılar", "panel.econBox": "Ekonomi", "panel.opsBox": "Operasyon",
      "hint.tech": "IAEA SMR kataloğundaki aileler. Modül gücü ve çevrim, seçilen ailenin planlama varsayılanıdır. 2024 kataloğu kara ve yüzer su soğutmalı, HTGR, hızlı spektrum, erimiş tuz ve mikroreaktörleri ayırır.",
      "hint.site": "Otorite notu ve 2025 toptan elektrik fiyatı seçilen ülkeye göre yazılır. Fiyat, kapasite ödemesi ve şebeke bedeli içermeyen enerji piyasası referansıdır.",
      "hint.ops": "Isı satışı, elektrik üretiminden ayrılan ısıl gücün bölgesel ısı veya proses ısısına verilmesidir. HTGR ve bazı tuz tasarımlarında daha yüksek pay mümkündür.",
      "hint.econ": "Overnight maliyet, finansman hariç gece yarısı inşa maliyetidir. FOAK ilk ünite, NOAK seri ünite varsayımıdır. 300 MWe sınıfı kamu aralığı yaklaşık 5.500–10.000 $/kWe’dir; teklif değildir.",
      "hint.catalogue": "Temsilî tasarımlar IAEA SMR Technology Catalogue 2024 ve 2026 baskılarındaki kamuya açık planlama değerleridir. Seçilen aile vurgulanır.",
      "hint.econRef": "INL meta-analizi ve NREL ATB, 300 MWe sınıfı SMR için finansmansız overnight maliyeti ve saha inşaatından ticari işletmeye süreyi aralık olarak verir. Değerler 2030 civarı sonraki ticari ünite varsayımına yakındır; FOAK primi ayrıca uygulanır.",
      "hint.marketRef": "2025 yıllık toptan enerji fiyatları. Kanada için ulusal tek fiyat yoktur; Alberta havuz fiyatı ayrıca yazılır. 2026 ikinci yarısında bazı Avrupa piyasaları yükselmiştir.",
      "brief.lead": "IAEA, SMR’yi tipik olarak 300 MWe’ye kadar, büyük ölçüde fabrikada üretilip sahada birleştirilen reaktör olarak tanımlar. Mikroreaktörler bu ailenin alt kümesidir; elektrik çıkışı tipik olarak 10 MWe’ye, ısıl güç 30 MWt’ye kadardır.",
      "brief.family": "Seçilen aile", "brief.cost": "Maliyet aralığı", "brief.price": "Toptan referans", "brief.heat": "Isı kullanımı",
      "col.family": "Aile", "col.design": "Temsilî tasarım", "col.life": "Ömür (yıl)", "col.cycle": "Çevrim (ay)", "col.foot": "Ayak izi",
      "col.case": "Senaryo", "col.overnight": "Overnight", "col.build": "İnşaat", "col.cf": "Kapasite faktörü",
      "col.country": "Ülke", "col.auth": "Otorite", "col.wholesale": "2025 toptan", "col.note": "Not",
      "use.heat": "Isı", "use.marine": "Yüzer saha", "use.micro": "Mikroreaktör", "use.site": "Saha",
      "hint.layout": "Yerleşim seçili senaryoyu metre ölçeğinde çizer. Korunan alan nükleer ada, türbin adası ve yakıt binasını; saha çevresi soğutma, şalt ve kuru depolamayı kapsar.",
      "ctrl.deploy": "Konuşlanma", "deploy.land": "Kara", "deploy.marine": "Yüzer",
      "ctrl.siteCountry": "Ülke", "ctrl.modules": "Modül sayısı", "ctrl.mwe": "Modül net gücü",
      "ctrl.cf": "Kapasite faktörü", "ctrl.life": "Tasarım ömrü", "ctrl.cycle": "Yakıt çevrimi",
      "ctrl.outage": "Yenileme duruşu", "ctrl.build": "İnşaat süresi", "ctrl.cool": "Soğutma",
      "cool.wet": "Islak kule", "cool.dry": "Kuru soğutma", "ctrl.heat": "Isı satışı payı",
      "ctrl.price": "Elektrik fiyatı", "ctrl.heatPrice": "Isı fiyatı", "ctrl.overnight": "Overnight maliyet",
      "ctrl.kind": "Maliyet bazı", "ctrl.wacc": "İskonto",
      "btn.play": "Yılı oynat", "btn.pdf": "Senaryo özeti (PDF)", "btn.twin": "3B dijital ikiz", "btn.mobile": "Mobil ikiz",
      "plan.fit": "Sığdır", "twin.title": "3B dijital ikiz", "twin.close": "Kapat",
      "twin.hint": "Sürükle: döndür · Shift: kaydır · Tekerlek: yaklaş",
      "twin.blend": "Blend sahnesi",
      "twin.legend.rx": "Reaktör kabuğu", "twin.legend.ni": "Nükleer ada", "twin.legend.ci": "Türbin adası",
      "twin.legend.cool": "Soğutma", "twin.legend.swyd": "Şalt", "twin.legend.out": "Duruştaki modül",
      "kpi.power": "Net güç", "kpi.energy": "Yıllık üretim", "kpi.capex": "CAPEX",
      "kpi.lcoe": "LCOE", "kpi.staff": "Kadro", "kpi.site": "Saha alanı", "kpi.payback": "Geri ödeme",
      "week": "Hafta", "year": "yıl", "disclaimer": "Planlama modelidir. Lisans, güvenlik analizi veya işletme talimatı değildir."
    },
    en: {
      "view.label": "View", "view.desktop": "Desktop", "view.phone": "Phone",
      "brand.title": "NUCLEAN · SMR facility simulator", "brand.sub": "Small modular reactor site · IAEA 2024–2026 catalogue and public planning ranges",
      "tab.site": "Site", "tab.ops": "Operations", "tab.market": "Market",
      "panel.scenarios": "Scenarios", "panel.tech": "Technology", "panel.site": "Site country",
      "panel.capacity": "Capacity", "panel.ops": "Operating parameters", "panel.econ": "Economic assumptions",
      "panel.layout": "Site layout", "panel.calendar": "Fuel and operations calendar",
      "panel.flow": "Energy and site flow", "panel.regs": "Licensing and site notes",
      "panel.brief": "Planning brief", "panel.catalogue": "Catalogue families",
      "panel.econRef": "Cost and schedule reference", "panel.marketRef": "Country market and authority",
      "panel.uses": "Heat, marine site and micro deployment", "panel.sources": "Sources",
      "panel.alerts": "Alerts", "panel.econBox": "Economics", "panel.opsBox": "Operations",
      "hint.tech": "Families follow the IAEA SMR catalogue. Module output and cycle are planning defaults for the selected family. The 2024 catalogue separates land and marine water-cooled, HTGR, fast-spectrum, molten-salt and microreactor lines.",
      "hint.site": "The authority note and 2025 wholesale power price follow the selected country. The price is an energy-market reference and excludes capacity payments and grid charges.",
      "hint.ops": "Heat offtake is the share of thermal power diverted from electricity to district or process heat. Higher shares are more typical of HTGR and some salt designs.",
      "hint.econ": "Overnight cost excludes financing. FOAK is first-of-a-kind; NOAK is a later serial unit. The public 300 MWe-class range is about 5,500–10,000 USD/kWe, not an offer.",
      "hint.catalogue": "Representative designs use public planning figures from the IAEA SMR Technology Catalogue 2024 and 2026 editions. The selected family is highlighted.",
      "hint.econRef": "The INL meta-analysis and NREL ATB give overnight cost and site-construction-to-commercial-operation ranges for a 300 MWe-class SMR. The figures sit near a next commercial unit around 2030; a FOAK premium is applied separately.",
      "hint.marketRef": "2025 annual wholesale energy prices. Canada has no single national price; the Alberta pool price is shown separately. Some European markets rose in the second half of 2026.",
      "brief.lead": "The IAEA describes an SMR as a reactor typically up to 300 MWe, largely factory-built and assembled on site. Microreactors are a subset of this family, typically up to 10 MWe and 30 MWth.",
      "brief.family": "Selected family", "brief.cost": "Cost range", "brief.price": "Wholesale reference", "brief.heat": "Heat use",
      "col.family": "Family", "col.design": "Representative design", "col.life": "Life (yr)", "col.cycle": "Cycle (mo)", "col.foot": "Footprint",
      "col.case": "Case", "col.overnight": "Overnight", "col.build": "Construction", "col.cf": "Capacity factor",
      "col.country": "Country", "col.auth": "Authority", "col.wholesale": "2025 wholesale", "col.note": "Note",
      "use.heat": "Heat", "use.marine": "Marine site", "use.micro": "Microreactor", "use.site": "Site",
      "hint.layout": "The layout draws the selected scenario to metre scale. The protected area holds the nuclear island, turbine island and fuel building; cooling, switchyard and dry storage sit on the wider site.",
      "ctrl.deploy": "Deployment", "deploy.land": "Land", "deploy.marine": "Marine",
      "ctrl.siteCountry": "Country", "ctrl.modules": "Modules", "ctrl.mwe": "Module net output",
      "ctrl.cf": "Capacity factor", "ctrl.life": "Design life", "ctrl.cycle": "Fuel cycle",
      "ctrl.outage": "Refuelling outage", "ctrl.build": "Construction time", "ctrl.cool": "Cooling",
      "cool.wet": "Wet tower", "cool.dry": "Dry cooling", "ctrl.heat": "Heat offtake",
      "ctrl.price": "Power price", "ctrl.heatPrice": "Heat price", "ctrl.overnight": "Overnight cost",
      "ctrl.kind": "Cost basis", "ctrl.wacc": "Discount rate",
      "btn.play": "Play year", "btn.pdf": "Scenario summary (PDF)", "btn.twin": "3D digital twin", "btn.mobile": "Mobile twin",
      "plan.fit": "Fit", "twin.title": "3D digital twin", "twin.close": "Close",
      "twin.hint": "Drag: rotate · Shift: pan · Wheel: zoom",
      "twin.blend": "Blend scene",
      "twin.legend.rx": "Reactor shell", "twin.legend.ni": "Nuclear island", "twin.legend.ci": "Turbine island",
      "twin.legend.cool": "Cooling", "twin.legend.swyd": "Switchyard", "twin.legend.out": "Module in outage",
      "kpi.power": "Net power", "kpi.energy": "Annual output", "kpi.capex": "CAPEX",
      "kpi.lcoe": "LCOE", "kpi.staff": "Staff", "kpi.site": "Site area", "kpi.payback": "Payback",
      "week": "Week", "year": "year", "disclaimer": "Planning model. Not a licence, safety case or operating instruction."
    }
  };

  function pick() {
    try {
      var q = new URLSearchParams(location.search).get("lang");
      if (q === "en" || q === "tr") return q;
    } catch (e) {}
    try {
      var s = localStorage.getItem(KEY);
      if (s === "en" || s === "tr") return s;
    } catch (e2) {}
    return "tr";
  }

  function t(key) {
    var pack = PACK[locale] || PACK.tr;
    return pack[key] != null ? pack[key] : key;
  }

  function applyDom() {
    document.querySelectorAll("[data-i18n]").forEach(function (node) {
      var val = t(node.getAttribute("data-i18n"));
      if (node.tagName === "INPUT") node.placeholder = val;
      else node.textContent = val;
    });
    document.title = t("brand.title");
    document.documentElement.lang = locale;
    document.querySelectorAll("[data-lang]").forEach(function (btn) {
      btn.classList.toggle("on", btn.getAttribute("data-lang") === locale);
    });
  }

  function setLocale(lang) {
    if (lang !== "en" && lang !== "tr") return;
    locale = lang;
    try { localStorage.setItem(KEY, lang); } catch (e) {}
    applyDom();
    window.dispatchEvent(new Event("smr-locale"));
  }

  locale = pick();
  window.SMR_i18n = { t: t, setLocale: setLocale, getLocale: function () { return locale; }, applyDom: applyDom };
  document.addEventListener("DOMContentLoaded", function () {
    applyDom();
    document.querySelectorAll("[data-lang]").forEach(function (btn) {
      btn.addEventListener("click", function () { setLocale(btn.getAttribute("data-lang")); });
    });
  });
})();

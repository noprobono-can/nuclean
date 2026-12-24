(function () {
  "use strict";

  var TECH = {
    ipwr: { id: "ipwr", tr: "İntegral PWR", en: "Integral PWR", mwe: 77, mwt: 250, cf: 95, cycle: 18, outage: 10, life: 60, overnight: 5500, noak: 0.72, heatMax: 15, staff: 22, island: 42, noteTr: "Havuz içinde çok modüllü integral PWR. Ortak kontrol odası.", noteEn: "Multi-module integral PWR in a shared pool. Common control room." },
    pwr: { id: "pwr", tr: "Çevrim PWR", en: "Loop PWR", mwe: 300, mwt: 1000, cf: 92, cycle: 18, outage: 21, life: 60, overnight: 5200, noak: 0.74, heatMax: 10, staff: 36, island: 56, noteTr: "Tek veya çift üniteli basınçlı su SMR.", noteEn: "Single- or twin-unit pressurized-water SMR." },
    bwr: { id: "bwr", tr: "BWR", en: "BWR", mwe: 300, mwt: 870, cf: 95, cycle: 24, outage: 10, life: 60, overnight: 6100, noak: 0.73, heatMax: 10, staff: 34, island: 50, noteTr: "Doğal dolaşımlı kaynar sulu SMR. Katalog ayak izi yaklaşık 11.550 m²; üretici güç bloğu 9.800 m².", noteEn: "Natural-circulation boiling-water SMR. Catalogue footprint about 11,550 m²; vendor power block 9,800 m²." },
    htgr: { id: "htgr", tr: "HTGR", en: "HTGR", mwe: 80, mwt: 200, cf: 90, cycle: 18, outage: 20, life: 60, overnight: 7800, noak: 0.70, heatMax: 40, staff: 20, island: 40, noteTr: "Yüksek sıcaklıklı gaz soğutmalı. Proses ısısı ve elektrik birlikte planlanır.", noteEn: "High-temperature gas-cooled. Process heat and power are planned together." },
    msr: { id: "msr", tr: "Erimiş tuz", en: "Molten salt", mwe: 100, mwt: 250, cf: 90, cycle: 24, outage: 14, life: 40, overnight: 8500, noak: 0.70, heatMax: 30, staff: 24, island: 38, noteTr: "Düşük basınçlı tuz soğutmalı / yakıtlı aile. Isı uygulaması güçlüdür.", noteEn: "Low-pressure salt-cooled or salt-fuelled family. Heat applications are material." },
    sfr: { id: "sfr", tr: "Sodyum hızlı", en: "Sodium fast", mwe: 345, mwt: 840, cf: 90, cycle: 18, outage: 21, life: 60, overnight: 8000, noak: 0.72, heatMax: 15, staff: 40, island: 62, noteTr: "Sodyum soğutmalı hızlı spektrum. Bazı tasarımlarda ısı deposu ile esnek çıkış.", noteEn: "Sodium-cooled fast spectrum. Some designs add thermal storage for flexible output." },
    lfr: { id: "lfr", tr: "Kurşun soğutmalı", en: "Lead-cooled", mwe: 200, mwt: 480, cf: 90, cycle: 24, outage: 21, life: 60, overnight: 8300, noak: 0.71, heatMax: 15, staff: 32, island: 48, noteTr: "Kurşun veya kurşun-bizmut soğutmalı hızlı SMR.", noteEn: "Lead or lead-bismuth cooled fast SMR." },
    micro: { id: "micro", tr: "Mikroreaktör", en: "Microreactor", mwe: 5, mwt: 15, cf: 95, cycle: 96, outage: 30, life: 20, overnight: 12000, noak: 0.68, heatMax: 25, staff: 8, island: 18, noteTr: "IAEA’ya göre tipik olarak 10 MWe ve 30 MWt’ye kadar. Uzak saha, maden ve ada yükleri.", noteEn: "Typically up to 10 MWe and 30 MWth in IAEA usage. Remote sites, mines and island loads." }
  };

  var COUNTRIES = {
    TR: { tr: "Türkiye", en: "Türkiye", price: 66, priceNoteTr: "EPİAŞ PTF 2025 yıllık ortalama 66,42 $/MWh", priceNoteEn: "EPİAŞ day-ahead 2025 annual mean 66.42 USD/MWh", authTr: "NDK. 7381 sayılı Kanun. 2 Ekim 2026 yönetmeliği, aynı işlev ve tasarımdaki çok modüllü tesisi tek ünite sayar. SMR çerçeve kanunu taslağı açıklanmıştır; yasalaşma tarihi belirsizdir.", authEn: "NDK. Law No. 7381. The 2 October 2026 regulation treats a same-function, same-design multi-module plant as one unit. A draft SMR framework law has been announced; enactment timing is uncertain." },
    US: { tr: "ABD", en: "United States", price: 51, priceNoteTr: "PJM 2025 enerji LMP 50,73 $/MWh. Kapasite ve iletim dahil toptan maliyet 82,67 $/MWh", priceNoteEn: "PJM 2025 energy LMP 50.73 USD/MWh. Wholesale cost including capacity and transmission 82.67 USD/MWh", authTr: "NRC. ABD nükleer düzenleyicisi.", authEn: "NRC. United States nuclear regulator." },
    CA: { tr: "Kanada", en: "Canada", price: 32, priceNoteTr: "Ulusal tek toptan fiyat yoktur. Alberta 2025 havuz ortalaması yaklaşık 32 $/MWh", priceNoteEn: "No single national wholesale price. Alberta 2025 pool average about 32 USD/MWh", authTr: "CNSC. Kanada nükleer düzenleyicisi.", authEn: "CNSC. Canadian nuclear regulator." },
    UK: { tr: "Birleşik Krallık", en: "United Kingdom", price: 105, priceNoteTr: "Büyük Britanya 2025 gün öncesi yaklaşık 104–105 $/MWh", priceNoteEn: "Great Britain 2025 day-ahead about 104–105 USD/MWh", authTr: "ONR. Birleşik Krallık nükleer düzenleyicisi.", authEn: "ONR. United Kingdom nuclear regulator." },
    PL: { tr: "Polonya", en: "Poland", price: 113, priceNoteTr: "2025 gün öncesi yaklaşık 113 $/MWh. 2026 ikinci yarısında fiyatlar yükselmiştir", priceNoteEn: "2025 day-ahead about 113 USD/MWh. Prices rose in the second half of 2026", authTr: "PAA. Polonya nükleer düzenleyicisi.", authEn: "PAA. Polish nuclear regulator." },
    RO: { tr: "Romanya", en: "Romania", price: 117, priceNoteTr: "2025 gün öncesi yaklaşık 117 $/MWh. 2026 ikinci yarısında fiyatlar yükselmiştir", priceNoteEn: "2025 day-ahead about 117 USD/MWh. Prices rose in the second half of 2026", authTr: "CNCAN. Romanya nükleer düzenleyicisi.", authEn: "CNCAN. Romanian nuclear regulator." },
    FR: { tr: "Fransa", en: "France", price: 70, priceNoteTr: "2025 gün öncesi yaklaşık 70 $/MWh", priceNoteEn: "2025 day-ahead about 70 USD/MWh", authTr: "ASNR. Fransa nükleer düzenleyicisi.", authEn: "ASNR. French nuclear regulator." },
    SE: { tr: "İsveç", en: "Sweden", price: 46, priceNoteTr: "2025 toptan yaklaşık 46 $/MWh", priceNoteEn: "2025 wholesale about 46 USD/MWh", authTr: "SSM. İsveç nükleer düzenleyicisi.", authEn: "SSM. Swedish nuclear regulator." }
  };

  var CATALOGUE = [
    { id: "ipwr", design: "NuScale NPM", mwe: "77", mwt: "250", life: "60", cycle: "18", footTr: "VOYGR-12 saha yaklaşık 14 ha", footEn: "VOYGR-12 site about 14 ha" },
    { id: "pwr", design: "Rolls-Royce SMR", mwe: "470", mwt: "1358", life: "60", cycle: "18", footTr: "Katalog saha yaklaşık 54.500 m²", footEn: "Catalogue site about 54,500 m²" },
    { id: "bwr", design: "BWRX-300", mwe: "300", mwt: "870", life: "60", cycle: "12–24", footTr: "Katalog 11.550 m²; üretici güç bloğu 9.800 m²", footEn: "Catalogue 11,550 m²; vendor power block 9,800 m²" },
    { id: "htgr", design: "Xe-100 / HTR-PM", mwe: "80 / 210", mwt: "200 / 500", life: "60", cycle: "18", footTr: "HTR-PM işletmede; ayak izi tasarıma bağlı", footEn: "HTR-PM in operation; footprint is design-specific" },
    { id: "msr", design: "—", mwe: "100", mwt: "250", life: "40", cycle: "24", footTr: "Aile varsayılanı; ticari ayak izi belirsiz", footEn: "Family default; commercial footprint uncertain" },
    { id: "sfr", design: "Natrium", mwe: "345", mwt: "840", life: "60", cycle: "18", footTr: "Isı deposu bazı tasarımlarda vardır", footEn: "Some designs add thermal storage" },
    { id: "lfr", design: "BREST-OD-300", mwe: "300", mwt: "700", life: "—", cycle: "—", footTr: "İnşa halinde; aile varsayılanı 200 MWe", footEn: "Under construction; family default 200 MWe" },
    { id: "micro", design: "eVinci / Pele", mwe: "1.5–5", mwt: "3–15", life: "8–20", cycleTr: "uzun", cycleEn: "long", footTr: "Konteyner veya uzak saha zarfı", footEn: "Container or remote-site envelope" }
  ];

  var SOURCES = [
    { tr: "IAEA SMR Technology Catalogue 2024", en: "IAEA SMR Technology Catalogue 2024", url: "https://aris.iaea.org/publications/SMR_catalogue_2024.pdf" },
    { tr: "IAEA SMR Technology Catalogue 2026", en: "IAEA SMR Technology Catalogue 2026", url: "https://aris.iaea.org/Publications/SMR_catalogue_2026.pdf" },
    { tr: "IAEA nükleer kojenerasyon sıcaklık bantları", en: "IAEA nuclear cogeneration temperature bands", url: "https://www.iaea.org/topics/non-electric-applications/industrial-applications-and-nuclear-cogeneration" },
    { tr: "NREL / NLR Annual Technology Baseline, nükleer", en: "NREL / NLR Annual Technology Baseline, nuclear", url: "https://atb.nlr.gov/electricity/2025/nuclear" },
    { tr: "INL ileri nükleer maliyet meta-analizi", en: "INL meta-analysis of advanced nuclear cost estimates", url: "https://gain.inl.gov/content/uploads/4/2024/11/INL-RPT-24-77048-Meta-Analysis-of-Adv-Nuclear-Reactor-Cost-Estimations.pdf" },
    { tr: "GE Vernova BWRX-300 genel tanım", en: "GE Vernova BWRX-300 general description", url: "https://www.gevernova.com/content/dam/gevernova-nuclear/global/en_us/documents/carbon-free-power/005N9751-BWRX-300-General-Description.pdf" },
    { tr: "Dünya Nükleer Birliği, Türkiye ülke profili", en: "World Nuclear Association, Turkey country profile", url: "https://world-nuclear.org/information-library/country-profiles/countries-t-z/turkey" },
    { tr: "PJM 2025 piyasa izleme raporu", en: "PJM 2025 state of the market report", url: "https://www.pjm.com/-/media/DotCom/committees-groups/committees/mc/2026/20260424-special/2025-annual-state-of-the-market-report-for-pjm.pdf" },
    { tr: "Alberta MSA 2025 toptan piyasa raporu", en: "Alberta MSA 2025 wholesale market report", url: "https://www.albertamsa.ca/assets/Documents/Wholesale-Market-Report-Q4-2025.pdf" }
  ];

  var PRESETS = {
    micro: { tech: "micro", modules: 4, deploy: "land" },
    pilot: { tech: "ipwr", modules: 1, deploy: "land" },
    dengeli: { tech: "ipwr", modules: 6, deploy: "land" },
    bwr: { tech: "bwr", modules: 1, deploy: "land" },
    kampus: { tech: "bwr", modules: 4, deploy: "land" },
    isi: { tech: "htgr", modules: 4, deploy: "land", heat: 25 },
    yuzer: { tech: "ipwr", modules: 2, deploy: "marine" }
  };

  var state = {
    tech: "ipwr", modules: 6, mwe: 77, cf: 95, life: 60, cycle: 18, outage: 10, build: 48,
    deploy: "land", cool: "wet", heat: 0, price: 66, heatPrice: 35, overnight: 5500,
    kind: "foak", wacc: 7, site: "TR", preset: "dengeli"
  };
  var week = 0, playTimer = null, planZoom = 1, lastLayout = null, lastSim = null;

  function t(k) { return (window.SMR_i18n && window.SMR_i18n.t(k)) || k; }
  function lang() { return (window.SMR_i18n && window.SMR_i18n.getLocale()) || "tr"; }
  function el(id) { return document.getElementById(id); }
  function fmt(n, d) {
    return Number(n).toLocaleString(lang() === "en" ? "en-US" : "tr-TR", { maximumFractionDigits: d == null ? 0 : d, minimumFractionDigits: d == null ? 0 : d });
  }
  function money(n) { return "$" + fmt(n, 0); }

  function applyTechDefaults(id, keepCustom) {
    var tech = TECH[id] || TECH.ipwr;
    state.tech = tech.id;
    if (!keepCustom) {
      state.mwe = tech.mwe;
      state.cf = tech.cf;
      state.cycle = tech.cycle;
      state.outage = tech.outage;
      state.life = tech.life;
      state.overnight = state.kind === "noak" ? Math.round(tech.overnight * tech.noak) : tech.overnight;
      if (state.heat > tech.heatMax) state.heat = tech.heatMax;
    }
  }

  function readDom() {
    state.modules = +el("modules").value;
    state.mwe = +el("mwe").value;
    state.cf = +el("cf").value;
    state.life = +el("life").value;
    state.cycle = +el("cycle").value;
    state.outage = +el("outage").value;
    state.build = +el("build").value;
    state.heat = +el("heat").value;
    state.price = +el("price").value;
    state.heatPrice = +el("heatPrice").value;
    state.overnight = +el("overnight").value;
    state.wacc = +el("wacc").value;
    state.site = el("siteCountry").value || "TR";
  }

  function writeDom() {
    el("modules").value = state.modules;
    el("mwe").value = state.mwe;
    el("cf").value = state.cf;
    el("life").value = state.life;
    el("cycle").value = state.cycle;
    el("outage").value = state.outage;
    el("build").value = state.build;
    el("heat").value = state.heat;
    el("price").value = state.price;
    el("heatPrice").value = state.heatPrice;
    el("overnight").value = state.overnight;
    el("wacc").value = state.wacc;
    el("siteCountry").value = state.site;
    el("v-modules").textContent = fmt(state.modules);
    el("v-mwe").textContent = fmt(state.mwe) + " MWe";
    el("v-cf").textContent = "%" + fmt(state.cf);
    el("v-life").textContent = fmt(state.life) + (lang() === "en" ? " yr" : " yıl");
    el("v-cycle").textContent = fmt(state.cycle) + (lang() === "en" ? " mo" : " ay");
    el("v-outage").textContent = fmt(state.outage) + (lang() === "en" ? " d" : " gün");
    el("v-build").textContent = fmt(state.build) + (lang() === "en" ? " mo" : " ay");
    el("v-heat").textContent = "%" + fmt(state.heat);
    el("v-price").textContent = "$" + fmt(state.price) + "/MWh";
    el("v-heatPrice").textContent = "$" + fmt(state.heatPrice) + "/MWh";
    el("v-overnight").textContent = "$" + fmt(state.overnight) + "/kWe";
    el("v-wacc").textContent = "%" + fmt(state.wacc, 1);
    document.querySelectorAll("#techGrid button").forEach(function (b) {
      b.classList.toggle("on", b.getAttribute("data-tech") === state.tech);
    });
    document.querySelectorAll("#deploySeg button").forEach(function (b) {
      b.classList.toggle("on", b.getAttribute("data-deploy") === state.deploy);
    });
    document.querySelectorAll("#coolSeg button").forEach(function (b) {
      b.classList.toggle("on", b.getAttribute("data-cool") === state.cool);
    });
    document.querySelectorAll("#kindSeg button").forEach(function (b) {
      b.classList.toggle("on", b.getAttribute("data-kind") === state.kind);
    });
    document.querySelectorAll("#presets button").forEach(function (b) {
      b.classList.toggle("active", b.getAttribute("data-key") === state.preset);
    });
  }

  function simulate(s) {
    var tech = TECH[s.tech] || TECH.ipwr;
    var net = s.modules * s.mwe;
    var heatShare = Math.min(s.heat, tech.heatMax) / 100;
    var elecShare = 1 - heatShare * 0.35;
    var mwh = net * 8760 * (s.cf / 100) * elecShare;
    var heatMwh = (s.modules * tech.mwt) * 8760 * (s.cf / 100) * heatShare;
    var revenue = mwh * s.price + heatMwh * s.heatPrice;
    var overnight = s.overnight * (s.deploy === "marine" ? 1.18 : 1) * (s.cool === "dry" ? 1.06 : 1) * (s.kind === "foak" ? 1.12 : 1);
    var capex = net * 1000 * overnight;
    var opex = net * 1000 * (s.tech === "micro" ? 95 : 62) + mwh * 8;
    var fuel = mwh * (s.tech === "htgr" || s.tech === "msr" ? 9 : 7);
    var decom = capex * 0.08;
    var n = s.life;
    var r = s.wacc / 100;
    var crf = r === 0 ? 1 / n : (r * Math.pow(1 + r, n)) / (Math.pow(1 + r, n) - 1);
    var lcoe = mwh > 0 ? (capex * crf + opex + fuel + decom * crf) / mwh : 0;
    var cash = revenue - opex - fuel;
    var payback = cash > 0 ? capex / cash : 99;
    var staff = Math.round(tech.staff * Math.pow(s.modules, 0.72) + (s.deploy === "marine" ? 12 : 18) + (s.tech === "micro" ? 0 : 24));
    var island = tech.island;
    var siteM2 = Math.round((island * island * Math.max(1, s.modules * 0.55) + 18000 + s.modules * 2200) * (s.deploy === "marine" ? 0.55 : 1) * (s.cool === "dry" ? 1.12 : 1));
    return {
      tech: tech, net: net, mwh: mwh, heatMwh: heatMwh, revenue: revenue, capex: capex,
      opex: opex, fuel: fuel, lcoe: lcoe, payback: payback, staff: staff, siteM2: siteM2,
      cash: cash, overnight: overnight, heatShare: heatShare
    };
  }

  function layoutSite(s, m) {
    var tech = m.tech;
    var rooms = [];
    function add(id, name, x, y, w, d, fill, h3, zone) {
      rooms.push({ id: id, name: name, x: x, y: y, w: w, d: d, fill: fill, h3: h3 || 8, zone: zone, kind: id.replace(/\d+$/, "") });
    }
    var L = lang() === "en";
    var modW = s.tech === "micro" ? 14 : 22;
    var modD = s.tech === "micro" ? 12 : 20;
    var cols = Math.min(4, s.modules);
    var rows = Math.ceil(s.modules / cols);
    var niW = 16 + cols * (modW + 6);
    var niD = 18 + rows * (modD + 6);
    add("sec", L ? "Security" : "Güvenlik", 0, 0, 28, 16, "#8a7a4a", 6, "oca");
    add("admin", L ? "Admin / training" : "İdare / eğitim", 32, 0, 36, 16, "#c9b56a", 7, "oca");
    add("wh", L ? "Warehouse" : "Depo", 72, 0, 28, 16, "#7a846c", 7, "oca");
    var i, c, r;
    for (i = 0; i < s.modules; i++) {
      c = i % cols;
      r = Math.floor(i / cols);
      add("rx" + i, (L ? "Module " : "Modül ") + (i + 1), 8 + c * (modW + 6), 28 + r * (modD + 6), modW, modD, "#3d8fd1", s.tech === "micro" ? 7 : 16, "ni");
    }
    add("cr", L ? "Control" : "Kontrol", niW + 4, 28, 24, 18, "#5b8aa8", 10, "ni");
    add("fuel", L ? "Fuel / SFP" : "Yakıt / havuz", niW + 4, 50, 24, 22, "#8b6bb0", 12, "ni");
    add("rw", L ? "Radwaste" : "Radyoaktif atık", niW + 4, 76, 24, 16, "#6a7a68", 8, "ni");
    add("tb", L ? "Turbine" : "Türbin", 8, 28 + niD, Math.max(36, niW - 8), 22, "#3d9a72", 12, "ci");
    add("el", L ? "Electrical" : "Elektrik", 8 + Math.max(36, niW - 8) + 4, 28 + niD, 22, 22, "#c17a48", 8, "ci");
    var coolY = 28 + niD + 28;
    add("cool", s.cool === "dry" ? (L ? "Dry coolers" : "Kuru soğutucu") : (L ? "Cooling towers" : "Soğutma kuleleri"), 8, coolY, 48, 20, "#4a90a4", 10, "site");
    add("swyd", L ? "Switchyard" : "Şalt sahası", 62, coolY, 40, 20, "#d4c49a", 6, "site");
    add("isfsi", "ISFSI", 108, coolY, 28, 20, "#8a6a4a", 5, "site");
    var maxX = 0, maxY = 0;
    rooms.forEach(function (rm) {
      maxX = Math.max(maxX, rm.x + rm.w);
      maxY = Math.max(maxY, rm.y + rm.d);
    });
    return { rooms: rooms, w: maxX + 10, h: maxY + 10, pa: { x: 4, y: 24, w: niW + 32, d: niD + 56 }, tech: s.tech, deploy: s.deploy, cool: s.cool };
  }

  function renderPlan(layout) {
    var scale = 4.2 * planZoom;
    var W = Math.round(layout.w * scale + 40);
    var H = Math.round(layout.h * scale + 40);
    var svg = '<svg xmlns="http://www.w3.org/2000/svg" width="' + W + '" height="' + H + '" viewBox="0 0 ' + W + " " + H + '">';
    svg += '<rect width="' + W + '" height="' + H + '" fill="#efeae0"/>';
    svg += '<rect x="' + (20 + layout.pa.x * scale) + '" y="' + (20 + layout.pa.y * scale) + '" width="' + (layout.pa.w * scale) + '" height="' + (layout.pa.d * scale) + '" fill="none" stroke="#8a3a42" stroke-width="2" stroke-dasharray="6 4"/>';
    layout.rooms.forEach(function (r) {
      var x = 20 + r.x * scale, y = 20 + r.y * scale, w = r.w * scale, h = r.d * scale;
      svg += '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" fill="' + r.fill + '" fill-opacity="0.82" stroke="#2a2620" stroke-width="1"/>';
      if (w > 36 && h > 16) {
        svg += '<text x="' + (x + 4) + '" y="' + (y + 13) + '" font-size="10" fill="#1c1914" font-family="Segoe UI, Arial">' + r.name + "</text>";
      }
    });
    svg += "</svg>";
    el("plan").innerHTML = svg;
    var L = lang() === "en";
    el("planLegend").innerHTML = [
      ["#3d8fd1", L ? "Reactor modules" : "Reaktör modülleri"],
      ["#5b8aa8", L ? "Control / nuclear island" : "Kontrol / nükleer ada"],
      ["#3d9a72", L ? "Turbine island" : "Türbin adası"],
      ["#8b6bb0", L ? "Fuel building" : "Yakıt binası"],
      ["#4a90a4", L ? "Cooling" : "Soğutma"],
      ["#d4c49a", L ? "Switchyard" : "Şalt"],
      ["#8a3a42", L ? "Protected area fence" : "Korunan alan çiti"]
    ].map(function (x) { return "<span><i style=\"background:" + x[0] + "\"></i>" + x[1] + "</span>"; }).join("");
  }

  function moduleOutageWeek(mod, s) {
    var cycleW = Math.max(8, Math.round(s.cycle * 52 / 12));
    var start = (mod * Math.round(cycleW / Math.max(1, s.modules))) % 52;
    var len = Math.max(1, Math.round(s.outage / 7));
    return { start: start, len: len };
  }

  function renderCalendar(s) {
    var html = "";
    var L = lang() === "en";
    for (var m = 0; m < s.modules; m++) {
      html += '<div class="lab">' + (L ? "Module " : "Modül ") + (m + 1) + "</div>";
      var o = moduleOutageWeek(m, s);
      for (var w = 0; w < 52; w++) {
        var out = false;
        for (var k = 0; k < o.len; k++) if ((o.start + k) % 52 === w) out = true;
        html += '<div class="wk ' + (out ? "out" : "on") + (w === week ? " now" : "") + '" title="' + t("week") + " " + (w + 1) + '"></div>';
      }
    }
    el("calendar").innerHTML = html;
    el("weekLabel").textContent = t("week") + " " + (week + 1);
  }

  function renderFlow(s, m) {
    var L = lang() === "en";
    var steps = [
      [L ? "Modules" : "Modüller", fmt(s.modules) + " × " + fmt(s.mwe) + " MWe"],
      [L ? "Heat" : "Isı", fmt(s.modules * m.tech.mwt) + " MWt"],
      [s.cool === "dry" ? (L ? "Dry cooling" : "Kuru soğutma") : (L ? "Wet towers" : "Islak kule"), s.deploy === "marine" ? (L ? "Marine" : "Yüzer") : (L ? "Land" : "Kara")],
      [L ? "Turbine" : "Türbin", fmt(m.net * (1 - m.heatShare * 0.35), 0) + " MWe"],
      [L ? "Grid" : "Şebeke", fmt(m.mwh / 1000, 0) + " GWh/y"],
      [L ? "Heat offtake" : "Isı satışı", "%" + fmt(s.heat)]
    ];
    el("flow").innerHTML = steps.map(function (st, i) {
      return (i ? '<span class="arr">→</span>' : "") + '<div class="step"><b>' + st[0] + "</b><span>" + st[1] + "</span></div>";
    }).join("");
  }

  function renderRegs(s, m) {
    var c = COUNTRIES[s.site] || COUNTRIES.TR;
    var L = lang() === "en";
    el("regsHint").textContent = L ? c.authEn : c.authTr;
    var rows = [
      [L ? "Authority" : "Otorite", L ? c.authEn : c.authTr],
      [L ? "Technology" : "Teknoloji", (L ? m.tech.en : m.tech.tr) + " · " + (L ? m.tech.noteEn : m.tech.noteTr)],
      [L ? "Planning unit" : "Planlama ünitesi", s.site === "TR"
        ? (L ? "Same-function, same-design modules are counted as one unit under the October 2026 regulation." : "Ekim 2026 yönetmeliği, aynı işlev ve tasarımdaki modülleri tek ünite sayar.")
        : (L ? "Module count and shared systems are planning inputs for the selected site." : "Modül sayısı ve ortak sistemler seçilen saha için planlama girdisidir.")],
      [L ? "Site envelope" : "Saha zarfı", fmt(m.siteM2) + " m² · " + (s.deploy === "marine" ? (L ? "floating / barge" : "yüzer / mavna") : (L ? "land" : "kara"))],
      [L ? "Wholesale reference" : "Toptan referans", L ? c.priceNoteEn : c.priceNoteTr],
      [L ? "Model limit" : "Model sınırı", t("disclaimer")]
    ];
    el("regs").innerHTML = rows.map(function (r) {
      return '<div class="reg"><b>' + r[0] + "</b><p>" + r[1] + "</p></div>";
    }).join("");
  }

  function renderSide(s, m) {
    var L = lang() === "en";
    var alerts = [];
    if (m.lcoe > s.price) alerts.push({ c: "bad", m: L ? "LCOE is above the selected power price." : "LCOE, seçilen elektrik fiyatının üzerindedir." });
    else alerts.push({ c: "ok", m: L ? "LCOE is at or below the selected power price." : "LCOE, seçilen elektrik fiyatının altındadır veya eşittir." });
    if (s.heat > m.tech.heatMax) alerts.push({ c: "", m: L ? "Heat offtake is capped at the family maximum." : "Isı satışı aile üst sınırına çekilir." });
    if (s.deploy === "marine" && s.tech === "micro") alerts.push({ c: "", m: L ? "Marine micro deployment needs a harbour or barge envelope in the site file." : "Yüzer mikro konuşlanma, saha dosyasında liman veya mavna zarfı ister." });
    if (s.modules > 1 && s.tech !== "ipwr" && s.tech !== "micro") alerts.push({ c: "", m: L ? "Shared control and fuel buildings are assumed for the multi-module site." : "Çok modüllü sahada ortak kontrol ve yakıt binası varsayılır." });
    if (s.kind === "foak") alerts.push({ c: "", m: L ? "FOAK basis includes a first-unit premium on overnight cost." : "FOAK bazı, overnight maliyete ilk ünite primi ekler." });
    el("alerts").innerHTML = alerts.map(function (a) { return '<div class="alert ' + a.c + '">' + a.m + "</div>"; }).join("");
    el("econ").innerHTML = [
      [L ? "Revenue" : "Gelir", money(m.revenue)],
      ["CAPEX", money(m.capex)],
      ["OPEX", money(m.opex)],
      [L ? "Fuel" : "Yakıt", money(m.fuel)],
      ["LCOE", "$" + fmt(m.lcoe, 1) + "/MWh"],
      [L ? "Payback" : "Geri ödeme", fmt(m.payback, 1) + " " + t("year")]
    ].map(function (r) { return '<div class="row"><span>' + r[0] + "</span><b>" + r[1] + "</b></div>"; }).join("");
    el("ops").innerHTML = [
      [L ? "Net power" : "Net güç", fmt(m.net) + " MWe"],
      [L ? "Capacity factor" : "Kapasite faktörü", "%" + fmt(s.cf)],
      [L ? "Staff" : "Kadro", fmt(m.staff) + " FTE"],
      [L ? "Outage" : "Duruş", fmt(s.outage) + (L ? " days" : " gün")],
      [L ? "Construction" : "İnşaat", fmt(s.build) + (L ? " months" : " ay")],
      [L ? "Design life" : "Tasarım ömrü", fmt(s.life) + " " + t("year")]
    ].map(function (r) { return '<div class="row"><span>' + r[0] + "</span><b>" + r[1] + "</b></div>"; }).join("");
  }

  function renderKpis(s, m) {
    var L = lang() === "en";
    el("kpis").innerHTML = [
      [t("kpi.power"), fmt(m.net) + " MWe", fmt(s.modules) + " × " + fmt(s.mwe) + " MWe"],
      [t("kpi.energy"), fmt(m.mwh / 1000, 0) + " GWh", "%" + fmt(s.cf) + " CF"],
      [t("kpi.capex"), money(m.capex / 1e6) + " m", "$" + fmt(m.overnight) + "/kWe"],
      [t("kpi.lcoe"), "$" + fmt(m.lcoe, 1), "/MWh"],
      [t("kpi.staff"), fmt(m.staff), "FTE"],
      [t("kpi.site"), fmt(m.siteM2 / 10000, 1) + " ha", fmt(m.siteM2) + " m²"],
      [t("kpi.payback"), fmt(m.payback, 1), t("year")]
    ].map(function (k) {
      return '<div class="kpi"><span>' + k[0] + "</span><strong>" + k[1] + "</strong><small>" + k[2] + "</small></div>";
    }).join("");
    el("capacityHint").textContent = (L ? "Plant net " : "Santral net ") + fmt(m.net) + " MWe · " + (L ? m.tech.en : m.tech.tr);
    el("techChip").textContent = L ? m.tech.en : m.tech.tr;
    el("deployChip").textContent = s.deploy === "marine" ? t("deploy.marine") : t("deploy.land");
    el("siteChip").textContent = L ? COUNTRIES[s.site].en : COUNTRIES[s.site].tr;
  }

  function tableHtml(headers, rows) {
    return '<table class="plan-table"><thead><tr>' + headers.map(function (h) { return "<th>" + h + "</th>"; }).join("") +
      "</tr></thead><tbody>" + rows.map(function (r) {
        return '<tr class="' + (r.on ? "on" : "") + '">' + r.cells.map(function (c) { return "<td>" + c + "</td>"; }).join("") + "</tr>";
      }).join("") + "</tbody></table>";
  }

  function renderBrief(s, m) {
    var L = lang() === "en";
    var c = COUNTRIES[s.site] || COUNTRIES.TR;
    var heatBand = (s.tech === "htgr" || s.tech === "msr")
      ? (L ? "Process heat / hydrogen band" : "Proses ısısı / hidrojen bandı")
      : (s.tech === "sfr" || s.tech === "lfr")
        ? (L ? "Medium-temperature cogeneration" : "Orta sıcaklık kojenerasyon")
        : (L ? "District heat / desalination band" : "Bölgesel ısı / tuzdan arındırma bandı");
    el("briefCards").innerHTML = [
      [t("brief.family"), L ? m.tech.en : m.tech.tr, fmt(s.mwe) + " MWe · " + fmt(s.life) + " " + t("year")],
      [t("brief.cost"), "$5.500–10.000/kWe", L ? "300 MWe class, 43–71 months" : "300 MWe sınıfı, 43–71 ay"],
      [t("brief.price"), "$" + fmt(c.price) + "/MWh", L ? c.priceNoteEn : c.priceNoteTr],
      [t("brief.heat"), heatBand, s.deploy === "marine" ? (L ? "Marine / floating envelope" : "Yüzer / mavna zarfı") : (L ? "Land site envelope" : "Kara saha zarfı")]
    ].map(function (k) {
      return '<div class="brief-card"><span>' + k[0] + "</span><strong>" + k[1] + "</strong><small>" + k[2] + "</small></div>";
    }).join("");
  }

  function renderCatalogue(s) {
    var L = lang() === "en";
    el("catalogueTable").innerHTML = tableHtml(
      [t("col.family"), t("col.design"), "MWe", "MWt", t("col.life"), t("col.cycle"), t("col.foot")],
      CATALOGUE.map(function (row) {
        var tech = TECH[row.id];
        return {
          on: row.id === s.tech,
          cells: [L ? tech.en : tech.tr, row.design, row.mwe, row.mwt, row.life, L ? (row.cycleEn || row.cycle) : (row.cycleTr || row.cycle), L ? row.footEn : row.footTr]
        };
      })
    );
  }

  function renderEconRef() {
    var L = lang() === "en";
    el("econRefTable").innerHTML = tableHtml(
      [t("col.case"), t("col.overnight"), t("col.build"), t("col.cf")],
      [
        { cells: [L ? "Advanced" : "İleri", "$5.500/kWe", L ? "43 months" : "43 ay", "%93"] },
        { cells: [L ? "Moderate" : "Orta", "$7.750/kWe", L ? "55 months" : "55 ay", "%93"] },
        { cells: [L ? "Conservative" : "Muhafazakâr", "$10.000/kWe", L ? "71 months" : "71 ay", "%93"] }
      ]
    );
  }

  function renderMarket(s) {
    var L = lang() === "en";
    el("marketTable").innerHTML = tableHtml(
      [t("col.country"), t("col.auth"), t("col.wholesale"), t("col.note")],
      Object.keys(COUNTRIES).map(function (id) {
        var c = COUNTRIES[id];
        return {
          on: id === s.site,
          cells: [L ? c.en : c.tr, (L ? c.authEn : c.authTr).split(".")[0], "$" + fmt(c.price) + "/MWh", L ? c.priceNoteEn : c.priceNoteTr]
        };
      })
    );
  }

  function renderUses(s) {
    var L = lang() === "en";
    var cards = [
      [t("use.heat"), L ? "280–325°C / 750–950°C" : "280–325°C / 750–950°C",
        L ? "IAEA places light-water SMRs in the 280–325°C working band for district heat and desalination. Helium HTGRs sit at 750–950°C for process heat and hydrogen."
          : "IAEA, hafif sulu SMR’leri bölgesel ısı ve tuzdan arındırma için 280–325°C çalışma bandına koyar. Helyum HTGR’ler proses ısısı ve hidrojen için 750–950°C bandındadır."],
      [t("use.marine"), "2 × 35 MWe",
        L ? "Akademik Lomonosov uses two KLT-40S units and has supplied heat and power at Pevek since May 2020. Floating layouts in this model use a reduced land envelope."
          : "Akademik Lomonosov iki KLT-40S ünitesi kullanır ve Mayıs 2020’den beri Pevek’te ısı ve elektrik verir. Bu modelde yüzer yerleşim daha küçük kara zarfı kullanır."],
      [t("use.micro"), L ? "up to ~10 MWe" : "yaklaşık 10 MWe’ye kadar",
        L ? "IAEA treats microreactors as an SMR subset, typically up to 10 MWe and 1–30 MWth. Public Project Pele figures are about 1.5 MWe in four 20-ft containers."
          : "IAEA mikroreaktörü SMR alt kümesi sayar; tipik çıkış 10 MWe ve 1–30 MWt’dir. Kamuya açık Project Pele değeri yaklaşık 1,5 MWe ve dört 20 ft konteynerdir."],
      [t("use.site"), L ? "Staff and cooling" : "Kadro ve soğutma",
        L ? "BWRX-300 public figures separate a 9,800 m² power block from a wider site. Wet cooling needs water; dry cooling cuts water use and adds fan load. Staffing is a planning estimate, not a licence roster."
          : "BWRX-300 kamu değerleri 9.800 m² güç bloğunu daha geniş sahadan ayırır. Islak soğutma su ister; kuru soğutma suyu azaltır ve fan yükü ekler. Kadro planlama tahminidir."]
    ];
    el("useCards").innerHTML = cards.map(function (k) {
      return '<div class="use-card"><span>' + k[0] + "</span><strong>" + k[1] + "</strong><p>" + k[2] + "</p></div>";
    }).join("");
  }

  function renderSources() {
    var L = lang() === "en";
    el("sourceList").innerHTML = SOURCES.map(function (src) {
      return '<li><a href="' + src.url + '" target="_blank" rel="noopener noreferrer">' + (L ? src.en : src.tr) + "</a></li>";
    }).join("");
  }

  function render() {
    writeDom();
    var m = simulate(state);
    lastSim = m;
    lastLayout = layoutSite(state, m);
    renderKpis(state, m);
    renderBrief(state, m);
    renderPlan(lastLayout);
    renderCalendar(state);
    renderFlow(state, m);
    renderRegs(state, m);
    renderCatalogue(state);
    renderEconRef();
    renderMarket(state);
    renderUses(state);
    renderSources();
    renderSide(state, m);
  }

  function fillStatic() {
    var L = lang() === "en";
    el("presets").innerHTML = [
      ["micro", L ? "Micro site" : "Mikro saha", L ? "4 × 5 MWe" : "4 × 5 MWe"],
      ["pilot", L ? "Pilot" : "Pilot", L ? "1 × integral PWR" : "1 × integral PWR"],
      ["dengeli", L ? "Balanced" : "Dengeli", L ? "6 × 77 MWe" : "6 × 77 MWe"],
      ["bwr", "BWRX-class", L ? "1 × 300 MWe" : "1 × 300 MWe"],
      ["kampus", L ? "Campus" : "Kampüs", L ? "4 × 300 MWe" : "4 × 300 MWe"],
      ["isi", L ? "Heat + power" : "Isı + elektrik", "HTGR"],
      ["yuzer", L ? "Marine" : "Yüzer", L ? "2 modules" : "2 modül"]
    ].map(function (p) {
      return '<button type="button" data-key="' + p[0] + '"><span>' + p[1] + "</span><small>" + p[2] + "</small></button>";
    }).join("");
    el("techGrid").innerHTML = Object.keys(TECH).map(function (id) {
      var tech = TECH[id];
      return '<button type="button" data-tech="' + id + '"><span>' + (L ? tech.en : tech.tr) + "</span><small>" + tech.mwe + " MWe</small></button>";
    }).join("");
    el("siteCountry").innerHTML = Object.keys(COUNTRIES).map(function (id) {
      return '<option value="' + id + '">' + (L ? COUNTRIES[id].en : COUNTRIES[id].tr) + "</option>";
    }).join("");
    el("siteCountry").value = state.site;
  }

  function applyPreset(key) {
    var p = PRESETS[key] || PRESETS.dengeli;
    state.preset = key;
    state.deploy = p.deploy || "land";
    state.modules = p.modules;
    state.heat = p.heat || 0;
    applyTechDefaults(p.tech, false);
    writeDom();
    render();
  }

  function exportJson() {
    var blob = new Blob([JSON.stringify({ state: state, result: lastSim, layout: lastLayout }, null, 2)], { type: "application/json" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = lang() === "en" ? "smr-scenario.json" : "smr-senaryo.json";
    a.click();
  }

  function exportPdf() {
    var m = lastSim, s = state, L = lang() === "en";
    var c = COUNTRIES[s.site];
    var w = window.open("", "_blank");
    var rows = [
      [L ? "Technology" : "Teknoloji", L ? m.tech.en : m.tech.tr],
      [L ? "Modules" : "Modül", String(s.modules)],
      [L ? "Net power" : "Net güç", fmt(m.net) + " MWe"],
      [L ? "Annual output" : "Yıllık üretim", fmt(m.mwh / 1000, 1) + " GWh"],
      ["CAPEX", money(m.capex)],
      ["LCOE", "$" + fmt(m.lcoe, 1) + "/MWh"],
      [L ? "Payback" : "Geri ödeme", fmt(m.payback, 1) + " " + t("year")],
      [L ? "Staff" : "Kadro", fmt(m.staff) + " FTE"],
      [L ? "Site" : "Saha", (L ? c.en : c.tr) + " · " + fmt(m.siteM2) + " m²"]
    ];
    w.document.write("<!DOCTYPE html><html><head><meta charset='utf-8'><title>" + t("btn.pdf") + "</title>");
    w.document.write("<style>body{font:14px/1.45 Segoe UI,Arial;color:#1c1914;margin:28px} h1{font-size:22px} h2{font-size:15px;margin-top:22px;break-after:avoid} table{border-collapse:collapse;width:100%} td{border-bottom:1px solid #ddd;padding:6px 0} .keep{break-inside:avoid} p{margin:8px 0}</style></head><body>");
    w.document.write("<h1>" + t("brand.title") + "</h1><p>" + t("disclaimer") + "</p>");
    w.document.write("<div class='keep'><h2>" + (L ? "Scenario" : "Senaryo") + "</h2><table>");
    rows.forEach(function (r) { w.document.write("<tr><td>" + r[0] + "</td><td>" + r[1] + "</td></tr>"); });
    w.document.write("</table></div>");
    w.document.write("<div class='keep'><h2>" + t("panel.regs") + "</h2><p>" + (L ? c.authEn : c.authTr) + "</p></div>");
    w.document.write("<div class='keep'><h2>" + t("panel.layout") + "</h2>" + el("plan").innerHTML + "</div>");
    w.document.write("</body></html>");
    w.document.close();
    w.focus();
    setTimeout(function () { w.print(); }, 250);
  }

  function bind() {
    fillStatic();
    document.querySelectorAll(".side-tabs button").forEach(function (b) {
      b.addEventListener("click", function () {
        document.querySelectorAll(".side-tabs button").forEach(function (x) { x.classList.toggle("on", x === b); });
        document.querySelectorAll("[data-panel]").forEach(function (p) {
          p.hidden = p.getAttribute("data-panel") !== b.getAttribute("data-tab");
        });
      });
    });
    el("presets").addEventListener("click", function (e) {
      var b = e.target.closest("[data-key]");
      if (b) applyPreset(b.getAttribute("data-key"));
    });
    el("techGrid").addEventListener("click", function (e) {
      var b = e.target.closest("[data-tech]");
      if (!b) return;
      state.preset = "custom";
      applyTechDefaults(b.getAttribute("data-tech"), false);
      render();
    });
    el("deploySeg").addEventListener("click", function (e) {
      var b = e.target.closest("[data-deploy]");
      if (!b) return;
      state.deploy = b.getAttribute("data-deploy");
      state.preset = "custom";
      render();
    });
    el("coolSeg").addEventListener("click", function (e) {
      var b = e.target.closest("[data-cool]");
      if (!b) return;
      state.cool = b.getAttribute("data-cool");
      state.preset = "custom";
      render();
    });
    el("kindSeg").addEventListener("click", function (e) {
      var b = e.target.closest("[data-kind]");
      if (!b) return;
      state.kind = b.getAttribute("data-kind");
      var tech = TECH[state.tech] || TECH.ipwr;
      state.overnight = state.kind === "noak" ? Math.round(tech.overnight * tech.noak) : tech.overnight;
      state.preset = "custom";
      render();
    });
    document.querySelectorAll("input, select").forEach(function (n) {
      n.addEventListener("input", function () {
        var prevSite = state.site;
        state.preset = "custom";
        readDom();
        if (n.id === "siteCountry" && state.site !== prevSite) {
          state.price = (COUNTRIES[state.site] || COUNTRIES.TR).price;
        }
        render();
      });
    });
    var currentView = document.documentElement.getAttribute("data-view") === "phone" ? "phone" : "desktop";
    document.querySelectorAll("[data-view]").forEach(function (b) {
      b.classList.toggle("on", b.getAttribute("data-view") === currentView);
      b.addEventListener("click", function () {
        var v = b.getAttribute("data-view");
        document.documentElement.setAttribute("data-view", v);
        document.documentElement.classList.remove("view-phone", "view-desktop");
        document.documentElement.classList.add(v === "phone" ? "view-phone" : "view-desktop");
        document.querySelectorAll("[data-view]").forEach(function (x) { x.classList.toggle("on", x === b); });
        try { localStorage.setItem("smr-view", v); } catch (e) {}
      });
    });
    el("planZoomIn").onclick = function () { planZoom = Math.min(2.2, planZoom + 0.15); renderPlan(lastLayout); };
    el("planZoomOut").onclick = function () { planZoom = Math.max(0.5, planZoom - 0.15); renderPlan(lastLayout); };
    el("planZoomFit").onclick = function () { planZoom = 1; renderPlan(lastLayout); };
    el("playBtn").onclick = function () {
      if (playTimer) { clearInterval(playTimer); playTimer = null; el("playBtn").textContent = t("btn.play"); return; }
      el("playBtn").textContent = lang() === "en" ? "Stop" : "Durdur";
      playTimer = setInterval(function () {
        week = (week + 1) % 52;
        renderCalendar(state);
      }, 180);
    };
    el("exportBtn").onclick = exportJson;
    el("pdfBtn").onclick = exportPdf;
    el("twinBtn").onclick = function () {
      var m = lastSim;
      var outMods = [];
      for (var i = 0; i < state.modules; i++) {
        var o = moduleOutageWeek(i, state);
        for (var k = 0; k < o.len; k++) if ((o.start + k) % 52 === week) outMods.push(i);
      }
      window.SMR_twin.open(lastLayout, (lang() === "en" ? m.tech.en : m.tech.tr) + " · " + fmt(m.net) + " MWe", {
        tech: state.tech, deploy: state.deploy, cool: state.cool, week: week, outMods: outMods
      });
    };
    el("twinClose").onclick = function () { window.SMR_twin.close(); };
    window.addEventListener("smr-locale", function () {
      fillStatic();
      if (window.SMR_i18n) window.SMR_i18n.applyDom();
      render();
    });
    applyPreset("dengeli");
  }

  document.addEventListener("DOMContentLoaded", bind);
})();

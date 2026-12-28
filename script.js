/* MedEdfill - data, logic and app in one file. Built by scripts/build_site.py; edit src/ instead. */

/* Pure matching logic (no DOM) so it can be unit-tested with Node. */
(function (root) {
  "use strict";

  var CATEGORIES = [
    { id: "OPEN", label: "General (Open)" },
    { id: "EW", label: "EWS" },
    { id: "SE", label: "SEBC" },
    { id: "SC", label: "SC" },
    { id: "ST", label: "ST" }
  ];
  var QUOTA_LABELS = {
    GQ: "GQ – Government quota",
    MQ: "MQ – Management quota",
    NQ: "NQ – NRI quota",
    LQ: "LQ",
    AQ: "AQ"
  };
  var CLOSE_MARGIN = 20; // marks below last closing score still shown as "close"

  /** Latest-first list of {year, cell, category, fellBack} for one college/quota/category.
   *  If the category was published in no year, falls back to OPEN and says so. */
  function history(college, quota, cat) {
    var byYear = college.quotas[quota];
    if (!byYear) return [];
    var years = Object.keys(byYear).sort().reverse();
    var hasCat = years.some(function (y) { return byYear[y][cat] && byYear[y][cat].score != null; });
    var use = hasCat ? cat : "OPEN";
    return years.map(function (y) {
      var cell = byYear[y][use];
      return cell && cell.score != null ? { year: y, cell: cell, category: use, fellBack: use !== cat } : null;
    }).filter(Boolean);
  }

  /** Compare a NEET score with the most recent published closing score. */
  function evaluate(college, opts) {
    var hist = history(college, opts.quota, opts.category);
    if (!hist.length) return null;
    var ref = hist[0];
    var closing = ref.cell.score;
    if (closing == null) return null;
    var margin = opts.score - closing;
    var status = margin >= 0 ? "eligible" : margin >= -CLOSE_MARGIN ? "close" : "below";
    return { college: college, history: hist, ref: ref, closing: closing, margin: margin, status: status };
  }

  function search(colleges, opts) {
    var q = (opts.query || "").trim().toLowerCase();
    var out = [];
    colleges.forEach(function (c) {
      if (c.course !== opts.course) return;
      if (q && (c.name + " " + (c.city || "") + " " + c.code).toLowerCase().indexOf(q) < 0) return;
      var r = evaluate(c, opts);
      if (r) out.push(r);
    });
    var rank = { eligible: 0, close: 1, below: 2 };
    out.sort(function (a, b) {
      if (rank[a.status] !== rank[b.status]) return rank[a.status] - rank[b.status];
      // best colleges you can get first; for "close"/"below", nearest cut-off first
      return a.status === "eligible" ? b.closing - a.closing : a.closing - b.closing;
    });
    return out;
  }

  function quotasFor(colleges, course) {
    var set = {};
    colleges.forEach(function (c) {
      if (c.course === course) Object.keys(c.quotas).forEach(function (q) { set[q] = 1; });
    });
    var order = ["GQ", "LQ", "AQ", "MQ", "NQ"];
    return order.filter(function (q) { return set[q]; });
  }

  var api = { CATEGORIES: CATEGORIES, QUOTA_LABELS: QUOTA_LABELS, CLOSE_MARGIN: CLOSE_MARGIN,
              history: history, evaluate: evaluate, search: search, quotasFor: quotasFor };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.MedEdfillLogic = api;
})(typeof window !== "undefined" ? window : this);

/* Career paths and official recruitment sources. Individual vacancies change weekly, so this links to the
   official portals instead of copying listings that could go out of date. */
window.MEDEDFILL_JOBS = {
  careers: {
    MBBS: [
      { t: "Government medical officer", d: "Posts in state health services, district hospitals and community health centres, usually through the state public service commission or health department.", i: "hospital", c: "green" },
      { t: "Central government services", d: "The UPSC Combined Medical Services exam fills doctor posts in Railways, the Central Health Service and municipal bodies.", i: "shield", c: "blue" },
      { t: "Postgraduate and residency", d: "Crack NEET PG for MD, MS or DNB, then work as a resident and later as faculty in medical colleges.", i: "cap", c: "indigo" },
      { t: "Armed forces medical services", d: "Commissioned officer roles in the Army, Navy and Air Force medical services. Check the official notice for eligibility.", i: "star", c: "orange" },
      { t: "Private hospitals and clinics", d: "Work as a consultant or hospitalist, or build your own practice.", i: "clinic", c: "teal" },
      { t: "Research and public health", d: "Research projects at ICMR and universities, or an MPH for public-health programmes.", i: "flask", c: "pink" }
    ],
    BDS: [
      { t: "Government dental surgeon", d: "Posts in state health departments, civil hospitals and government dental colleges, advertised on state recruitment portals.", i: "hospital", c: "green" },
      { t: "Specialise with MDS", d: "NEET MDS leads to specialities such as orthodontics, oral surgery and periodontics.", i: "cap", c: "indigo" },
      { t: "Teach at a dental college", d: "Faculty posts usually need an MDS. Rules follow the Dental Council norms.", i: "tooth", c: "blue" },
      { t: "Armed forces dental corps", d: "The Army Dental Corps commissions dental surgeons. Check the official notice for eligibility.", i: "star", c: "orange" },
      { t: "Private practice and dental chains", d: "Join a dental chain or open your own clinic.", i: "clinic", c: "teal" },
      { t: "Research and public health", d: "Dental public health and research roles in institutes and universities.", i: "flask", c: "pink" }
    ],
    BAMS: [
      { t: "AYUSH medical officer", d: "State and NHM-funded posts at Ayush dispensaries and hospitals, recruited by state boards and departments.", i: "leaf", c: "green" },
      { t: "Teach with MD/MS Ayurveda", d: "Qualify AIAPGET for MD or MS, then move to lecturer posts in Ayurveda colleges.", i: "cap", c: "indigo" },
      { t: "Research with CCRAS", d: "The Central Council for Research in Ayurvedic Sciences hires researchers and fellows.", i: "flask", c: "pink" },
      { t: "Wellness and Panchakarma centres", d: "Hospitals, resorts and wellness clinics hire Ayurveda physicians for therapies and consultation.", i: "leaf", c: "teal" },
      { t: "Your own clinic", d: "Many graduates run a clinic around consultation, Panchakarma and diet advice.", i: "clinic", c: "blue" },
      { t: "Pharma and product development", d: "Ayurvedic drug companies hire for formulation, quality control and clinical research.", i: "star", c: "orange" }
    ],
    BHMS: [
      { t: "Homoeopathic medical officer", d: "Posts in state Ayush departments and dispensaries, advertised by the state.", i: "leaf", c: "green" },
      { t: "Teach with MD (Homoeopathy)", d: "Qualify AIAPGET for MD (Homoeopathy), then teach in homoeopathic colleges.", i: "cap", c: "indigo" },
      { t: "Research with CCRH", d: "The Central Council for Research in Homoeopathy hires researchers and fellows.", i: "flask", c: "pink" },
      { t: "Your own clinic", d: "Build a private practice with consultation and follow-up care.", i: "clinic", c: "blue" },
      { t: "Integrative and wellness clinics", d: "Wellness and integrative clinics hire homoeopathic physicians.", i: "leaf", c: "teal" },
      { t: "Remedy and pharma companies", d: "Homoeopathic manufacturers hire for quality control and clinical research.", i: "star", c: "orange" }
    ]
  },
  register: {
    MBBS: "Finish your 1-year internship, then register with your state medical council. The NMC keeps the national register.",
    BDS: "Finish your internship, then register with your state dental council.",
    BAMS: "Finish your internship, then register with the state Ayurveda board. In Gujarat that is the Gujarat Board of Ayurvedic and Unani Systems of Medicine.",
    BHMS: "Finish your internship, then register with your state homoeopathy council."
  },
  portals: [
    { n: "Gujarat OJAS", d: "Gujarat's official portal for applying to most state government jobs.", u: "https://ojas.gujarat.gov.in", tags: ["ALL"] },
    { n: "GPSC Gujarat", d: "Class 1 and 2 posts in Gujarat, including medical officers.", u: "https://gpsc.gujarat.gov.in", tags: ["ALL"] },
    { n: "National Health Mission", d: "Contract posts for doctors in every state. Look for your state's NHM page.", u: "https://nhm.gov.in", tags: ["ALL"] },
    { n: "National Career Service", d: "Central government job portal with health filters.", u: "https://www.ncs.gov.in", tags: ["ALL"] },
    { n: "UPSC", d: "Combined Medical Services exam for central government doctor posts.", u: "https://upsc.gov.in", tags: ["MBBS"] },
    { n: "AIIMS New Delhi", d: "Senior resident and faculty notices. Other AIIMS campuses publish their own.", u: "https://aiims.edu", tags: ["MBBS", "BDS"] },
    { n: "ESIC", d: "Medical and dental posts in ESIC hospitals and dispensaries.", u: "https://www.esic.gov.in", tags: ["MBBS", "BDS"] },
    { n: "Join Indian Army", d: "Army Medical Corps and Army Dental Corps officer entries.", u: "https://joinindianarmy.nic.in", tags: ["MBBS", "BDS"] },
    { n: "ICMR", d: "Research fellowships and project posts.", u: "https://www.icmr.gov.in", tags: ["MBBS", "BDS"] },
    { n: "National Medical Commission", d: "Registration and eligibility rules for MBBS doctors.", u: "https://www.nmc.org.in", tags: ["MBBS"] },
    { n: "Dental Council of India", d: "Registration and norms for dental surgeons.", u: "https://dciindia.gov.in", tags: ["BDS"] },
    { n: "Ministry of Ayush", d: "Notices from the ministry and its councils.", u: "https://ayush.gov.in", tags: ["BAMS", "BHMS"] },
    { n: "CCRAS", d: "Research posts in Ayurvedic sciences.", u: "https://ccras.nic.in", tags: ["BAMS"] },
    { n: "CCRH", d: "Research posts in homoeopathy.", u: "https://ccrhindia.nic.in", tags: ["BHMS"] },
    { n: "NCISM", d: "Rules on teaching eligibility and registration for Ayurveda.", u: "https://ncismindia.org", tags: ["BAMS"] },
    { n: "National Commission for Homoeopathy", d: "Regulator for homoeopathy education, registration and notices.", u: "https://nch.org.in", tags: ["BHMS"] }
  ],
  higher: {
    MBBS: [
      { t: "MD / MS through NEET PG", d: "NEET PG, run by NBEMS, decides seats in MD, MS and diploma courses. Counselling runs through MCC and state authorities.", i: "cap", c: "indigo" },
      { t: "DNB", d: "Hospital-based postgraduate training under NBEMS, entered through the NEET PG process.", i: "hospital", c: "blue" },
      { t: "Super-speciality (DM / MCh)", d: "After MD or MS, apply through NEET SS for DM, MCh and DrNB courses.", i: "star", c: "orange" },
      { t: "Public health and research", d: "An MPH, fellowship or PhD opens research, policy and programme roles.", i: "flask", c: "pink" },
      { t: "Diplomas and fellowships", d: "Short clinical diplomas and fellowships in areas such as emergency medicine or diabetology.", i: "shield", c: "teal" },
      { t: "Study abroad", d: "Licensing exams differ for every country, so check the rules of the country you want before you plan.", i: "leaf", c: "green" }
    ],
    BDS: [
      { t: "MDS through NEET MDS", d: "NEET MDS, run by NBEMS, decides seats in specialities such as orthodontics, oral surgery and periodontics.", i: "tooth", c: "blue" },
      { t: "Fellowships and certificates", d: "Short courses in implants, aesthetics, endodontics and more from universities and institutes.", i: "shield", c: "teal" },
      { t: "Dental public health", d: "An MPH or public-health programme leads to government and NGO roles.", i: "hospital", c: "green" },
      { t: "PhD and research", d: "Research careers in dental materials, oral pathology and clinical trials.", i: "flask", c: "pink" },
      { t: "Teaching track", d: "An MDS is usually needed for faculty posts in dental colleges.", i: "cap", c: "indigo" },
      { t: "Study abroad", d: "Licensing exams differ for every country, so check the rules of the country you want first.", i: "star", c: "orange" }
    ],
    BAMS: [
      { t: "MD / MS Ayurveda via AIAPGET", d: "AIAPGET, run by NTA, decides seats in MD and MS Ayurveda. All India Quota counselling is through AACCC.", i: "cap", c: "indigo" },
      { t: "PG diplomas", d: "Diploma courses in Ayurveda specialities offered by universities and national institutes.", i: "leaf", c: "green" },
      { t: "PhD in Ayurveda", d: "Research degrees at universities and national institutes of Ayurveda.", i: "flask", c: "pink" },
      { t: "Panchakarma and therapy training", d: "Certificate courses in Panchakarma, Kshar Sutra and other therapies.", i: "clinic", c: "teal" },
      { t: "Yoga and wellness", d: "Add yoga or naturopathy credentials for wellness and integrative practice.", i: "star", c: "orange" },
      { t: "Public health and research methods", d: "An MPH or research-methods course helps with trials and policy work.", i: "shield", c: "blue" }
    ],
    BHMS: [
      { t: "MD (Homoeopathy) via AIAPGET", d: "AIAPGET, run by NTA, decides seats in MD Homoeopathy. All India Quota counselling is through AACCC.", i: "cap", c: "indigo" },
      { t: "PG diplomas", d: "Diploma courses in homoeopathic specialities from universities and institutes.", i: "leaf", c: "green" },
      { t: "PhD in Homoeopathy", d: "Research degrees in homoeopathy at universities and national institutes.", i: "flask", c: "pink" },
      { t: "Research fellowships", d: "The Central Council for Research in Homoeopathy offers research positions and fellowships.", i: "star", c: "orange" },
      { t: "Clinical certificates", d: "Short courses in counselling, nutrition or paediatric care strengthen private practice.", i: "clinic", c: "teal" },
      { t: "Public health", d: "An MPH or health-management course opens programme and administrative roles.", i: "shield", c: "blue" }
    ]
  },
  exams: [
    { n: "NEET UG (NTA)", d: "Official NEET UG notices, results and scorecards.", u: "https://neet.nta.nic.in", tags: ["ALL"] },
    { n: "Gujarat admissions (ACPUGMEC)", d: "Gujarat state counselling for MBBS, BDS, BAMS and BHMS: registration, merit lists and allotment.", u: "https://medadmgujarat.org", tags: ["ALL"] },
    { n: "MCC", d: "All India Quota counselling for MBBS and BDS, and for NEET PG.", u: "https://mcc.nic.in", tags: ["MBBS", "BDS"] },
    { n: "NBEMS", d: "NEET PG, NEET MDS, NEET SS and DNB.", u: "https://natboard.edu.in", tags: ["MBBS", "BDS"] },
    { n: "AACCC", d: "All India Quota counselling for Ayush UG and PG courses.", u: "https://aaccc.gov.in", tags: ["BAMS", "BHMS"] },
    { n: "AIAPGET (NTA)", d: "Entrance test for MD and MS in Ayurveda and Homoeopathy.", u: "https://exams.nta.nic.in/aiapget", tags: ["BAMS", "BHMS"] },
    { n: "Ministry of Ayush", d: "Notices from the ministry and its councils.", u: "https://ayush.gov.in", tags: ["BAMS", "BHMS"] }
  ]
};

(function () {
  "use strict";
  var L = window.MedEdfillLogic;
  var colleges = (window.MEDEDFILL_DATA || {}).colleges || [];
  var J = window.MEDEDFILL_JOBS || { careers: {}, register: {}, portals: [], higher: {}, exams: [] };

  var $ = function (id) { return document.getElementById(id); };
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var SVGNS = "http://www.w3.org/2000/svg";

  var COURSES = ["MBBS", "BDS", "BAMS", "BHMS"];
  var COURSE = {
    MBBS: { label: "MBBS", color: "#fb7185", name: "MBBS" },
    BDS: { label: "Dental", color: "#38bdf8", name: "dental (BDS)" },
    BAMS: { label: "BAMS", color: "#34d399", name: "BAMS" },
    BHMS: { label: "BHMS", color: "#818cf8", name: "BHMS" }
  };
  var TYPE_CLASS = { "Government": "t-gov", "GMERS": "t-gmers", "Municipal": "t-mun", "Private / Trust": "t-pvt" };
  var CAT_SHORT = { OPEN: "Open", EW: "EWS", SE: "SEBC", SC: "SC", ST: "ST" };
  var QUOTA_ORDER = ["GQ", "LQ", "AQ", "MQ", "NQ"];

  var state = { tab: "colleges", course: "MBBS", cCourse: "ALL" };
  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { /* storage blocked */ } return null; }
  var savedCourse = store("mededfill.course");
  if (savedCourse && COURSES.indexOf(savedCourse) >= 0) state.course = savedCourse;

  /* ---------- helpers ---------- */
  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }
  function icon(cls, id) {
    var s = document.createElementNS(SVGNS, "svg");
    s.setAttribute("class", cls);
    s.setAttribute("viewBox", "0 0 24 24");
    s.setAttribute("aria-hidden", "true");
    var u = document.createElementNS(SVGNS, "use");
    u.setAttribute("href", "#" + id);
    s.appendChild(u);
    return s;
  }
  function fmt(n) { return n == null ? "–" : Number(n).toLocaleString("en-IN"); }
  function fill(select, items, keep) {
    var prev = keep ? select.value : null;
    select.textContent = "";
    items.forEach(function (it) {
      var o = el("option", null, it.label);
      o.value = it.id;
      select.appendChild(o);
    });
    if (prev && items.some(function (i) { return i.id === prev; })) select.value = prev;
  }
  function badge(type) { return el("span", "badge " + (TYPE_CLASS[type] || "t-pvt"), type); }
  function coursePill(course) {
    var p = el("span", "badge cpill", COURSE[course].label);
    p.style.setProperty("--bc", COURSE[course].color);
    return p;
  }
  function latestOpenCutoff(c) {
    var order = ["GQ", "MQ", "NQ", "LQ", "AQ"];
    for (var i = 0; i < order.length; i++) {
      var q = order[i];
      var byYear = c.quotas[q];
      if (!byYear) continue;
      var years = Object.keys(byYear).sort().reverse();
      for (var j = 0; j < years.length; j++) {
        var cell = byYear[years[j]].OPEN;
        if (cell && cell.score != null) return { quota: q, year: years[j], score: cell.score };
      }
    }
    return null;
  }
  function hostOf(url) {
    try { return new URL(url).hostname.replace(/^www./, ""); } catch (e) { return ""; }
  }


  /* ---------- seats, fees and admission status ---------- */
  var FEES_NOTE = "Fees are the figures published in the official intake and fee lists; the lists do not state an annual or course-total period.";
  function money(n, cur) {
    if (n == null) return "—";
    if (cur === "USD") return "$" + fmt(n);
    if (n >= 100000) return "\u20b9" + (n / 100000).toFixed(2).replace(/\.00$/, "") + " lakh";
    return "\u20b9" + fmt(n);
  }
  function collegeUrl(c) { return "college/" + c.slug + ".html"; }
  function statusPill(c) {
    if (c.status === "open") return null;
    var s = el("span", "pill " + (c.status === "pending" ? "pill-wait" : "pill-none"),
      c.status === "pending" ? "Permission awaited" : "No seats this year");
    s.title = c.permission ? ("NCISM/NCH status: " + c.permission) : "No sanctioned intake in the latest official list";
    return s;
  }
  function seatsLine(c) {
    if (c.status && c.status !== "open") {
      var t = c.status === "pending" ? "Seats not confirmed for this year" : "No sanctioned seats this year";
      if (c.permission) t += " \u00b7 " + c.permission;
      return el("span", "seatinfo warn", t);
    }
    var bits = [];
    if (c.seats && c.seats.intake != null) bits.push(fmt(c.seats.intake) + " seats");
    if (c.fees && c.fees.gq != null && c.fees.gq > 0) bits.push("GQ " + money(c.fees.gq, "INR"));
    else if (c.fees && c.fees.mq != null && c.fees.mq > 0) bits.push("MQ " + money(c.fees.mq, "INR"));
    if (!bits.length) return null;
    return el("span", "seatinfo", bits.join(" \u00b7 "));
  }
  function seatsTable(c) {
    var wrap = el("div", "cpad seats-block");
    wrap.appendChild(el("div", "qtitle", "Seats and fees"));
    if (!c.seats && !c.fees) {
      wrap.appendChild(el("p", "note-tiny", "No seat or fee figure is published for this college in the current official lists."));
      return wrap;
    }
    if (c.permission && c.status !== "open") {
      wrap.appendChild(el("p", "warnline", "Admission status: " + c.permission + (c.status === "pending" ? " \u2014 seats are not confirmed for this year." : " \u2014 no seats available this year.")));
    }
    var t = el("table", "ctable");
    var tb = el("tbody");
    function row(label, value) {
      var tr = el("tr");
      tr.appendChild(el("td", null, label));
      tr.appendChild(el("td", null, value));
      tb.appendChild(tr);
    }
    if (c.seats) {
      if (c.seats.intake != null) row("Sanctioned intake", fmt(c.seats.intake));
      if (c.seats.aiq != null) row("AIQ seats", fmt(c.seats.aiq));
      if (c.seats.gq != null) row("GQ seats", fmt(c.seats.gq));
      if (c.seats.mq != null) row("MQ seats", fmt(c.seats.mq));
      if (c.seats.nri != null) row("NRI seats", fmt(c.seats.nri));
    }
    if (c.fees) {
      if (c.fees.gq) row("Government-quota tuition", money(c.fees.gq, "INR"));
      if (c.fees.mq) row("Management-quota tuition", money(c.fees.mq, "INR"));
      if (c.fees.nri) row("NRI tuition", money(c.fees.nri, c.fees.nri_currency));
      ["hostel", "mess", "university", "transport", "exam"].forEach(function (k) {
        if (c.fees[k] != null && c.fees[k] > 0) row(k.charAt(0).toUpperCase() + k.slice(1) + " fee", money(c.fees[k], "INR"));
      });
      if (c.fees.year) row("Fee list year", c.fees.year);
    }
    t.appendChild(tb);
    wrap.appendChild(t);
    wrap.appendChild(el("p", "note-tiny", FEES_NOTE));
    var a = el("a", "college-link", "Full page: cut-offs, seats, fees and address \u2192");
    a.href = collegeUrl(c);
    wrap.appendChild(a);
    return wrap;
  }

  /* ---------- header scroll glass state ---------- */
  var hdr = $("hdr");
  if (hdr) {
    var onScroll = function () { hdr.classList.toggle("scrolled", window.scrollY > 18); };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  /* ---------- cursor-tracking Liquid Glass caustic spotlight ---------- */
  if (!reduce && window.matchMedia && window.matchMedia("(hover: hover)").matches) {
    document.addEventListener("pointermove", function (e) {
      var target = e.target && e.target.closest ? e.target.closest(".glass-track") : null;
      if (!target) return;
      var r = target.getBoundingClientRect();
      target.style.setProperty("--mx", (e.clientX - r.left) + "px");
      target.style.setProperty("--my", (e.clientY - r.top) + "px");
    }, { passive: true });
  }

  /* ---------- course chips ---------- */
  function buildChips(container, withAll, onPick) {
    container.textContent = "";
    var list = (withAll ? ["ALL"] : []).concat(COURSES);
    list.forEach(function (v) {
      var b = el("button", "chip");
      b.type = "button";
      b.setAttribute("data-v", v);
      b.setAttribute("aria-pressed", "false");
      b.style.setProperty("--cc", v === "ALL" ? "#5eead4" : COURSE[v].color);
      b.appendChild(document.createTextNode(v === "ALL" ? "All" : COURSE[v].label));
      if (withAll) {
        var n = v === "ALL" ? colleges.length : colleges.filter(function (c) { return c.course === v; }).length;
        b.appendChild(el("small", null, String(n)));
      }
      b.addEventListener("click", function () { onPick(v); });
      container.appendChild(b);
    });
  }
  function paintChips(container, value) {
    Array.prototype.forEach.call(container.children, function (b) {
      b.setAttribute("aria-pressed", b.getAttribute("data-v") === value ? "true" : "false");
    });
  }
  var sharedChips = ["chips-neet", "chips-careers", "chips-higher"].map($);
  function paintShared() { sharedChips.forEach(function (c) { paintChips(c, state.course); }); }

  /* ---------- COLLEGES directory ---------- */
  var cEls = {
    q: $("c-query"),
    type: $("c-type"),
    city: $("c-city"),
    sort: $("c-sort"),
    list: $("clist"),
    showing: $("c-showing"),
    empty: $("c-empty"),
    chips: $("chips-colleges")
  };

  function setupFilters() {
    var types = ["Government", "GMERS", "Municipal", "Private / Trust"];
    fill(cEls.type, [{ id: "ALL", label: "All Types" }].concat(types.map(function (t) { return { id: t, label: t }; })), false);
    var counts = {};
    colleges.forEach(function (c) { counts[c.city] = (counts[c.city] || 0) + 1; });
    var cities = Object.keys(counts).filter(function (c) { return c !== "Other"; }).sort();
    var items = [{ id: "ALL", label: "All Cities" }].concat(cities.map(function (c) { return { id: c, label: c }; }));
    if (counts.Other) items.push({ id: "Other", label: "Other (city not in name)" });
    fill(cEls.city, items, false);
  }

  function cutoffTable(c) {
    var wrap = el("div", "cpad");
    Object.keys(c.quotas).sort(function (a, b) { return QUOTA_ORDER.indexOf(a) - QUOTA_ORDER.indexOf(b); }).forEach(function (q) {
      var byYear = c.quotas[q];
      var years = Object.keys(byYear).sort().reverse();
      wrap.appendChild(el("div", "qtitle", L.QUOTA_LABELS[q] || q));
      var table = el("table", "ctable");
      var thead = el("thead"), hr = el("tr");
      hr.appendChild(el("th", null, "Category"));
      years.forEach(function (y) { hr.appendChild(el("th", null, y)); });
      thead.appendChild(hr);
      table.appendChild(thead);
      var tb = el("tbody");
      L.CATEGORIES.forEach(function (cat) {
        var any = years.some(function (y) { return byYear[y][cat.id] && byYear[y][cat.id].score != null; });
        if (!any) return;
        var tr = el("tr");
        tr.appendChild(el("td", null, CAT_SHORT[cat.id] || cat.id));
        years.forEach(function (y) {
          var td = el("td");
          var cell = byYear[y][cat.id];
          if (cell && cell.score != null) {
            td.appendChild(el("b", null, String(cell.score)));
            if (cell.rank != null) td.appendChild(el("small", null, "AIR " + fmt(cell.rank)));
          } else td.textContent = "–";
          tr.appendChild(td);
        });
        tb.appendChild(tr);
      });
      table.appendChild(tb);
      wrap.appendChild(table);
    });
    wrap.appendChild(el("p", "note-tiny", "Closing NEET score and all-India rank of the last admitted candidate."));
    return wrap;
  }

  function collegeCard(c, i, animate) {
    var li = el("li", "ccard glass-track" + (animate ? " enter" : ""));
    li.style.setProperty("--cc", COURSE[c.course].color);
    li.style.setProperty("--i", Math.min(i, 12));
    var h = el("h3", "ch");
    var head = el("button", "chead");
    head.type = "button";
    head.setAttribute("aria-expanded", "false");

    var r1 = el("span", "r1");
    r1.appendChild(badge(c.type));
    var citySpan = el("span", "city");
    citySpan.textContent = c.city === "Other" ? "Gujarat" : c.city;
    r1.appendChild(citySpan);
    var sp = statusPill(c);
    if (sp) r1.appendChild(sp);
    var chevWrap = el("span", "chev-wrap");
    chevWrap.appendChild(icon("chev", "i-chev"));
    r1.appendChild(chevWrap);
    head.appendChild(r1);

    head.appendChild(el("span", "cname", c.name));

    var metaRow = el("span", "meta-row");
    var meta = el("span", "meta");
    meta.appendChild(coursePill(c.course));
    meta.appendChild(el("span", "code-chip", c.code));
    Object.keys(c.quotas).sort(function (a, b) { return QUOTA_ORDER.indexOf(a) - QUOTA_ORDER.indexOf(b); }).forEach(function (q) {
      meta.appendChild(el("span", "qchip", q));
    });
    metaRow.appendChild(meta);

    var cut = latestOpenCutoff(c);
    if (cut) {
      var prev = el("span", "cutoff-preview");
      prev.appendChild(el("small", null, cut.quota + " '" + String(cut.year).slice(-2)));
      prev.appendChild(el("b", null, String(cut.score)));
      prev.setAttribute("title", "Last " + cut.quota + " OPEN closing score (" + cut.year + ")");
      metaRow.appendChild(prev);
    }
    head.appendChild(metaRow);
    var sl = seatsLine(c);
    if (sl) head.appendChild(sl);

    h.appendChild(head);
    li.appendChild(h);

    var body = el("div", "cbody");
    body.inert = true;
    var inner = el("div", "cinner");
    body.appendChild(inner);
    li.appendChild(body);
    var built = false;
    head.addEventListener("click", function () {
      if (!built) { inner.appendChild(cutoffTable(c)); inner.appendChild(seatsTable(c)); built = true; }
      var open = li.classList.toggle("open");
      head.setAttribute("aria-expanded", open ? "true" : "false");
      body.inert = !open;
    });
    return li;
  }

  function renderColleges(animate) {
    var q = cEls.q.value.trim().toLowerCase();
    var list = colleges.filter(function (c) {
      if (state.cCourse !== "ALL" && c.course !== state.cCourse) return false;
      if (cEls.type.value !== "ALL" && c.type !== cEls.type.value) return false;
      if (cEls.city.value !== "ALL" && c.city !== cEls.city.value) return false;
      if (q && (c.name + " " + c.city + " " + c.code).toLowerCase().indexOf(q) < 0) return false;
      return true;
    });
    var sortMode = cEls.sort ? cEls.sort.value : "default";
    if (sortMode === "high" || sortMode === "low") {
      list = list.slice().sort(function (a, b) {
        var ca = latestOpenCutoff(a), cb = latestOpenCutoff(b);
        var sa = ca ? ca.score : -1, sb = cb ? cb.score : -1;
        if (sa === -1 && sb === -1) return a.name.localeCompare(b.name);
        if (sa === -1) return 1;
        if (sb === -1) return -1;
        return sortMode === "high" ? sb - sa : sa - sb;
      });
    } else if (sortMode === "name") {
      list = list.slice().sort(function (a, b) { return a.name.localeCompare(b.name); });
    }
    cEls.list.textContent = "";
    list.forEach(function (c, i) { cEls.list.appendChild(collegeCard(c, i, animate !== false)); });
    cEls.empty.hidden = list.length > 0;
    cEls.showing.textContent = "Showing " + list.length + " of " + colleges.length + " colleges";
  }

  buildChips(cEls.chips, true, function (v) { state.cCourse = v; paintChips(cEls.chips, v); renderColleges(true); });
  setupFilters();
  var cDebounce;
  cEls.q.addEventListener("input", function () { clearTimeout(cDebounce); cDebounce = setTimeout(function () { renderColleges(false); }, 120); });
  cEls.type.addEventListener("change", function () { renderColleges(true); });
  cEls.city.addEventListener("change", function () { renderColleges(true); });
  if (cEls.sort) cEls.sort.addEventListener("change", function () { renderColleges(true); });

  /* ---------- NEET matcher ---------- */
  var els = {
    score: $("score"), range: $("score-range"), category: $("category"), quota: $("quota"), query: $("query"),
    form: $("form"), error: $("form-error"), section: $("results-section"), summary: $("summary"),
    results: $("results"), empty: $("empty"), showBelow: $("show-below"),
    mOk: $("m-ok"), mClose: $("m-close"), mBelow: $("m-below"),
    mOkN: $("m-ok-n"), mCloseN: $("m-close-n"), mBelowN: $("m-below-n")
  };

  function refreshQuotas() {
    var qs = L.quotasFor(colleges, state.course).map(function (q) { return { id: q, label: L.QUOTA_LABELS[q] || q }; });
    fill(els.quota, qs, true);
  }
  function paintRange() { els.range.style.setProperty("--p", (els.range.value / 720 * 100) + "%"); }

  function resultCard(r, i, animate) {
    var c = r.college;
    var li = el("li", "ncard glass-track s-" + r.status + (animate ? " enter" : ""));
    li.style.setProperty("--i", Math.min(i, 12));
    var r1 = el("div", "r1");
    r1.appendChild(badge(c.type));
    r1.appendChild(el("span", "city", c.city === "Other" ? "Gujarat" : c.city));
    li.appendChild(r1);
    li.appendChild(el("h4", "cname", c.name));
    if (c.status && c.status !== "open") {
      var flag = el("span", "status s-none", c.status === "pending" ? "Seats not confirmed" : "No seats this year");
      flag.title = c.permission || "";
      li.appendChild(flag);
    }
    li.appendChild(el("span", "status " + r.status, r.status === "eligible" ? "Eligible" : r.status === "close" ? "Close" : "Below"));
    var yrs = el("div", "yrs");
    r.history.forEach(function (h) {
      var d = el("span");
      d.appendChild(document.createTextNode(h.year + " closing "));
      d.appendChild(el("b", null, String(h.cell.score)));
      if (h.cell.rank != null) d.appendChild(document.createTextNode(" · AIR " + fmt(h.cell.rank)));
      yrs.appendChild(d);
    });
    li.appendChild(yrs);
    var m = r.margin;
    var mg = el("div", "mg", m >= 0
      ? "You are " + m + " mark" + (m === 1 ? "" : "s") + " above the " + r.ref.year + " cut-off."
      : "You are " + (-m) + " mark" + (m === -1 ? "" : "s") + " below the " + r.ref.year + " cut-off.");
    if (r.ref.fellBack) mg.appendChild(el("span", "fb", "No " + els.category.options[els.category.selectedIndex].text + " cut-off was published here, so OPEN is shown."));
    li.appendChild(mg);
    return li;
  }

  function renderNeet(animate) {
    var raw = els.score.value.trim();
    var score = Number(raw);
    els.error.hidden = true;
    if (els.score.validity && els.score.validity.badInput) {
      els.error.textContent = "Enter a valid NEET score between 0 and 720.";
      els.error.hidden = false;
      els.section.hidden = true;
      return;
    }
    if (raw === "") { els.section.hidden = true; return; }
    if (!isFinite(score) || score < 0 || score > 720 || Math.floor(score) !== score) {
      els.error.textContent = "Enter a whole NEET score between 0 and 720.";
      els.error.hidden = false;
      els.section.hidden = true;
      return;
    }
    var all = L.search(colleges, { course: state.course, score: score, category: els.category.value, quota: els.quota.value, query: els.query.value });
    var elig = all.filter(function (r) { return r.status === "eligible"; }).length;
    var close = all.filter(function (r) { return r.status === "close"; }).length;
    var below = all.length - elig - close;
    var total = all.length || 1;
    var shown = els.showBelow.checked ? all : all.filter(function (r) { return r.status !== "below"; });

    els.section.hidden = false;
    els.summary.textContent = elig + " eligible · " + close + " close · " + all.length + " " + COURSE[state.course].label + " colleges at " + score;
    if (els.mOk) {
      els.mOk.style.width = (elig / total * 100) + "%";
      els.mClose.style.width = (close / total * 100) + "%";
      els.mBelow.style.width = (below / total * 100) + "%";
      els.mOkN.textContent = String(elig);
      els.mCloseN.textContent = String(close);
      els.mBelowN.textContent = String(below);
    }

    els.results.textContent = "";
    shown.forEach(function (r, i) { els.results.appendChild(resultCard(r, i, animate === true)); });
    els.empty.hidden = shown.length > 0;
    if (!shown.length) {
      els.empty.textContent = all.length
        ? "No college matches yet at this score. Turn on “Show colleges above my score” to see the cut-offs."
        : "No cut-off data for this combination of course, quota and search.";
    }
  }

  var presetBtns = Array.prototype.slice.call(document.querySelectorAll(".preset[data-score]"));
  function paintPresets() {
    var v = els.score.value.trim();
    presetBtns.forEach(function (b) {
      var on = b.getAttribute("data-score") === v;
      b.classList.toggle("active", on);
      b.setAttribute("aria-pressed", on ? "true" : "false");
    });
  }
  fill(els.category, L.CATEGORIES, false);
  els.score.addEventListener("input", function () {
    var v = Number(els.score.value);
    if (els.score.value !== "" && isFinite(v)) els.range.value = Math.max(0, Math.min(720, Math.round(v)));
    paintRange();
    paintPresets();
    renderNeet(false);
  });
  els.range.addEventListener("input", function () { els.score.value = els.range.value; paintRange(); paintPresets(); renderNeet(false); });
  var nDebounce;
  els.query.addEventListener("input", function () { clearTimeout(nDebounce); nDebounce = setTimeout(function () { renderNeet(false); }, 120); });
  [els.category, els.quota, els.showBelow].forEach(function (n) { n.addEventListener("change", function () { renderNeet(true); }); });
  els.form.addEventListener("submit", function (e) { e.preventDefault(); renderNeet(true); });

  presetBtns.forEach(function (b) {
    b.addEventListener("click", function () {
      var v = b.getAttribute("data-score");
      els.score.value = v;
      els.range.value = v;
      paintRange();
      paintPresets();
      renderNeet(true);
    });
  });

  /* ---------- tiles + links (careers / higher) ---------- */
  function fillTiles(container, items) {
    container.textContent = "";
    (items || []).forEach(function (c) {
      var t = el("article", "tile glass-track " + c.c);
      var iconBox = el("div", "tile-icon");
      iconBox.appendChild(icon("tile-svg", "i-" + c.i));
      t.appendChild(iconBox);
      var copy = el("div", "tile-copy");
      copy.appendChild(el("h3", null, c.t));
      copy.appendChild(el("p", null, c.d));
      t.appendChild(copy);
      container.appendChild(t);
    });
    container.scrollLeft = 0;
  }
  function fillLinks(list, items, query) {
    list.textContent = "";
    var q = (query || "").trim().toLowerCase();
    var n = 0;
    items.forEach(function (p) {
      var all = p.tags.indexOf("ALL") >= 0;
      if (!all && p.tags.indexOf(state.course) < 0) return;
      if (q && (p.n + " " + p.d).toLowerCase().indexOf(q) < 0) return;
      if (!/^https:\/\//.test(p.u)) return;
      var li = el("li");
      var a = el("a", "link glass-track");
      a.href = p.u; a.target = "_blank"; a.rel = "noopener noreferrer";
      var main = el("div", "main");
      main.appendChild(el("h3", null, p.n));
      main.appendChild(el("p", null, p.d));
      var tags = el("div", "tags");
      tags.appendChild(el("span", "tag", all ? "All courses" : p.tags.map(function (t) { return COURSE[t].label; }).join(" · ")));
      var host = hostOf(p.u);
      if (host) tags.appendChild(el("span", "domain", host));
      main.appendChild(tags);
      a.appendChild(main);
      var goWrap = el("span", "go-wrap");
      goWrap.appendChild(icon("go", "i-chev"));
      a.appendChild(goWrap);
      li.appendChild(a);
      list.appendChild(li);
      n++;
    });
    return n;
  }
  function renderCareers() {
    $("jobs-lead").textContent = "Career paths after " + COURSE[state.course].name + ", and the official portals where openings are published.";
    fillTiles($("tiles"), J.careers[state.course]);
    $("register").textContent = J.register[state.course] || "";
    $("jempty").hidden = fillLinks($("portals"), J.portals, $("jquery").value) > 0;
  }
  function renderHigher() {
    $("higher-lead").textContent = "Postgraduate and higher-study paths after " + COURSE[state.course].name + ", with the official exam and counselling portals.";
    fillTiles($("htiles"), J.higher[state.course]);
    fillLinks($("exams"), J.exams, "");
  }
  $("jquery").addEventListener("input", renderCareers);

  /* ---------- about ---------- */
  function renderAbout() {
    var box = $("stats");
    box.textContent = "";
    COURSES.forEach(function (k) {
      var d = el("div", "stat glass-track");
      d.style.setProperty("--cc", COURSE[k].color);
      d.appendChild(el("b", null, String(colleges.filter(function (c) { return c.course === k; }).length)));
      d.appendChild(el("span", null, COURSE[k].label + " colleges"));
      box.appendChild(d);
    });
  }

  /* ---------- tabs & floating Liquid Glass lens ---------- */
  var nav = $("nav"), ind = nav.querySelector(".ind");
  var navBtns = Array.prototype.slice.call(nav.querySelectorAll("button"));
  var panels = {};
  navBtns.forEach(function (b) { panels[b.getAttribute("data-tab")] = $("tab-" + b.getAttribute("data-tab")); });
  var TABS = Object.keys(panels);
  var renderTab = { colleges: function () {}, neet: function () { renderNeet(false); }, careers: renderCareers, higher: renderHigher, about: function () {} };

  function placeInd() {
    var sel = nav.querySelector('[aria-selected="true"]');
    if (!sel) return;
    ind.style.width = sel.offsetWidth + "px";
    ind.style.left = sel.offsetLeft + "px";
  }
  var TITLES = {
    colleges: "MedEdfill | Gujarat NEET College Guide: MBBS, BDS, BAMS & BHMS",
    neet: "NEET Score Matcher for Gujarat Colleges | MedEdfill",
    careers: "Jobs & Careers after MBBS, BDS, BAMS, BHMS | MedEdfill",
    higher: "Higher Studies after MBBS, BDS, BAMS, BHMS | MedEdfill",
    about: "About MedEdfill, Admission Steps & FAQ | MedEdfill"
  };
  var announce = $("route-announce");
  function setTab(t, fromHash, focusPanel) {
    if (TABS.indexOf(t) < 0) t = "colleges";
    var changed = t !== state.tab;
    state.tab = t;
    TABS.forEach(function (k) { panels[k].hidden = k !== t; });
    navBtns.forEach(function (b) {
      var on = b.getAttribute("data-tab") === t;
      b.setAttribute("aria-selected", on ? "true" : "false");
      b.tabIndex = on ? 0 : -1;
    });
    renderTab[t]();
    placeInd();
    if (changed) {
      window.scrollTo({ top: 0 });
      if (!reduce) {
        panels[t].classList.remove("viewin");
        void panels[t].offsetWidth;
        panels[t].classList.add("viewin");
      }
      if (!fromHash && history.replaceState) history.replaceState(null, "", t === "colleges" ? location.pathname + location.search : "#" + t);
      document.title = TITLES[t];
      announce.textContent = panels[t].querySelector(".title").textContent.replace(/\s+/g, " ").trim();
      if (focusPanel) $("main").focus({ preventScroll: true });
    }
  }
  navBtns.forEach(function (b, i) {
    b.addEventListener("click", function () { setTab(b.getAttribute("data-tab")); });
    b.addEventListener("keydown", function (e) {
      var d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
      var n = e.key === "Home" ? 0 : e.key === "End" ? navBtns.length - 1 : (i + d + navBtns.length) % navBtns.length;
      if (!d && e.key !== "Home" && e.key !== "End") return;
      e.preventDefault();
      navBtns[n].focus();
      setTab(navBtns[n].getAttribute("data-tab"));
    });
  });
  Object.keys(panels).forEach(function (k) {
    panels[k].addEventListener("animationend", function (e) { if (e.animationName === "viewin") e.currentTarget.classList.remove("viewin"); });
  });
  [cEls.list, els.results].forEach(function (l) {
    l.addEventListener("animationend", function (e) { if (e.animationName === "rise") e.target.classList.remove("enter"); });
  });
  window.addEventListener("resize", placeInd);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(placeInd);
  function route() {
    var h = location.hash.replace("#", "");
    if (TABS.indexOf(h) >= 0 || !h) return setTab(h, true);
    var target = $(h);
    if (target) {
      var owner = target.closest(".panel");
      if (owner) setTab(owner.id.replace("tab-", ""), true);
      target.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "start" });
    } else setTab("colleges", true);
  }
  window.addEventListener("hashchange", route);

  Array.prototype.forEach.call(document.querySelectorAll("[data-city]"), function (b) {
    b.addEventListener("click", function () {
      var city = b.getAttribute("data-city");
      state.cCourse = "ALL";
      paintChips(cEls.chips, "ALL");
      cEls.q.value = "";
      cEls.type.value = "ALL";
      cEls.city.value = city;
      renderColleges(true);
      cEls.list.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "start" });
    });
  });

  var shareBtn = $("share-btn"), shareMsg = $("share-msg");
  if (shareBtn && shareMsg) {
    shareBtn.addEventListener("click", function () {
      var url = location.origin + location.pathname;
      var data = { title: "MedEdfill", text: "Gujarat NEET college guide: MBBS, BDS, BAMS and BHMS cut-offs and careers.", url: url };
      function copied() { shareMsg.textContent = "Link copied."; }
      function manual() { shareMsg.textContent = "Copy this link: " + url; }
      if (navigator.share) navigator.share(data).catch(function () {});
      else if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(copied, manual);
      else manual();
    });
  }

  sharedChips.forEach(function (c) {
    buildChips(c, false, function (v) {
      state.course = v;
      store("mededfill.course", v);
      paintShared();
      refreshQuotas();
      renderTab[state.tab]();
    });
  });

  function countUp(node, to) {
    if (reduce) { node.textContent = String(to); return; }
    var t0 = performance.now(), dur = 900;
    (function step(t) {
      var p = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - p, 3);
      node.textContent = String(Math.round(to * e));
      if (p < 1) requestAnimationFrame(step);
    })(t0);
  }

  /* ---------- init ---------- */
  paintChips(cEls.chips, state.cCourse);
  paintShared();
  refreshQuotas();
  paintRange();
  renderColleges(true);
  renderAbout();
  countUp($("hdr-count"), colleges.length);
  route();
})();

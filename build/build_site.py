import json,re,os,shutil,html
from datetime import date

SRC='/workspace/mededfill'
OUT='/workspace/site'
if os.path.exists(OUT): shutil.rmtree(OUT)
shutil.copytree(SRC,OUT)
doc=json.load(open('/workspace/build/data.json'))
cols=doc['colleges']
BYCODE={c['code']:c for c in cols}
E=html.escape

def kebab(s): return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
def inr(n):
    if n is None: return '—'
    if n>=10000000: return '₹%.2f Cr'%(n/10000000)
    if n>=100000: return '₹%.2f L'%(n/100000)
    if n>=1000: return '₹%s'%format(n,',d')
    return '₹%s'%n
def fmt(n): return '—' if n is None else format(n,',d')

# ---------- script.js ----------
js=open(os.path.join(OUT,'script.js')).read()
js=re.sub(r'^window\.MEDEDFILL_DATA=.*?;\s*$','',js,count=1,flags=re.M)
helpers = '''
  /* ---------- seats, fees and admission status ---------- */
  var FEES_NOTE = "Fees are the figures published in the official intake and fee lists; the lists do not state an annual or course-total period.";
  function money(n, cur) {
    if (n == null) return "—";
    if (cur === "USD") return "$" + fmt(n);
    if (n >= 100000) return "\\u20b9" + (n / 100000).toFixed(2).replace(/\\.00$/, "") + " lakh";
    return "\\u20b9" + fmt(n);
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
      if (c.permission) t += " \\u00b7 " + c.permission;
      return el("span", "seatinfo warn", t);
    }
    var bits = [];
    if (c.seats && c.seats.intake != null) bits.push(fmt(c.seats.intake) + " seats");
    if (c.fees && c.fees.gq != null && c.fees.gq > 0) bits.push("GQ " + money(c.fees.gq, "INR"));
    else if (c.fees && c.fees.mq != null && c.fees.mq > 0) bits.push("MQ " + money(c.fees.mq, "INR"));
    if (!bits.length) return null;
    return el("span", "seatinfo", bits.join(" \\u00b7 "));
  }
  function seatsTable(c) {
    var wrap = el("div", "cpad seats-block");
    wrap.appendChild(el("div", "qtitle", "Seats and fees"));
    if (!c.seats && !c.fees) {
      wrap.appendChild(el("p", "note-tiny", "No seat or fee figure is published for this college in the current official lists."));
      return wrap;
    }
    if (c.permission && c.status !== "open") {
      wrap.appendChild(el("p", "warnline", "Admission status: " + c.permission + (c.status === "pending" ? " \\u2014 seats are not confirmed for this year." : " \\u2014 no seats available this year.")));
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
    var a = el("a", "college-link", "Full page: cut-offs, seats, fees and address \\u2192");
    a.href = collegeUrl(c);
    wrap.appendChild(a);
    return wrap;
  }
'''
anchor='  /* ---------- header scroll glass state ---------- */'
assert anchor in js
js=js.replace(anchor, helpers+'\n'+anchor,1)

# city label + status pill in card header
old='''    var citySpan = el("span", "city");
    citySpan.textContent = c.city === "Other" ? "Gujarat" : c.city;
    r1.appendChild(citySpan);'''
new='''    var citySpan = el("span", "city");
    citySpan.textContent = c.city === "Other" ? "Gujarat" : c.city;
    r1.appendChild(citySpan);
    var sp = statusPill(c);
    if (sp) r1.appendChild(sp);'''
assert old in js; js=js.replace(old,new,1)

# seats/fee line under the meta row
old2='''    head.appendChild(metaRow);

    h.appendChild(head);'''
new2='''    head.appendChild(metaRow);
    var sl = seatsLine(c);
    if (sl) head.appendChild(sl);

    h.appendChild(head);'''
assert old2 in js; js=js.replace(old2,new2,1)

# expanded panel: cutoff table + seats table
old3='''      if (!built) { inner.appendChild(cutoffTable(c)); built = true; }'''
new3='''      if (!built) { inner.appendChild(cutoffTable(c)); inner.appendChild(seatsTable(c)); built = true; }'''
assert old3 in js; js=js.replace(old3,new3,1)

# result card: flag colleges with no seats
old4='''    li.appendChild(el("span", "status " + r.status, r.status === "eligible" ? "Eligible" : r.status === "close" ? "Close" : "Below"));'''
new4='''    if (c.status && c.status !== "open") {
      var flag = el("span", "status s-none", c.status === "pending" ? "Seats not confirmed" : "No seats this year");
      flag.title = c.permission || "";
      li.appendChild(flag);
    }
    li.appendChild(el("span", "status " + r.status, r.status === "eligible" ? "Eligible" : r.status === "close" ? "Close" : "Below"));'''
assert old4 in js; js=js.replace(old4,new4,1)
open(os.path.join(OUT,'script.js'),'w').write(js)
print("script.js patched, bytes:", len(js))

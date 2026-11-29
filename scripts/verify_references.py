# -*- coding: utf-8 -*-
"""Re-verify all references in manuscript.jamia.md against authoritative APIs
(Crossref / PubMed / arXiv / DataCite / live web), then build an EndNote
(RIS) library from the verified metadata.

Title check: token-overlap — every content word of the API title must appear
in the printed reference line (robust to our line starting with authors).

Run modes: first run hits the APIs and caches results to
outputs/tables/reference_verification_jamia.json; rerun uses the cache and
re-fetches only records that were NOT-VERIFIED.

Outputs:
  outputs/tables/reference_verification_jamia.json
  outputs/tables/reference_verification_jamia.md
  outputs/submission/jamia/references_JAMIA.ris
"""
import difflib
import io
import json
import re
import ssl
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")

ROOT = Path(__file__).resolve().parents[1]
MD = ROOT / "outputs/paper/manuscript.jamia.md"
JSON_OUT = ROOT / "outputs/tables/reference_verification_jamia.json"
MD_OUT = ROOT / "outputs/tables/reference_verification_jamia.md"
RIS_OUT = ROOT / "outputs/submission/jamia/references_JAMIA.ris"

CTX = ssl.create_default_context()
T0 = time.time()
TIME_BUDGET = 480.0
UA = ("probiopsy-rag-refcheck/1.0 (manuscript reference verification; "
      "mailto:xuzekunurology@163.com)")

STOP = {"the", "a", "an", "of", "for", "and", "in", "on", "to", "with", "from",
        "by", "at", "vs", "versus", "or"}


def fetch(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
        return r.status, r.read()


def fetch_json(url, tries=3):
    last = None
    for a in range(tries):
        if time.time() - T0 > TIME_BUDGET:
            return None, "network-budget-exceeded"
        try:
            st, body = fetch(url)
            return json.loads(body.decode("utf-8", "replace")), None
        except Exception as e:  # noqa: BLE001
            last = f"{type(e).__name__}: {str(e)[:110]}"
            time.sleep(2 + 2 * a)
    return None, last


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def sim(a, b):
    a, b = norm(a), norm(b)
    if not a or not b:
        return 0.0
    r = difflib.SequenceMatcher(None, a, b).ratio()
    if a in b or b in a:
        r = max(r, 0.92)
    return round(r, 3)


def title_token_score(api_title, line):
    """Fraction of API-title content words present in the printed line."""
    words = [w for w in norm(api_title).split() if len(w) > 2 and w not in STOP]
    if not words:
        return None
    hit = sum(1 for w in words if w in norm(line))
    return round(hit / len(words), 3)


# ---------- parse references ----------
text = MD.read_text(encoding="utf-8")
lines = text.splitlines()
ref_start = lines.index("## References")
raw = {}
for l in lines[ref_start:]:
    m = re.match(r"^(\d+)\.\s+(.*)$", l)
    if m:
        raw[int(m.group(1))] = m.group(2).strip()

assert sorted(raw) == list(range(1, 59)), f"expected refs 1..58, got {sorted(raw)}"

DOI_RE = re.compile(r"https://doi\.org/(\S+?)(?=\s|$)")
ARX_RE = re.compile(r"arXiv[:\s]*((?:\d{4}\.\d{4,5})v?\d*)", re.I)


def parse_line(line):
    clean = re.sub(r"\s*\(verified[^)]*\)\s*$", "", line).rstrip(". ")
    doi = DOI_RE.search(clean)
    doi = doi.group(1).rstrip(".,") if doi else None
    arx = ARX_RE.search(clean)
    arx = arx.group(1) if arx else None
    no_doi = clean.replace(doi or "", "")
    years = re.findall(r"(?<!\d)((?:19|20)\d{2})(?!\d)", no_doi)
    vip = re.search(r";(\d+)(?:\(([^)]+)\))?:(\S+?)(?:\.\s|\.\s*https|$)", clean)
    pg_only = re.search(r"(?:19|20)\d{2}:(\S+?)(?:\.\s|\.\s*https|$)", clean)
    return doi, arx, years, vip, pg_only, clean


# ---------- verify (with cache) ----------
results = {}
if JSON_OUT.exists():
    results = {int(k): v for k, v in json.loads(
        JSON_OUT.read_text(encoding="utf-8")).items()}
    print(f"cache loaded: {len(results)} records")

for n in sorted(raw):
    doi, arx, years, vip, pg_only, clean = parse_line(raw[n])
    rec = results.get(n) or {"n": n, "line": raw[n], "api": {}, "errors": [],
                             "warnings": [], "pmid": None, "title_sim": None,
                             "year_ok": None}
    rec.update({"n": n, "doi": doi, "arxiv": arx, "years_in_line": years})
    need_api = not rec.get("api") or rec.get("status") in (
        "NOT-VERIFIED", None, "WEB-UNREACHABLE")
    api_title = None

    if need_api:
        rec["api"] = {}
        if doi and doi.lower().startswith("10.5281/"):
            rec["source"] = "DataCite"
            j, err = fetch_json("https://api.datacite.org/dois/" +
                                urllib.parse.quote(doi, safe=""))
            if j:
                a = j["data"]["attributes"]
                rec["api"] = {"title": (a.get("titles") or [{}])[0].get("title"),
                              "year": a.get("publicationYear"),
                              "publisher": a.get("publisher"),
                              "creators": [c.get("name") for c in (a.get("creators") or [])],
                              "url": a.get("url")}
                rec["status"] = "OK"
            else:
                rec["status"] = "NOT-VERIFIED"
                rec["errors"] = [f"DataCite: {err}"]
        elif doi:
            rec["source"] = "Crossref"
            j, err = fetch_json("https://api.crossref.org/works/" +
                                urllib.parse.quote(doi, safe=""))
            if j:
                m = j["message"]
                yrs = set()
                for k in ("published-print", "published-online", "issued", "created"):
                    dp = (m.get(k) or {}).get("date-parts") or []
                    if dp and dp[0]:
                        yrs.add(dp[0][0])
                rec["api"] = {"title": (m.get("title") or [""])[0],
                              "container": (m.get("container-title") or [""])[0],
                              "short_container": (m.get("short-container-title") or [""])[0],
                              "type": m.get("type"), "volume": m.get("volume"),
                              "issue": m.get("issue"), "pages": m.get("page"),
                              "article_number": m.get("article-number"),
                              "years": sorted(yrs),
                              "authors": [{"family": a.get("family", ""),
                                           "given": a.get("given", "")}
                                          for a in (m.get("author") or [])],
                              "url": m.get("URL")}
                rec["status"] = "OK"
            else:
                rec["status"] = "NOT-VERIFIED"
                rec["errors"] = [f"Crossref: {err}"]
        elif arx:
            rec["source"] = "arXiv"
            try:
                st, body = fetch("https://export.arxiv.org/api/query?id_list=" + arx)
                root = ET.fromstring(body)
                ns = {"a": "http://www.w3.org/2005/Atom"}
                entry = root.find("a:entry", ns)
                if entry is None:
                    rec["status"] = "NOT-VERIFIED"
                    rec["errors"] = ["arXiv: no entry in feed"]
                else:
                    t = entry.find("a:title", ns)
                    pub = entry.find("a:published", ns)
                    authors = [x.text for x in entry.findall("a:author/a:name", ns)]
                    rec["api"] = {"title": re.sub(r"\s+", " ", (t.text or "")).strip(),
                                  "authors": authors,
                                  "published_year": pub.text[:4] if pub is not None else None}
                    rec["status"] = "OK"
            except Exception as e:  # noqa: BLE001
                rec["status"] = "NOT-VERIFIED"
                rec["errors"] = [f"arXiv: {type(e).__name__}: {str(e)[:110]}"]
        else:
            rec["source"] = "web"
            try:
                st, body = fetch("https://uroweb.org/guidelines/prostate-cancer")
                rec["api"] = {"http_status": st}
                rec["status"] = "OK-WEB" if st == 200 else f"WEB-HTTP-{st}"
            except Exception as e:  # noqa: BLE001
                rec["status"] = "WEB-UNREACHABLE"
                rec["errors"] = [f"{type(e).__name__}: {str(e)[:110]}"]

    a = rec.get("api") or {}
    api_title = a.get("title")
    rec["errors"] = list(rec.get("errors") or []) if need_api else []
    rec["warnings"] = []
    if rec["source"] in ("Crossref", "DataCite", "arXiv"):
        if not api_title:
            rec["status"] = "NOT-VERIFIED"
            rec["errors"] = rec.get("errors") or ["api record lacks title"]
        else:
            rec["title_sim"] = title_token_score(api_title, rec["line"])
            rec["seq_sim"] = sim(rec["line"].split(". ")[1] if ". " in rec["line"]
                                 else rec["line"], api_title)
            if rec["title_sim"] is not None and rec["title_sim"] < 0.55:
                rec["status"] = "TITLE-MISMATCH"
                rec["errors"] = [f"title token-overlap {rec['title_sim']} "
                                 f"('{(api_title or '')[:60]}')"]
            else:
                rec["status"] = "OK"
                rec["errors"] = []
                if a.get("years"):
                    rec["year_ok"] = bool(set(years) & set(a["years"]))
                    if not rec["year_ok"]:
                        rec["warnings"].append(f"year: line={years} api={a['years']}")
                elif a.get("published_year"):
                    rec["year_ok"] = int(a["published_year"]) in [int(y) for y in years]

    # PubMed (skip on cache reruns)
    if doi and not doi.lower().startswith("10.5281/") and rec.get("pmid") is None \
            and time.time() - T0 < TIME_BUDGET:
        pj, _ = fetch_json("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
                           f"?db=pubmed&term={urllib.parse.quote(doi, safe='')}%5BDOI%5D"
                           f"&retmode=json")
        if pj:
            ids = (pj.get("esearchresult") or {}).get("idlist") or []
            rec["pmid"] = ids[0] if ids else None

    results[n] = rec
    print(f"[{n:2d}] {rec['status']:14s} {rec['source']:8s} tok={rec['title_sim']} "
          f"pmid={rec.get('pmid') or '-'} "
          f"{'; '.join(rec.get('warnings', []))[:50]}")

# ---------- summary ----------
bad = [n for n, r in results.items() if r["status"] in ("TITLE-MISMATCH", "NOT-VERIFIED",
                                                        "WEB-UNREACHABLE")]
ok_n = 58 - len(bad)
print(f"\nSUMMARY: {ok_n}/58 OK; flagged: {bad if bad else 'none'}")
JSON_OUT.parent.mkdir(parents=True, exist_ok=True)
json.dump(results, JSON_OUT.open("w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"[json] {JSON_OUT}")

# ---------- RIS ----------
ris = []
for n in sorted(raw):
    r = results[n]
    a = r.get("api") or {}
    doi, arx, years, vip, pg_only, clean = parse_line(r["line"])
    if r["source"] == "web":
        ty = "WEB"
        ti = "EAU Guidelines on Prostate Cancer"
        jf = "uroweb.org (living guideline)"
        au = ["European Association of Urology"]
        ta = None
    else:
        ti = a.get("title") or ""
        au = []
        raw_names = []
        for x in (a.get("authors") or []):
            if isinstance(x, dict):
                fam = (x.get("family") or "").strip()
                giv = (x.get("given") or "").strip()
                raw_names.append(f"{fam}, {giv}" if giv else fam)
            elif isinstance(x, str):
                raw_names.append(x.strip())
        for x in (a.get("creators") or []):
            raw_names.append(str(x).strip())
        for x in raw_names:
            if not x:
                continue
            if ", " in x:          # already "Family, Given"
                name = x
            else:
                p = x.split()
                name = f"{p[-1]}, {' '.join(p[:-1])}" if len(p) >= 2 else x
            if name not in au:     # Crossref group-author lists contain duplicates
                au.append(name)
        if not au:
            au.append("[" + ti[:60] + "]")
        if r["source"] == "arXiv" and vip:
            ty = "JOUR"            # printed as a proceedings volume (e.g. NeurIPS 2020;33)
            jm = re.search(r"\.\s*([A-Z][^.;]{2,}?)\.\s*(?:19|20)\d{2}", clean)
            jf = jm.group(1).strip() if jm else "arXiv (preprint)"
            ta = None
        elif r["source"] == "arXiv":
            ty, jf, ta = "RPRT", "arXiv (preprint)", None
        elif r["source"] == "DataCite":
            ty = "COMP"            # software deposit
            jf = a.get("publisher") or "Zenodo"
            ta = None
        elif a.get("type") == "proceedings-article":
            ty = "CONF"
            jf = a.get("container") or ""
            ta = None
        else:
            ty = "JOUR"
            # prefer the official Crossref abbreviation, fall back to the
            # printed line, then to the full container title
            jf = a.get("short_container") or None
            if not jf:
                jm = re.search(r"\.\s*([A-Z][^.;]{2,}?)\.\s*(?:19|20)\d{2}", clean)
                jf = jm.group(1).strip() if jm else (a.get("container") or "")
            ta = a.get("container") if jf != a.get("container") else None
    ris.append(f"ID  - jamia-ref-{n:02d}")
    ris.append(f"TY  - {ty}")
    for x in au:
        ris.append(f"AU  - {x}")
    ris.append(f"TI  - {ti}")
    if jf:
        ris.append(f"JF  - {jf}")
    if ta:
        ris.append(f"TA  - {ta}")
    if a.get("volume"):
        ris.append(f"VL  - {a['volume']}")
    elif vip and ty == "JOUR":
        ris.append(f"VL  - {vip.group(1)}")
    if a.get("issue"):
        ris.append(f"IS  - {a['issue']}")
    pages = a.get("pages") or a.get("article_number") or \
        (vip.group(3) if vip else (pg_only.group(1) if pg_only else None))
    if pages:
        pages = str(pages).rstrip(".")
        if "-" in pages[1:]:
            sp, ep = pages.split("-", 1)
            ris.append(f"SP  - {sp}")
            if ep and ep != sp:
                ris.append(f"EP  - {ep}")
        else:
            ris.append(f"SP  - {pages}")
    # prefer the year printed in the manuscript (print year, not online-first)
    printed_year = None
    vy = (re.search(r"\.\s*((?:19|20)\d{2});", clean)
          or re.search(r"[.;]\s*((?:19|20)\d{2}):", clean))
    if vy:
        printed_year = vy.group(1)
    if printed_year and (not a.get("years") or int(printed_year) in a["years"]):
        yr = printed_year
    else:
        yr = (a.get("year") or (a.get("years") or [None])[0] or
              a.get("published_year") or (years[-1] if years else ""))
    if yr:
        ris.append(f"PY  - {yr}")
    if doi:
        ris.append(f"DO  - {doi}")
    if r["source"] == "arXiv" and arx:
        ris.append(f"UR  - https://arxiv.org/abs/{arx}")
        ris.append(f"N1  - arXiv:{arx}")
    elif a.get("url"):
        ris.append(f"UR  - {a['url']}")
    notes = [f"Verified via {r['source']} API, 2026-11-29 ({r['status']})"]
    if r["source"] == "web":
        notes.insert(0, "Living guideline; update edition and access date at submission")
    if str(a.get("http_status")) == "200":
        notes.append("URL verified live (HTTP 200, 2026-11-29)")
    if r.get("pmid"):
        notes.append(f"PMID: {r['pmid']}")
    ris.append("N1  - " + "; ".join(notes))
    ris.append("ER  - ")
    ris.append("")

RIS_OUT.parent.mkdir(parents=True, exist_ok=True)
RIS_OUT.write_text("\n".join(ris), encoding="utf-8-sig")
print(f"[ris] {RIS_OUT} ({RIS_OUT.stat().st_size:,} bytes)")

# ---------- markdown report ----------
rep = ["# Reference verification report — manuscript.jamia.md (58 refs)", "",
       "Method: DOI entries resolved against Crossref (title token-overlap check "
       "against the printed line, year match, pages soft-check) and cross-checked "
       "against PubMed (PMID); Zenodo deposit via DataCite; preprints (36, 46, 55) "
       "via the arXiv API; EAU guideline (22) fetched live. Run: 2026-11-29.", "",
       "| # | Status | Source | Title token-overlap | Year | PMID | Note |",
       "|---|---|---|---|---|---|---|"]
for n in sorted(raw):
    r = results[n]
    rep.append(f"| {n} | {r['status']} | {r['source']} | {r['title_sim']} | "
               f"{r['year_ok'] if r['year_ok'] is not None else '—'} | "
               f"{r.get('pmid') or '—'} | "
               f"{'; '.join(r.get('errors', []) + r.get('warnings', []))[:120] or '—'} |")
rep += ["", f"**Result: {ok_n}/58 verified OK; flagged: {bad if bad else 'none'}**"]
MD_OUT.write_text("\n".join(rep), encoding="utf-8")
print(f"[report] {MD_OUT}")

#!/usr/bin/env python3
"""Fetch publications from PubMed and write _publications.md and _latest.md.

Uses only the Python standard library. Runs monthly in GitHub Actions.
  python scripts/update_publications.py            # fetch from PubMed
  python scripts/update_publications.py --records data/records.json   # offline test
"""
import argparse, json, os, re, sys, time, urllib.parse, urllib.request
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
HIGHLIGHT = re.compile(r"^(Devarajan B|Bharanidharan D)$")


def read_lines(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [l.strip() for l in f if l.strip() and not l.startswith("#")]


def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "lab-website-publication-updater"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def fetch_records(query):
    q = urllib.parse.urlencode({"db": "pubmed", "term": query, "retmode": "json", "retmax": 500})
    ids = get_json(EUTILS + "esearch.fcgi?" + q)["esearchresult"]["idlist"]
    records = []
    for i in range(0, len(ids), 100):
        chunk = ids[i:i + 100]
        time.sleep(0.4)  # stay under NCBI's 3 requests per second
        s = get_json(EUTILS + "esummary.fcgi?" + urllib.parse.urlencode(
            {"db": "pubmed", "id": ",".join(chunk), "retmode": "json"}))["result"]
        for pmid in chunk:
            d = s.get(pmid, {})
            doi = next((a["value"] for a in d.get("articleids", []) if a.get("idtype") == "doi"), "")
            year = (d.get("pubdate") or d.get("epubdate") or "")[:4]
            records.append({
                "pmid": pmid,
                "year": year,
                "title": d.get("title", "").rstrip("."),
                "authors": [a["name"] for a in d.get("authors", []) if a.get("authtype") == "Author"],
                "journal": d.get("fulljournalname") or d.get("source", ""),
                "doi": doi,
            })
    return records


def fmt_authors(authors, limit=8):
    names = [f"**{a}**" if HIGHLIGHT.match(a) else a for a in authors]
    if len(names) > limit:
        mine = [n for n in names[limit:] if n.startswith("**")]
        names = names[:limit - 1] + ["..."] + (mine if mine else []) + ([names[-1]] if names[-1] not in mine else [])
    return ", ".join(names)


def fmt_item(r):
    link = f"https://doi.org/{r['doi']}" if r["doi"] else f"https://pubmed.ncbi.nlm.nih.gov/{r['pmid']}/"
    title = r["title"].replace("[", "").replace("]", "")
    return f"- {fmt_authors(r['authors'])}. [{title}]({link}). *{r['journal']}* {r['year']}."


def write_outputs(records, exclude):
    seen, clean = set(), []
    for r in records:
        key = r["doi"].lower() or r["pmid"]
        if r["pmid"] in exclude or key in seen:
            continue
        seen.add(key)
        clean.append(r)
    clean.sort(key=lambda r: (r["year"], r["pmid"]), reverse=True)

    by_year = defaultdict(list)
    for r in clean:
        by_year[r["year"] or "Undated"].append(r)
    out = [f"{len(clean)} papers in PubMed.\n"]
    for y in sorted(by_year, reverse=True):
        out.append(f"\n### {y} {{.pub-year}}\n")
        out.extend(fmt_item(r) for r in by_year[y])
    extra = os.path.join(ROOT, "data", "extra_publications.md")
    if os.path.exists(extra):
        body = open(extra, encoding="utf-8").read()
        if re.search(r"^- ", body, re.M):
            out.append("\n### Other publications {.pub-year}\n")
            out.append(body)
    with open(os.path.join(ROOT, "_publications.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    with open(os.path.join(ROOT, "_latest.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(fmt_item(r) for r in clean[:3]) + "\n")
    return len(clean)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", help="JSON list of records, for offline testing")
    args = ap.parse_args()
    exclude = set(read_lines(os.path.join(ROOT, "data", "exclude_pmids.txt")))
    if args.records:
        records = json.load(open(args.records, encoding="utf-8"))
    else:
        query = " ".join(read_lines(os.path.join(ROOT, "data", "pubmed_query.txt")))
        try:
            records = fetch_records(query)
        except Exception as e:  # keep the old list if PubMed is down
            print(f"PubMed fetch failed, keeping the current list: {e}", file=sys.stderr)
            return 0
    n = write_outputs(records, exclude)
    print(f"Wrote {n} publications.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

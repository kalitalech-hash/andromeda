"""Read-only, deterministic exploratory title observatory. Python 3.11+."""
import argparse
import collections
import csv
import hashlib
import itertools
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import unicodedata

SOURCES = {
    "psychoanalytic_core": "data_psychoanalytic_core/data/qa/global/psychoanalytic_core_articles_ART_only.csv",
    "worldcorpus": "data_worldcorpus/worldcorpus_titles_qa_review/worldcorpus_titles_input_analysis_candidate.csv",
}
PERIODS = ((2005, 2014), (2015, 2025))
STOP = set("a an and are as at be been being by can could did do does for from had has have how i in into is it its may not of on or our part s should than that the their them these they this those through to towards under upon use using was we were what when where which who will with within would you your introduction editorial book review reviews reply response comment comments discussion article study studies research".split())
MIN_JOURNAL_PERIOD = 30
MIN_TERM = 20

def normalize(s):
    return unicodedata.normalize("NFKC", s or "").casefold().strip()

def terms(title):
    words = re.findall(r"[^\W\d_]+", normalize(title), flags=re.UNICODE)
    valid = lambda w: len(w) >= 3 and w not in STOP
    return {w for w in words if valid(w)} | {
        a + " " + b for a,b in zip(words, words[1:]) if valid(a) and valid(b)
    }

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024*1024), b""):
            h.update(chunk)
    return h.hexdigest()

def load(path):
    rows, seen, qa = [], set(), collections.Counter()
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        def choose(*names):
            return next((n for n in names if n in (reader.fieldnames or [])), None)
        title = choose("title_clean_initial","title","article_title","title_raw","title_clean")
        year = choose("year","year_record","publication_year")
        journal = choose("journal_key","journal_title","journal_label")
        ident = choose("article_id","document_id","pep_document_id","id")
        if not all((title,year,journal)):
            raise ValueError(f"Required columns absent: {path.name}")
        for r in reader:
            qa["input_rows"] += 1
            t,j = normalize(r.get(title)), normalize(r.get(journal))
            try:
                y = int(r.get(year,""))
            except (TypeError,ValueError):
                qa["invalid_year"] += 1
                continue
            if not t or not j or t in {"nan","none"} or j in {"nan","none"}:
                qa["missing_title_or_journal"] += 1
                continue
            i = normalize(r.get(ident)) if ident else ""
            k = (j,i) if i and i not in {"nan","none"} else (j,y,t)
            if k in seen:
                qa["duplicate_key"] += 1
                continue
            seen.add(k)
            rows.append((j,y,terms(t)))
    if not rows:
        raise ValueError(f"No usable rows: {path.name}")
    qa["usable_rows"] = len(rows)
    return rows, dict(qa)

def analyze(rows):
    by = collections.defaultdict(collections.Counter)
    denominators = collections.Counter()
    years = collections.Counter(y for _,y,_ in rows)
    journal_years = collections.Counter((j,y) for j,y,_ in rows)
    for j,y,ts in rows:
        for p,(lo,hi) in enumerate(PERIODS):
            if lo <= y <= hi:
                denominators[j,p] += 1
                by[j,p].update(ts)
    journals = sorted(j for j in {j for j,_,_ in rows}
                      if all(denominators[j,p]>=MIN_JOURNAL_PERIOD
                             and all(journal_years[j,y]>0 for y in range(lo,hi+1))
                             for p,(lo,hi) in enumerate(PERIODS)))
    if not journals:
        raise ValueError("No journals meet both period coverage thresholds")
    vocab = set().union(*(set(by[j,p]) for j in journals for p in (0,1)))
    stats = []
    for t in sorted(vocab):
        counts = [sum(by[j,p][t] for j in journals) for p in (0,1)]
        if sum(counts)<MIN_TERM or sum(any(by[j,p][t] for p in (0,1)) for j in journals)<2:
            continue
        rates = [100*sum(by[j,p][t]/denominators[j,p] for j in journals)/len(journals) for p in (0,1)]
        stats.append({"term":t,"counts":counts,"rates":rates,"delta_pp":rates[1]-rates[0]})
    stats.sort(key=lambda x:(-abs(x["delta_pp"]),x["term"]))
    # Co-presence among the most frequent eligible terms; support >=20 titles.
    frequent = {x["term"] for x in sorted(stats,key=lambda x:(-sum(x["counts"]),x["term"]))[:50]}
    pairs, marginal = collections.Counter(), collections.Counter()
    total = 0
    for j,y,ts in rows:
        if j in journals and PERIODS[0][0]<=y<=PERIODS[1][1]:
            total += 1
            selected = sorted(ts & frequent)
            marginal.update(selected)
            pairs.update((a,b) for a,b in itertools.combinations(selected,2)
                         if not set(a.split()) & set(b.split()))
    links = [{"terms":[a,b],"count":n,"lift":n*total/(marginal[a]*marginal[b])}
             for (a,b),n in pairs.items() if n>=MIN_TERM]
    links.sort(key=lambda x:(-x["lift"],-x["count"],x["terms"]))
    return {"years":dict(sorted(years.items())), "eligible_journals":journals,
            "excluded_journals":sorted({j for j,_,_ in rows}-set(journals)),
            "period_denominators":{j:[denominators[j,p] for p in (0,1)] for j in journals},
            "terms":stats,"pairs":links[:30]}

def run(root, out):
    if out.exists():
        raise FileExistsError("Choose a new output directory; previous runs are immutable")
    result = {"version":"0.1","git_commit":subprocess.check_output(
        ["git","rev-parse","HEAD"],cwd=root,text=True).strip(),
        "python":sys.version,"periods":PERIODS,"layer":"titles only",
        "thresholds":{"min_journal_period":MIN_JOURNAL_PERIOD,"min_term":MIN_TERM},
        "corpora":{}}
    report = ["# Andromeda Observatory v0.1","",
              "Exploratory title-only signals; not validated semantic concepts or novel findings.",
              "Periods: 2005–2014 vs 2015–2025. Equal journal weights; complete observed year coverage required.",
              "No new external literature retrieval. Worldcorpus is an analysis-candidate cohort, not verified ART-only.",
              "Input commit: "+result["git_commit"],""]
    leads = []
    for name,rel in SOURCES.items():
        path = root / rel
        rows,qa = load(path)
        a = analyze(rows)
        a.update({"input":rel,"sha256":digest(path),"qa":qa})
        result["corpora"][name]=a
        report += ["## "+name,"",f"Usable titles: {qa['usable_rows']}; eligible journals: {len(a['eligible_journals'])}.",
                   "", "| Lexical signal | Earlier % | Later % | Change (pp) | Counts |",
                   "|---|---:|---:|---:|---|"]
        for x in a["terms"][:12]:
            report.append(f"| {x['term']} | {x['rates'][0]:.2f} | {x['rates'][1]:.2f} | {x['delta_pp']:+.2f} | {x['counts']} |")
        report += ["","Top co-presence candidates (unadjusted lift):"]
        for x in a["pairs"][:5]:
            report.append(f"- {' + '.join(x['terms'])}: {x['count']} titles, lift {x['lift']:.2f}")
        report.append("")
        if a["terms"]:
            x=a["terms"][0]
            leads.append({"question":f"How has title usage of '{x['term']}' changed across journals in {name}?",
                          "evidence":x,"corpus":name,"required_checks":"Manual concordance; article types; alternative periods; journal-specific rates; prior literature."})
    a,b=result["corpora"].values()
    common={x["term"]:x for x in b["terms"]}
    contrasts=[(abs(x["delta_pp"]-common[x["term"]]["delta_pp"]),x,common[x["term"]])
               for x in a["terms"] if x["term"] in common]
    contrasts.sort(key=lambda x:(-x[0],x[1]["term"]))
    if contrasts:
        _,x,y=contrasts[0]
        leads.append({"question":f"Does the title trajectory of '{x['term']}' differ across the two corpora?",
                      "evidence":{"psychoanalytic_core":x,"worldcorpus":y},
                      "required_checks":"Harmonize article types; inspect journal overlap and baseline frequencies; verify meanings and novelty."})
    result["research_leads"]=leads
    report += ["## Research leads — human review required",""]
    for i,x in enumerate(leads,1):
        report += [f"{i}. {x['question']}",f"   - Checks: {x['required_checks']}"]
    report += ["","## Limitations","",
               "Document presence, not token frequency; unigram/bigram lexical signals, not semantic mappings. No significance testing; rankings are exploratory and subject to multiple comparisons. Observed year coverage does not prove complete indexing. Co-presence lift is pooled and can reflect journal or time composition. Research leads are deterministic templates, not LLM reasoning; novelty is unverified. No source records or abstracts are emitted."]
    out.mkdir(parents=True)
    (out/"report.md").write_text("\n".join(report)+"\n",encoding="utf-8")
    (out/"summary.json").write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    (out/"methods.md").write_text("See report.md and summary.json for input hashes, QA, thresholds, period denominators and exploratory limitations. No source data modified.\n",encoding="utf-8")
    print("Aggregate report written.")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--root",type=Path,default=Path("."))
    p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    run(args.root,args.out)

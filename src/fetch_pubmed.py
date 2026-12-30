import json
import os
import xml.etree.ElementTree as ET
from typing import Dict, List, Set
import requests

EUTILS_BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"

OPHTHALMOLOGY_JOURNALS = [
    '"Ophthalmology"[Journal]',
    '"JAMA Ophthalmol"[Journal]',
    '"Ophthalmol Retina"[Journal]',
    '"Prog Retin Eye Res"[Journal]',
    '"Am J Ophthalmol"[Journal]',
    '"Br J Ophthalmol"[Journal]',
    '"Invest Ophthalmol Vis Sci"[Journal]',
    '"Surv Ophthalmol"[Journal]',
]

GENERAL_TOP_JOURNALS = [
    '"N Engl J Med"[Journal]',
    '"Lancet"[Journal]',
    '"JAMA"[Journal]',
    '"Nat Med"[Journal]',
]


def load_sent_pmids(path: str) -> Set[str]:
    if not os.path.exists(path):
        return set()
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return set(str(x) for x in data.get("sent_pmids", []))


def save_sent_pmids(path: str, pmids: Set[str]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # Keep most recent 500 PMIDs to prevent unbounded growth
    ordered = sorted(pmids)[-500:]
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"sent_pmids": ordered}, f, ensure_ascii=False, indent=2)


def build_query() -> str:
    spec_part = "(" + " OR ".join(OPHTHALMOLOGY_JOURNALS) + ")"
    gen_part = (
        "((" + " OR ".join(GENERAL_TOP_JOURNALS) + ") AND "
        "(ophthalmology[MeSH Terms] OR retina[Title/Abstract] OR glaucoma[Title/Abstract] "
        "OR cataract[Title/Abstract] OR cornea[Title/Abstract] OR macular[Title/Abstract]))"
    )
    return f"({spec_part} OR {gen_part}) AND hasabstract[text]"


def search_pubmed_ids(reldate: int, retmax: int = 40) -> List[str]:
    params = {
        "db": "pubmed",
        "term": build_query(),
        "retmode": "json",
        "sort": "pub date",
        "reldate": str(reldate),
        "datetype": "edat",
        "retmax": str(retmax),
    }
    resp = requests.get(f"{EUTILS_BASE}/esearch.fcgi", params=params, timeout=30)
    resp.raise_for_status()
    return resp.json().get("esearchresult", {}).get("idlist", [])


def _text_or_empty(elem) -> str:
    if elem is None:
        return ""
    return "".join(elem.itertext()).strip()


def fetch_pubmed_details(pmids: List[str]) -> List[Dict]:
    if not pmids:
        return []
    params = {
        "db": "pubmed",
        "id": ",".join(pmids),
        "retmode": "xml",
    }
    resp = requests.get(f"{EUTILS_BASE}/efetch.fcgi", params=params, timeout=45)
    resp.raise_for_status()
    root = ET.fromstring(resp.content)

    articles = []
    for art in root.findall(".//PubmedArticle"):
        pmid = _text_or_empty(art.find(".//MedlineCitation/PMID"))
        title = _text_or_empty(art.find(".//Article/ArticleTitle"))
        journal = _text_or_empty(art.find(".//Article/Journal/Title"))

        # Publication date
        pub_date_el = art.find(".//Article/Journal/JournalIssue/PubDate")
        year = _text_or_empty(pub_date_el.find("Year")) if pub_date_el is not None else ""
        month = _text_or_empty(pub_date_el.find("Month")) if pub_date_el is not None else ""
        day = _text_or_empty(pub_date_el.find("Day")) if pub_date_el is not None else ""
        pub_date = " ".join(p for p in [year, month, day] if p) or "Recent"

        # Abstract
        abs_parts = []
        for ab in art.findall(".//Article/Abstract/AbstractText"):
            label = ab.attrib.get("Label", "").strip()
            txt = _text_or_empty(ab)
            if txt:
                abs_parts.append(f"{label}: {txt}" if label else txt)
        abstract = "\n".join(abs_parts).strip()

        # Skip editorials/letters without substantive abstracts
        if len(abstract) < 350:
            continue

        # Authors & first affiliation
        authors = []
        affiliations = []
        for au in art.findall(".//Article/AuthorList/Author"):
            last = _text_or_empty(au.find("LastName"))
            fore = _text_or_empty(au.find("ForeName"))
            coll = _text_or_empty(au.find("CollectiveName"))
            name = f"{fore} {last}".strip() if (fore or last) else coll
            if name:
                authors.append(name)
            aff = _text_or_empty(au.find("AffiliationInfo/Affiliation"))
            if aff and aff not in affiliations:
                affiliations.append(aff)

        # DOI
        doi = ""
        for aid in art.findall(".//PubmedData/ArticleIdList/ArticleId"):
            if aid.attrib.get("IdType") == "doi":
                doi = _text_or_empty(aid)
                break

        # Publication types
        pub_types = [_text_or_empty(pt) for pt in art.findall(".//Article/PublicationTypeList/PublicationType")]

        articles.append({
            "pmid": pmid,
            "doi": doi,
            "title": title,
            "journal": journal,
            "pub_date": pub_date,
            "authors": authors[:6],
            "last_author": authors[-1] if len(authors) > 1 else "",
            "affiliation": affiliations[0] if affiliations else "",
            "pub_types": pub_types,
            "abstract": abstract,
            "pubmed_url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
            "doi_url": f"https://doi.org/{doi}" if doi else "",
        })
    return articles


def get_candidate_articles(sent_pmids: Set[str], min_candidates: int = 8) -> List[Dict]:
    for window_days in (7, 30, 60):
        ids = search_pubmed_ids(reldate=window_days, retmax=45)
        fresh_ids = [pid for pid in ids if pid not in sent_pmids]
        if not fresh_ids:
            continue
        articles = fetch_pubmed_details(fresh_ids[:25])
        if len(articles) >= 2:
            return articles[:min_candidates]
    return []

import asyncio
import datetime
import os
import sys

from fetch_pubmed import get_candidate_articles, load_sent_pmids, save_sent_pmids
from digest_engine import generate_digest
from tts_builder import build_item_audios
from page_builder import build_daily_page, update_archive_index
from send_email import send_qq_email

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SENT_DB_PATH = os.path.join(ROOT_DIR, "data", "sent_pmids.json")
DOCS_DIR = os.path.join(ROOT_DIR, "docs")


def main() -> None:
    tz_cn = datetime.timezone(datetime.timedelta(hours=8))
    date_str = datetime.datetime.now(tz_cn).strftime("%Y-%m-%d")
    print(f"[{date_str}] Starting Daily Ophthalmology Literature Digest...")

    sent_pmids = load_sent_pmids(SENT_DB_PATH)
    candidates = get_candidate_articles(sent_pmids)
    if len(candidates) < 2:
        print("Not enough new PubMed articles found; aborting without fabricating content.")
        sys.exit(1)

    print(f"Fetched {len(candidates)} verified PubMed candidates. Generating digest via Gemini...")
    digest = generate_digest(candidates, date_str)

    deep_pmid = str(digest.get("deep_dive_pmid", "")).strip()
    brief_pmid = str(digest.get("quick_brief_pmid", "")).strip()
    valid_pmids = {c["pmid"] for c in candidates}
    if deep_pmid not in valid_pmids or brief_pmid not in valid_pmids:
        raise RuntimeError(f"Model returned unverified PMIDs: {deep_pmid}, {brief_pmid}")

    sentences = digest.get("sentences", [])
    terms = digest.get("terms", [])
    headline = digest.get("headline") or f"每日眼科精选 ({date_str})"
    subject = digest.get("email_subject") or f"每日眼科精选 | {date_str}"
    md_body = digest["markdown_body"]

    print(f"Selected PMIDs: deep_dive={deep_pmid}, quick_brief={brief_pmid}")
    print("Synthesizing per-sentence & per-term US/UK MP3 clips...")
    audio_map = asyncio.run(build_item_audios(sentences, terms, DOCS_DIR, date_str))

    print("Building interactive GitHub Pages reader & archive index...")
    build_daily_page(DOCS_DIR, date_str, headline, md_body, sentences, terms, audio_map)
    update_archive_index(DOCS_DIR, date_str, headline)

    pages_base = os.environ.get("PAGES_BASE_URL", "").rstrip("/")
    reader_url = f"{pages_base}/{date_str}.html" if pages_base else ""
    archive_url = f"{pages_base}/index.html" if pages_base else ""

    print("Sending HTML email via QQ Mail SMTP...")
    send_qq_email(subject, md_body, date_str, reader_url, archive_url)

    sent_pmids.add(deep_pmid)
    sent_pmids.add(brief_pmid)
    save_sent_pmids(SENT_DB_PATH, sent_pmids)
    print(f"Updated sent_pmids.json with {deep_pmid}, {brief_pmid}. Done!")


if __name__ == "__main__":
    main()

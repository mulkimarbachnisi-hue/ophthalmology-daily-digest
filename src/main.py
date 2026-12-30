import asyncio
import datetime
import os
import sys

from fetch_pubmed import get_candidate_articles, load_sent_pmids, save_sent_pmids
from digest_engine import generate_digest
from tts_builder import build_audio_attachments
from send_email import send_qq_email

SENT_DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "sent_pmids.json")
AUDIO_OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "output_audio")


def main() -> None:
    tz_cn = datetime.timezone(datetime.timedelta(hours=8))
    date_str = datetime.datetime.now(tz_cn).strftime("%Y-%m-%d")
    print(f"[{date_str}] Starting Daily Ophthalmology Literature Digest...")

    sent_pmids = load_sent_pmids(SENT_DB_PATH)
    candidates = get_candidate_articles(sent_pmids)
    if len(candidates) < 2:
        print("Not enough new PubMed articles found; aborting without fabricating content.")
        sys.exit(1)

    print(f"Fetched {len(candidates)} verified PubMed candidates. Generating clinician-scientist digest via Gemini...")
    digest = generate_digest(candidates, date_str)

    deep_pmid = str(digest.get("deep_dive_pmid", "")).strip()
    brief_pmid = str(digest.get("quick_brief_pmid", "")).strip()
    valid_pmids = {c["pmid"] for c in candidates}
    if deep_pmid not in valid_pmids or brief_pmid not in valid_pmids:
        raise RuntimeError(f"Model returned unverified PMIDs: {deep_pmid}, {brief_pmid}")

    print(f"Selected PMIDs: deep_dive={deep_pmid}, quick_brief={brief_pmid}")
    print("Synthesizing US & UK Microsoft Edge Neural TTS MP3 attachments...")
    audio_items = digest.get("audio_items", [])
    mp3_paths = asyncio.run(build_audio_attachments(audio_items, AUDIO_OUT_DIR, date_str))

    subject = digest.get("email_subject") or f"每日眼科精选 | {date_str}"
    md_body = digest["markdown_body"]

    print("Sending email via QQ Mail SMTP...")
    send_qq_email(subject, md_body, date_str, mp3_paths)

    sent_pmids.add(deep_pmid)
    sent_pmids.add(brief_pmid)
    save_sent_pmids(SENT_DB_PATH, sent_pmids)
    print(f"Updated sent_pmids.json with {deep_pmid}, {brief_pmid}. Done!")


if __name__ == "__main__":
    main()

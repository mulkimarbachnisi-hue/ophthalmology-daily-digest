import os
import smtplib
from email.header import Header
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import List
import markdown


def markdown_to_styled_html(md_text: str, date_str: str) -> str:
    body_html = markdown.markdown(
        md_text,
        extensions=["extra", "nl2br", "sane_lists"],
    )
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<style>
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
    line-height: 1.75;
    color: #1f2937;
    background-color: #f8fafc;
    margin: 0;
    padding: 16px;
  }}
  .container {{
    max-width: 760px;
    margin: 0 auto;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 28px 32px;
  }}
  .banner {{
    background: linear-gradient(135deg, #0f172a, #1e3a8a);
    color: #ffffff;
    padding: 16px 20px;
    border-radius: 10px;
    margin-bottom: 24px;
  }}
  .banner h1 {{
    margin: 0;
    font-size: 20px;
    font-weight: 600;
  }}
  .banner p {{
    margin: 6px 0 0;
    font-size: 13px;
    color: #cbd5e1;
  }}
  h2 {{
    color: #0f172a;
    border-bottom: 2px solid #e2e8f0;
    padding-bottom: 6px;
    margin-top: 26px;
    font-size: 18px;
  }}
  h3 {{
    color: #1e40af;
    margin-top: 20px;
    font-size: 16px;
  }}
  blockquote {{
    border-left: 4px solid #3b82f6;
    background: #eff6ff;
    margin: 12px 0;
    padding: 10px 14px;
    color: #1e293b;
    border-radius: 0 6px 6px 0;
  }}
  code {{
    background: #f1f5f9;
    padding: 2px 6px;
    border-radius: 4px;
    font-size: 13px;
    color: #0f172a;
  }}
  a {{
    color: #2563eb;
    text-decoration: none;
  }}
  hr {{
    border: none;
    border-top: 1px solid #e2e8f0;
    margin: 20px 0;
  }}
  .audio-note {{
    margin-top: 24px;
    padding: 12px 16px;
    background: #f0fdf4;
    border: 1px solid #bbf7d0;
    border-radius: 8px;
    font-size: 13px;
    color: #166534;
  }}
</style>
</head>
<body>
  <div class="container">
    <div class="banner">
      <h1>👁️ 每日眼科文献精选与医学英语精读</h1>
      <p>{date_str} · PubMed 实时核验 · 附美音 / 英音真人神经语音 MP3 附件</p>
    </div>
    {body_html}
    <div class="audio-note">
      🎙️ <strong>发音跟读提示</strong>：本邮件附件已包含今日金句与核心眼科术语的 <strong>US 美音（AndrewNeural）</strong> 与 <strong>UK 英音（SoniaNeural）</strong> 真人神经语音 MP3，手机端可直接点开跟读。
    </div>
  </div>
</body>
</html>
"""


def send_qq_email(subject: str, md_body: str, date_str: str, attachment_paths: List[str]) -> None:
    qq_email = os.environ["QQ_EMAIL"].strip()
    qq_auth_code = os.environ["QQ_SMTP_AUTH_CODE"].strip()
    recipient = os.environ.get("RECIPIENT_EMAIL", "llx@jsiec.org").strip()

    msg = MIMEMultipart("mixed")
    msg["From"] = f"Ophthalmology Daily Digest <{qq_email}>"
    msg["To"] = recipient
    msg["Subject"] = Header(subject, "utf-8")

    html_content = markdown_to_styled_html(md_body, date_str)
    msg.attach(MIMEText(html_content, "html", "utf-8"))

    for path in attachment_paths:
        if not os.path.exists(path):
            continue
        filename = os.path.basename(path)
        with open(path, "rb") as f:
            part = MIMEApplication(f.read(), _subtype="mpeg")
            part.add_header("Content-Disposition", "attachment", filename=filename)
            msg.attach(part)

    with smtplib.SMTP_SSL("smtp.qq.com", 465, timeout=30) as server:
        server.login(qq_email, qq_auth_code)
        server.sendmail(qq_email, [recipient], msg.as_string())
    print(f"Email successfully delivered to {recipient} with {len(attachment_paths)} MP3 attachments.")

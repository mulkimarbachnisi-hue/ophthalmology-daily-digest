import os
import smtplib
from email.header import Header
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import markdown


def markdown_to_styled_html(md_text: str, date_str: str, reader_url: str, archive_url: str) -> str:
    body_html = markdown.markdown(
        md_text,
        extensions=["extra", "nl2br", "sane_lists"],
    )
    cta_block = ""
    if reader_url:
        cta_block = f"""
    <div class="cta-box">
      <div class="cta-title">🎙️ 今日交互式逐句发音跟读网页已生成</div>
      <div class="cta-desc">每句原文金句与核心眼科术语均配有独立点击按钮，支持 US 美音 / UK 英音切换、0.75x–1.0x 原调变速与单句循环跟读。</div>
      <a class="cta-btn" href="{reader_url}" target="_blank">▶ 点击打开今日逐句发音精读页</a>
      <a class="cta-sub" href="{archive_url}" target="_blank">查看往期归档 →</a>
    </div>
"""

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
    margin-bottom: 18px;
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
  .cta-box {{
    background: #eff6ff;
    border: 1px solid #bfdbfe;
    border-radius: 10px;
    padding: 16px 18px;
    margin-bottom: 22px;
  }}
  .cta-title {{
    font-size: 15px;
    font-weight: 600;
    color: #1e3a8a;
  }}
  .cta-desc {{
    font-size: 13px;
    color: #334155;
    margin: 6px 0 12px;
  }}
  .cta-btn {{
    display: inline-block;
    background: #2563eb;
    color: #ffffff !important;
    text-decoration: none;
    font-size: 14px;
    font-weight: 600;
    padding: 9px 18px;
    border-radius: 8px;
    margin-right: 12px;
  }}
  .cta-sub {{
    display: inline-block;
    color: #2563eb !important;
    text-decoration: none;
    font-size: 13px;
    font-weight: 500;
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
</style>
</head>
<body>
  <div class="container">
    <div class="banner">
      <h1>👁️ 每日眼科文献精选与医学英语精读</h1>
      <p>{date_str} · PubMed 实时核验 · 附专属逐句点击发音网页</p>
    </div>
    {cta_block}
    {body_html}
  </div>
</body>
</html>
"""


def send_qq_email(
    subject: str,
    md_body: str,
    date_str: str,
    reader_url: str,
    archive_url: str,
) -> None:
    qq_email = os.environ["QQ_EMAIL"].strip()
    qq_auth_code = os.environ["QQ_SMTP_AUTH_CODE"].strip()
    recipient = os.environ["RECIPIENT_EMAIL"].strip()

    msg = MIMEMultipart("alternative")
    msg["From"] = f"Ophthalmology Daily Digest <{qq_email}>"
    msg["To"] = recipient
    msg["Subject"] = Header(subject, "utf-8")

    html_content = markdown_to_styled_html(md_body, date_str, reader_url, archive_url)
    msg.attach(MIMEText(html_content, "html", "utf-8"))

    with smtplib.SMTP_SSL("smtp.qq.com", 465, timeout=30) as server:
        server.login(qq_email, qq_auth_code)
        server.sendmail(qq_email, [recipient], msg.as_string())
    print(f"Email successfully delivered with interactive reader link: {reader_url}")

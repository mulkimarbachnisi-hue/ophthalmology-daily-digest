# 👁️ Daily Ophthalmology Literature Digest（云端定时 + 逐句发音网页版）

每天北京时间 **20:30** 由 **GitHub Actions** 在云端自动运行：
1. 实时调用官方 **NCBI PubMed E-utilities API** 检索顶级眼科期刊并强制去重（零幻觉）。
2. 调用 **Gemini API** 生成面向眼科硕博研究生/主治医师的 1 篇深度精读 + 1 篇核心速览。
3. 为每一句原文金句与每一个核心眼科术语分别合成 **US 美音** 与 **UK 英音** MP3，自动构建移动端友好的 **GitHub Pages 交互式逐句发音精读网页** 与 **往期归档目录**。
4. 通过 **QQ 邮箱 SMTP** 自动投递精美排版 HTML 邮件（顶部带一键打开逐句发音网页的按钮）。

## Repository Secrets 配置
在 `Settings → Secrets and variables → Actions` 中配置：
- `GEMINI_API_KEY`
- `QQ_EMAIL`
- `QQ_SMTP_AUTH_CODE`
- `RECIPIENT_EMAIL`

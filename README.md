# 👁️ Daily Ophthalmology Literature Digest（云端定时版）

每天北京时间 **20:30** 由 **GitHub Actions** 在云端自动运行（电脑完全关机、退出 Antigravity 也能准时收到）：
1. 实时调用官方 **NCBI PubMed E-utilities API** 检索顶级眼科期刊（*Ophthalmology*, *JAMA Ophthalmology*, *Ophthalmology Retina*, *AJO*, *BJO*, *IOVS*, *PRER*, *Survey of Ophthalmology*, *NEJM/Lancet/JAMA/Nature Medicine*），强制去重并锁死真实 PMID/DOI（零幻觉）。
2. 调用 **Gemini API** 生成面向眼科硕博研究生/主治医师的 1 篇深度精读 + 1 篇核心速览。
3. 调用 **Microsoft Edge Neural TTS (`edge-tts`)** 合成播音级 **US 美音（AndrewNeural）** 与 **UK 英音（SoniaNeural）** 两份 MP3 音频附件。
4. 通过 **QQ 邮箱 SMTP** 自动投递精美排版 HTML 邮件（附 MP3 音频附件）至 **`llx@jsiec.org`**。

---

## 5 分钟完成云端上线

### 第 1 步：准备 2 个密钥
1. **Gemini API Key**：打开 [Google AI Studio](https://aistudio.google.com/apikey) 免费创建一个 API Key。
2. **QQ 邮箱 SMTP 授权码**：登录网页版 QQ 邮箱 → `设置` → `账户` → 向下找到 `POP3/IMAP/SMTP/Exchange/CardDAV/CalDAV 服务` → 开启 **POP3/SMTP 服务** → 按提示生成 **16 位授权码**（注意：不是 QQ 登录密码）。

### 第 2 步：上传到您的 GitHub 仓库（建议设为 Private 私有仓库）
在 GitHub 新建一个私有仓库（例如 `ophthalmology-daily-digest`），将本项目推送上去：
```bash
git init
git add .
git commit -m "init: cloud daily ophthalmology digest"
git branch -M main
git remote add origin https://github.com/<你的用户名>/ophthalmology-daily-digest.git
git push -u origin main
```

### 第 3 步：在 GitHub 仓库配置 Secrets
打开仓库页面 → `Settings` → `Secrets and variables` → `Actions` → `New repository secret`，添加以下 3 项：

| Name | Value |
| :--- | :--- |
| `GEMINI_API_KEY` | 你的 Gemini API Key |
| `QQ_EMAIL` | 你的发件 QQ 邮箱（例如 `123456@qq.com`） |
| `QQ_SMTP_AUTH_CODE` | 你的 QQ 邮箱 16 位 SMTP 授权码 |

> 收件邮箱已默认配置为 `llx@jsiec.org`。如需更换，可在 `Variables` 中新增 `RECIPIENT_EMAIL`。

### 第 4 步：立即测试投送一封！
打开仓库页面 → `Actions` → 左侧点击 **`Daily Ophthalmology Literature Digest`** → 点击右侧 **`Run workflow`** → 约 1 分钟后即可在 `llx@jsiec.org` 收到第一封带美音/英音 MP3 附件的眼科精选邮件！

# 伴梦考研调剂大数据 Agent Skill

把 **伴梦考研调剂大数据（2020–2026 真实调剂录取、复试与官方调剂公告统计）** 一键接入你的 AI 智能体（OpenClaw / Claude Code / Cursor / Codex / Trae / Antigravity 等）。

安装后无需配置复杂参数，只需把官网拿到的 `API Key` 发给你的智能体，就可以直接用自然语言做考研调剂规划。

---

## 两步上手（小白也能用）

### 第 1 步：安装本 Skill
在支持 Skill 的 AI 客户端中，直接输入本仓库的 GitHub 地址安装；或使用命令行：
```bash
# 示例（以你的 Agent 实际安装命令为准）
npx skills add banmengzx/banmeng-kaoyan-adjust-skill
```
仓库地址：[https://github.com/banmengzx/banmeng-kaoyan-adjust-skill](https://github.com/banmengzx/banmeng-kaoyan-adjust-skill)
也可以直接将本仓库下载到你的 Agent 技能目录（如 `~/.agents/skills/banmeng-kaoyan-adjust`）。

### 第 2 步：把 API Key 发给智能体
1. 打开伴梦考研调剂官网：[http://tiaoji.banmengzx.com](http://tiaoji.banmengzx.com) 并登录；
2. 点击页面右上角 **`AI / API Key`**，复制你的专属密钥（以 `bm_sk_` 开头）；
3. 直接在聊天框里把 Key 发给你的智能体（只需发一次，智能体会自动保存到你本机的 `~/.banmeng_adjust_key`，不会上传到任何公开仓库）。

---

## 直接抄就能用的提问示例

- **综合调剂规划**：
  > 我预估总分 260 分，一志愿报考西南交通大学计算机科学与技术（全日制），优先考虑四川、重庆或 B 区，帮我看看往年学长都调去了哪里，并按冲/稳/保推荐调剂院校。
- **单校历年深挖**：
  > 帮我查一下昆明学院信息工程学院电子信息（085400）最近几年的调剂录取人数、复试人数、分数分布和历年调剂公告要求。
- **跨专业调剂评估**：
  > 我考的是 081200 计算机学硕，275 分，数一英一，可以跨调哪些相近专硕？哪些学校对 211 一志愿比较友好？

---

## 隐私与额度说明
- **零个人隐私泄露**：接口仅返回聚合统计数据与冲/稳/保推荐，不输出考生个人明细；每条推荐均附带伴梦官网详情页链接，点击可回官网查看完整历史名单。
- **额度同步**：API Key 每日免费/会员查询额度与官网账号权益同步，且独立计数，不占用官网网页端额度；`resolve`（院校/专业解析）不消耗额度。
- **密钥安全**：请勿将自己的 `bm_sk_` 密钥分享给他人；如不慎泄露，可随时在官网点击「重置 API Key」，旧密钥立即失效。

---

## 本地联调说明（仅开发者）
脚本默认连接 `http://api.banmengzx.com`。本地开发测试时可临时指定环境变量：
```powershell
$env:BANMENG_API_BASE="http://127.0.0.1"
python scripts/banmeng_adjust.py resolve --school "西南交通大学" --major "计算机科学与技术"
```

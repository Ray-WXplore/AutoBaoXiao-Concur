# AutoBaoXiao v0.2.3 · 先用虚构数据试跑

请先读 00-免责声明.txt。首次试用不用登录公司系统、连接手机或提供票据。

## 1　只装一个版本

Windows 请先右键完整试用包，选择「全部解压」。旧版用户先保留原包和私有配置。若公司限制安装，请留在文字演示。

- **腾讯 WorkBuddy**　从“专家·技能·连接器 → 技能 → 添加技能 → 上传技能”选择文件名含 workbuddy 的内层 ZIP。见 [官方技能说明](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)。先试默认 Auto。导入后做本地示例时需允许技能读取自身文件，不能停在仅问答模式。
- **千问办公**　解压文件名含 standard 的内层 ZIP。按 [官方说明](https://docs.qwenwork.cn/features/skills) 在“扩展 → 技能 → 安装技能”导入入口和配套文件，或将整份 auto-baoxiao 文件夹放入本机技能目录。先试标准档。
- **Codex**　将标准包解压后的 auto-baoxiao 目录放入本人的技能目录，默认是 ~/.agents/skills/。如已有同名技能，先检查版本。

## 2　把下面一段复制给 AI

> 用 auto-baoxiao v0.2.3 读取随包 demo.json，列出六笔的申请额、个人承担和待核项。不要访问真实资料。若读不到，说明哪一步受阻，先用“餐费 68 元，自费 8 元，缺订单明细”做文字演示。

六笔示例应为拟申请 701.25 元，含公司卡 608.25 元、个人垫付拟收 93 元，另有 41 元待核。只做了文字演示时，说明还没有验证安装。只有聊天功能时，也可解压内层安装包，找到 demo.json，仅复制这份虚构数据给 AI 练习。

## 3　需要手机时再连接

双击 Windows手机连接指南.html，选安卓、iPhone 或鸿蒙。能操作镜像时，先在手机计算器上测试。AI 点不动时，由本人导出指定材料给 AI 核对。不要关闭安全策略。

## 4　开始真实报销

确认单位允许后，打开 [Concur 网页登录](https://www.concursolutions.com/nui/signin) 或单位指定入口。本人输入单位分配的登录名，点下一步，按需选公司 SSO。不要把密码或验证码交给 AI。

> 请先把本批需要的权限集中列成一张表，我一次选完。已同意的范围不要重复问。先确认能读到我指定的报告，不能读就看浏览器排障指南。没有我明确同意不要提交。

在安装包内可打开 `references/browser.md` 查看 Chrome 连接方法。请逐笔复核。助手学到本单位规则后，会提醒保存独立私有补丁。不要将内部资料放进安装包。遇到问题只反馈脱敏文字。

[详细使用手册](https://github.com/Ray-WXplore/AutoBaoXiao-Concur/blob/v0.2.3/docs/usage.md) · 选做模型测评可双击 AutoBaoXiao-quiz-1.html。

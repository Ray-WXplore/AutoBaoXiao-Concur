# AutoBaoXiao · Concur 差旅报销助手

**明天报销就超期了。今天手头所有的工作，都得给几个月前的一顿外卖让路。**

我做了 AutoBaoXiao 这个 AI 报销 Skill，让 AI 参考公司指南和已批单，尤其看看以前[为什么被退回、后来怎么改](skills/auto-baoxiao/references/learn.md)，再帮我找发票、对流水、填 Concur 草稿。碰上要我刷脸的，先放一边，接着办下一笔。

## 复制给你的 AI 助手

**v0.2.3**　点下方文本框右上角复制，发给 Codex、WorkBuddy 或千问办公桌面端。先用虚构数据试跑，无需连手机或登录公司系统。

```text
请帮我安装并试跑 AutoBaoXiao v0.2.3。
https://github.com/Ray-WXplore/AutoBaoXiao-Concur

从该仓库的 v0.2.3 发布页下载适合当前客户端的安装包，保留旧配置。
用随包六笔虚构费用核账，告诉我结果和下一步。不要读取真实资料。
若下载或安装受阻，先用“餐费 68 元，自费 8 元，缺订单明细”演示，
明确说明未完成哪一步，再给我最短的手动步骤。
需要手机时，按机型给连接步骤和官方下载入口。安装连接工具前先问我。
安装和试跑成功后问我是否愿意点 Star，仅在我明确同意且已登录时操作。
```

**AI 打不开链接？** [下载完整试用包](https://github.com/Ray-WXplore/AutoBaoXiao-Concur/releases/download/v0.2.3/AutoBaoXiao-trial-0.2.3.zip)，解压后先看 `先读我.md`。WorkBuddy 导入里面的 `workbuddy` 压缩包，Codex 和千问办公用 `standard` 包。[分步安装](docs/usage.md#安装指南)

**试跑成功的标志**　AI 能读出 6 笔费用，拟申请 **701.25 元**，另有 41 元待核。[核对答案](docs/usage.md#试跑六笔虚构费用)

**准备做真实报销？** [登录 Concur 网页版](https://www.concursolutions.com/nui/signin) · [Codex 看不到已打开的 Chrome](skills/auto-baoxiao/references/browser.md) · [一次选好本批权限](skills/auto-baoxiao/references/session.md)

## 商家没联系上，美团倒是联系上了我

有笔七十多块的外卖一直开不出发票。我授权 AI 去找美团客服补开。后来客服给我打电话，小心翼翼地问，店家实在联系不上了，给我退钱行不行？

我当时就乐了，赶紧回去问 AI，**我就让你要张发票，你到底跟人家说啥了？**

最后，发票还是少一张，美团余额倒是多了一笔。可当初刷的是公司卡，卡上没收到退款。我们把这笔从报销草稿里移了出来，保留原始流水，我自己处理还款。

## 还有哪些事可以交给 AI？

- **明明选了发票和行程单，为什么只传上去一张？** 让 AI 先[按清单找票](skills/auto-baoxiao/references/evidence.md)，保存后再[逐页核对](skills/auto-baoxiao/references/system.md)。页数刚好也要看内容，免得传了两遍发票，漏了行程单。
- **外卖花了两百多，发票怎么只有几块钱？** 另一次，拿到的票只开了配送费。让 AI 对照[点餐明细](skills/auto-baoxiao/references/meals.md)，算出还缺多少餐费没开票。
- **一张滴滴发票，Concur 里却有好几笔。** 让 AI 按[行程单](skills/auto-baoxiao/references/rides.md)逐笔匹配，看看哪趟漏了、哪趟已经报过。
- **上次住酒店，财务让我补了个什么来着？** 让 AI 翻翻已审批的旧单，对照现行指南，列清[发票、水单和预订记录](skills/auto-baoxiao/references/stay.md)还缺哪样。

## Windows 怎么连手机？

| 手机 | 首选方式 |
|---|---|
| 安卓 | 查微软「手机连接」有没有「手机屏幕」 |
| iPhone | 试用 GlideX 镜像和蓝牙控制 |
| 鸿蒙 | 支持的华为电脑用多屏协同，其他电脑可传文件 |

[**打开分步指南**](skills/auto-baoxiao/references/windows.md)　或双击试用包里的 `Windows手机连接指南.html`。能操作镜像再试手机计算器。Windows 真机组合仍待验证。连不上就先处理获准的文件和邮件，最后汇总需本人取票的项目。

## 开始报销

[第一次做真实报销](docs/usage.md#第一次做真实报销) · [常见问题](docs/usage.md#常见问题) · [测试记录](docs/validation.md) · [开发与扩展](docs/usage.md#如何扩展)

生成或更新公司规则后，助手会提醒你保存[私有补丁](skills/auto-baoxiao/references/learn.md)。真实资料和补丁请勿上传 GitHub。使用前确认单位允许，提交前本人逐笔复核。

Independent AI skill for Concur Expense reports, Chinese invoices (fapiao), receipt matching and draft review.

## 免责声明

**本项目是独立试用工具，按现状提供，仅供辅助整理、核对和起草。** 作者和贡献者不代表任何雇主、报销平台或 AI 服务商。本项目不提供财务、税务、法律或审计意见，不代替单位审批或正式验票。

- **误差与复核。** 模型可能误读票面、遗漏退款、重复报销、套用过期规则或操作错误的账号。作者和贡献者不保证输出准确、完整、安全、持续可用或符合特定单位要求，也不承诺审批通过或款项到账。请按适用制度与原始凭证核实，存疑时咨询所在单位财务。
- **数据与权限。** 本地评分页和核账脚本可离线运行。AI 客户端、模型、插件和云服务可能向第三方传输或留存输入、附件及屏幕内容。请先确认资料处理权限、服务条款和保密要求，按需脱敏。未经许可不要接入真实数据，不向助手提供密码、验证码或完整银行卡信息。
- **真实操作。** 使用者负责决定授权范围，核实业务真实性及最终申报内容。发信、开票、红冲、补单、付款和提交可能产生实际费用或不可逆后果。操作前请核对对象和金额，保留原件与记录。提示词无法保证阻止误操作，请同时限制客户端权限。
- **责任限制。** 在适用法律允许的最大范围内，作者和贡献者对因使用或无法使用本项目而产生的损失不承担赔偿责任，包括报销被拒、逾期、重复扣费、数据丢失或泄露等。**本声明不排除或限制依法不得免除或限制的责任。**

## 试用反馈

请用[指南末尾的模板](skills/auto-baoxiao/references/windows.md)描述卡在哪一步，只发脱敏文字，不发真实票据或工作截图。

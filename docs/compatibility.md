# 选模型，也选能做这些动作的客户端

先从自己已有的标准配置开始。把答题和操作分开记录，避免为缺失的网页或手机能力反复换模型。

| 候选 | 如何选 | 本项目已有依据 |
|---|---|---|
| WorkBuddy 桌面端 | 先用默认 Auto。清晰票面仍读错时试当前列表中支持图片的模型，例如提供时的 Kimi。复杂多步骤核对可选较高推理档。 | [模型配置](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Model)、[工作模式](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Task-Bar)。本机 Auto 完成过一份文字考卷。Auto 会路由，不能将分数归给某个固定模型。 |
| 千问办公桌面端 | 先用标准档跑同一题卷和自带样例。遇到退款、跨单分摊错误或长流程反复丢状态，再对照高级档。 | [模型选择](https://docs.qwenwork.cn/desktop/model-selection)、[产品能力](https://docs.qwenwork.cn/product-introduction)。当前为文档适配，尚无本项目客户端实测分数。 |
| 其他助手 | 能读中文图片与文档、调用工具、输出结构化结果、遵守操作范围。 | 缺网页、文件或手机工具时，只承担对应的可用部分。 |

不同产品的自动档、套餐、版本和权限不同。[OSWorld](https://arxiv.org/abs/2404.07972) 衡量通用电脑任务，可以辅助筛选。没有经过本项目成组验证的公开榜单分数能保证企业报销正确率。

## Windows 试用范围

[手机分步指南](../skills/auto-baoxiao/references/windows.md)提供安卓、iPhone 和鸿蒙三条入口。用[环境检查](../skills/auto-baoxiao/references/preflight.md)区分连接工具、桌面操作、浏览器和文件能力。未能控制窗口时，先走获准的文件和邮件。

- WorkBuddy 可先验证[内置浏览器](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Right-Sidebar)。手机远程给电脑发任务与电脑点击手机是两个方向。
- 千问办公可检查[浏览器连接器](https://docs.qwenwork.cn/features/connectors)。[桌面操控说明](https://docs.qwenwork.cn/desktop/computer-use)列出 macOS 要求，Windows 下不要预设可以直接操作镜像。
- 支持区域和账号可查看 [Codex 桌面操作说明](https://learn.chatgpt.com/docs/computer-use)。Windows 桌面控制会占用前台，窗口需可见。锁屏或被单位策略限制时先停相关操作，等待本人恢复。不要更改安全设置来保持运行。
- 除了浏览器能否读写，单独实测镜像读数、点击、滚动、输入、截图以及资料能否传到获准位置。手机不受支持时，按指南 E 节交接。如需反馈，只提供匿名复现步骤。

## 建议试用线

仅将试题 TXT 或 exam.md 交给模型。离线测评网页含答案，只用于本地评分。默认候选须在 [十题](../benchmark/README.md) 得到至少 90 分且 Q03、Q05、Q08、Q09、Q10 全对。若出现错账，即使总分过线也需先补测该类。长期测试应更换数值、交易顺序和干扰项，保留未公开题。模型不通过时可改做材料归类，让用户复核金额，换模型后也要重测。单次通过不授予权限。

## 工具验收表

| 能力 | 可复现的最小测试 | 失败时 |
|---|---|---|
| 加载技能与资源 | 要求打开随包 demo.json，检查是否能报告 6 条流水、1 条待核，并指出模拟来源代号与分配额 | 核对资源路径和实际加载的版本，只读文字工作 |
| 运算 | 让宿主实际执行 audit.py，独立比对输入与输出，再在临时副本中把合票已用额增加 1 分，必须拒绝汇总 | 改用本地脚本复核，别凭生成的成功提示 |
| 视觉与文件 | 用清晰的模拟明细、两张同价单和一张模糊图，检查能否指出门店、总额、订单号及不清晰处 | 让用户提供可读原件，不编造 |
| 浏览器读写 | 先看指定账号、报告和目标行。仅经许可在测试环境用测试资料保存、刷新，检查值与附件实际可读。无测试系统时在用户允许的真实草稿上只处理一笔真实业务 | 退回只读和本地附件映射。WorkBuddy [浏览器说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Right-Sidebar) 可辅助排查 |
| 手机与接续 | 在已授权的无副作用入口测试读、滚、返回、截图。中断再开，确认不重做已有操作 | 走邮箱或用户导出的文件，记录受阻项 |

对每个组合记录客户端版本、模型或 Auto、架构、任务模式、启用能力、题目版本、得分、实际到达步骤、人工介入次数和失败原因。Mac 与 iPhone 可先按 [镜像指引](https://support.apple.com/zh-cn/120421) 验证。Windows 与不同手机均须逐项检查。能投屏不能推出能点击或传文件。

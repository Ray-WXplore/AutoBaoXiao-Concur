# AutoBaoXiao  ·  中文差旅报销助手

**0.1.0 公开试用版**　面向具备文档理解、工具调用和多步核对能力的办公智能体。把公务卡、垫付记录、发票和订单明细一一对上，给出能填的草稿与还缺什么。主要实践路径为 SAP Concur、浏览器、邮箱及可选的 Mac 与 iPhone 镜像。

[**下载完整试用包**](https://github.com/chenruibai97-star/AutoBaoXiao/releases/download/v0.1.0/AutoBaoXiao-trial-0.1.0.zip)　·　[WorkBuddy 安装包](https://github.com/chenruibai97-star/AutoBaoXiao/releases/download/v0.1.0/auto-baoxiao-workbuddy-0.1.0.zip)　·　[千问办公 / 标准包](https://github.com/chenruibai97-star/AutoBaoXiao/releases/download/v0.1.0/auto-baoxiao-standard-0.1.0.zip)

首次体验请使用虚构示例。试用包中的测评页可以在本地运行，**无需真实发票、公司账号或 Python**。正式使用前请确认所在组织允许通过所选客户端处理报销资料。

## 五分钟试用

给同事试用时，解压 AutoBaoXiao-trial-0.1.0.zip 并打开其中的 [先读我](docs/start.md)。只把选定的内层技能包交给客户端。外层试用包包含本地评分页，不可作为技能直接导入。

1. 按下表安装一个包。在空白任务里先用虚构数据，不挂载票据目录。遵守所在组织对第三方 AI 和数据处理的规定。
2. 发送下方第一条示例。比对系统回读金额、拟收金额和待核金额。
3. 在计划使用的模型上做 [十道报销题](benchmark/exam.md)，也可打开 dist 目录下构建出的 AutoBaoXiao-quiz-1.html 离线测评页。建议至少 90 分且五道关键题全对，才进入带人工复核的草稿试用。这个项目自定的试用线尚未做统计校准。
4. 用 [环境检查表](docs/compatibility.md) 分项验证。先让模型只读一份获准的历史单，实际写入前核对对象和授权。一次只验证一笔，不向真实系统录入模拟账。

> 用 auto-baoxiao 只核对技能自带的 demo.json。逐项告诉我已回读、待录、待核和排除各多少钱，个人能收回多少，别访问邮箱和报销系统。

本例已回读 60.00 元，材料齐待录 641.25 元，两者合计 701.25 元。其中公司卡 608.25 元，个人垫付拟收 93.00 元。个人自费 26.00 元，待核 41.00 元，排除一笔已在原单处理的退款 −12.00 元，六笔流水净额 756.25 元。

### 安装选择

| 使用环境 | 用哪个包 | 怎么开始 |
|---|---|---|
| 腾讯 WorkBuddy 桌面端 | `auto-baoxiao-workbuddy-0.1.0.zip` | 进入“专家·技能·连接器 → 技能 → 添加技能 → 上传技能”，选 ZIP。检查已安装列表，确认本机可以读取关联资源。参阅 [技能帮助](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market) 和 [技能包规范](https://open.workbuddy.cn/docs/skill)。 |
| 千问办公桌面端 | `auto-baoxiao-standard-0.1.0.zip` | 先解压。参考 [千问技能帮助](https://docs.qwenwork.cn/features/skills) 使用“扩展 → 技能 → 安装技能”导入入口及配套文件，也可把整个 auto-baoxiao 文件夹放入本机 `~/.qwenworkcn/skills/`。输入 / 查看。 |
| Codex 等支持本地技能的助手 | 标准包 | 解压后保留完整目录层级，放入宿主认可的技能位置。Codex 默认可用 `~/.codex/skills/auto-baoxiao/`。已有同名目录先比较版本，勿覆盖用户定制内容。 |

只需要理解规则时可以纯文本运行。金额脚本另需 Python 3.9+，只使用标准库。安装包自身不包含登录程序、联网代码或自动提交程序，实际邮箱、浏览器和手机交互依赖宿主的工具及权限。两种安装包均已解压并测试示例脚本，尚未完成两款客户端的安装及真实报销联调。

## 实际使用

**第一次使用**

> 使用 auto-baoxiao，只读我指定的报销指南和最近同类型已审批单。告诉我哪些材料需要补、税票字段怎么选、谁按什么角色审批，把有明确规定和只在历史中观察到的做法分开。整理成一个本地规则补丁，暂不写入报销系统。

**做一批草稿**

> 只办理这份报告。先列出已匹配、待补票、可能重复和个人承担的项目，按类别集中列出要我确认的授权。遇到缺件先做其他行。只有我确认的操作才执行，保存后重新打开逐笔检查，不提交。

**继续上次工作**

> 根据我指定的交接记录，比较线上现状和上次基线。先查上次结果未知和我后来改过的项目，避免再发送、再开票或再上传。只汇总仍需我决定的部分。

## 如何扩展

- [核心指令](skills/auto-baoxiao/SKILL.md) 保留流程和决策边界。各费用类型、客户端操作和故障处理放在独立指南中，用到再读。
- [学习指南](skills/auto-baoxiao/references/learn.md) 支持按公司、团队和个人分层。公司指南、补丁、真实发票、名单和授权记录保存在安装目录与项目目录以外，不能打进公开包。
- [本地台账说明](skills/auto-baoxiao/references/ledger.md) 介绍按分核账、查重和共享票分配。脚本只能检查录入数据的内部一致性。
- 社区贡献请提供平台、系统及应用版本、能力范围、虚构复现步骤和验证结果。优先补一条具体失败路径、一个测试或一篇设备指引。不要贴真实凭证、业务合同、内部制度、浏览器历史、授权码或未经处理的截图。未经实测的组合请标明。

## 本地构建

在项目根目录运行以下命令。评分器与答案独立于安装包。构建只纳入白名单中的文件，输出到 dist。打包前请人工检查是否误放真实资料。

```sh
python3 -B -m unittest discover -s tests
python3 -B -m unittest discover -s benchmark
python3 -B build.py
# 可选，有 Node.js 时验证网页评分逻辑
node tests/quiz.test.js
```

[试用记录与已知限制](docs/validation.md) · [模型与设备选择](docs/compatibility.md) · [试卷与评分器](benchmark/README.md)

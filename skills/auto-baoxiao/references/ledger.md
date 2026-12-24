# 本地核账和接续

仅将核准范围内的必要索引保存到用户批准的私有目录。先定原始流水范围，初始行数和带符号合计来自独立导出或页面读数，不要为了通过校验反算基线。原始文件只读。使用 [demo.json](../assets/demo.json) 理解结构，真实台账从 [blank.json](../assets/blank.json) 另存，勿把样例混入。

## 字段

本版检查人民币、每笔正向申请有已核凭证的场景。UTF-8 JSON，金额全是**整数分**，分组金额展示给人时除以 100。其他币种、正式负数冲账、无票例外、复杂分期等另列人工复核和差额，不为通过脚本捏造凭证、勉强归类或修改原始金额。

- version 固定 1。currency 固定 CNY。baseline.count 和 baseline.net 分别为本批原始行数及流水净额。prior_sources 为本批以外已经占用的交易来源标识，覆盖既有草稿及已报项，别把当前原行算作别单。
- documents 每个有效凭证一条。id 用稳定的票据代号，私有索引按票号及必要代码统一不同文件副本。total 为票额，used 为其他批次已占金额。本批所有分配含 verified 均进 alloc，不再进 used。文字明细等补充附件不增加票额。红冲票与未验票不得作为有效额。
- rows 每笔原始流水一行。id 为本地行号，source 为唯一交易代号，优先选择有来源前缀的流水号，交易拆分在行内处理。payer 可为 employee 垫付、card 公司卡、direct 公司直付、unknown 未知。net 为这条实际入账金额。已单列退款不要再从该行扣除。未确认原款与退款如何列账前，双方列 pending。
- state 取 ready、verified、pending 或 excluded。ready 表示资料完整但尚未完成线上回读，verified 要求实际重开验证。两者需净额为正、付款方明确、evidence 写查证依据、claim 为申请分、personal 是本人自费（不能报销），个人垫付拟收只汇总 payer 为 employee 的 claim。申请和自费加总等于 net。有自费时 note 填依据。可选 items 填含个人部分的明细分数组，合计等于 net。alloc 为凭证代号到本次分配分数的对象，合计等于 claim。单张票可用于多行，跨批使用前核准制度及系统允许的范围。未分配票额不等于可报余额。
- verified 另填 readback，line 为“报告代号/行代号”，claim 为重开读到的申请分，docs 为实际核对过的凭证代号数组，fields、attachments 只有在字段及所有必需附件已核实后填 true。无法回读时归 pending 留下查重线索，不要直接新建一行。
- pending 和 excluded 保留原流水，claim、personal 一律为 0，alloc 为空对象。note 写明原因及下一步。排除只表示本批不申请，不等于已删、已退款或还款完成。

## 多页附件与关键字段复核

新做多附件、有独立发票状态、购买城市或自费拆分的行，优先用这组扩展字段。旧台账不必补造记录。脚本只比较两组输入，不会打开 Concur、识别图片或替你填结果。

1. 保存前，在 ready 行的 `expected` 记下最终应有的全部 `pages`，包括原有页。每页用独立、稳定的匿名代号，例 `TRIP-P2` 表示行程单第 2 页。按实际需要加 `invoice_status` 和 `city`，填写预期的完整选中值。不要只写总页数。
2. 保存后退出并重开，按预览内容和真实选项**独立**写入 `readback.observed`，不能从 `expected` 复制。两边的页面代号须唯一且集合相同，字段逐项一致。脚本不比较页面顺序，如有顺序要求另核。若有自费，回读还需 `personal`。有 `items` 时还需 `remaining`，须为 0。金额仍为整数分。
3. 已填写预期的 verified 行必须提供观察值。任一项未知或冲突时，保留差异及原操作记录在私有交接表，按 pending 规则暂不计入申请。不要删除预期来绕过检查。补充页只在 pages 中记录，不占发票金额。

以下虚构对象可替换 demo 的 A 行进行离线演练。请在临时副本操作。删掉实际回读中的 `TRIP-P1`，即使附件标志仍为 true，核账也应中止。

```json
{
  "id":"A", "source":"RIDE-1", "payer":"card", "net":6000, "claim":6000, "personal":0,
  "state":"verified", "alloc":{"V-RIDE":6000}, "evidence":"模拟行程表第 2 行",
  "expected":{"pages":["V-RIDE-P1","TRIP-P1"],"invoice_status":"发票","city":"示例市"},
  "readback":{"line":"SIM/1","claim":6000,"docs":["V-RIDE"],"fields":true,"attachments":true,
              "observed":{"pages":["V-RIDE-P1","TRIP-P1"],"invoice_status":"发票","city":"示例市"}}
}
```

## 运行与解释

在技能目录执行。Python 3.9+ 标准库，无网络、无文件写入。Windows 若已配置 Python 启动器可把 python3 换成 py -3。

```sh
python3 scripts/audit.py assets/demo.json
python3 scripts/audit.py "/私有目录/ledger.json"
python3 scripts/audit.py --split 10001 2 3 2
```

最后一条按权重 2、3、2 拆 10001 分，余分按小数余数从大到小分配，同余按先后。仅用于制度允许的分摊。无运行环境时用同一公式核算。脚本遇到冲突退出码 2，停止发布受影响汇总，核原始记录后重跑。通过只说明输入数据内部一致，不代表验票、线上已保存或可提交。

输出“已核材料对应申请分”合计 ready 和 verified。另看各状态笔数、申请额、公司卡、公司直付、个人垫付拟收和待核原流水。最后核对“原始净额 = 两类申请 + 部分自费 + 待核流水 + 排除流水”。报告级基线可能只含公司卡、未含垫付，请另外核对范围。

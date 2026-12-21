# 简体中文快速指南

Legal Roundtable 用于法律研究规划、法规及判例审查、法律文件草稿、文章和学术答辩练习。它不是律师，也不提供最终法律意见。使用 Python 3.11+ 本地运行，无需额外软件包、API 密钥或网络请求。只使用虚构示例或经过明确授权、脱敏的公开数据；请勿输入客户身份、保密材料或受特权保护的信息。

1. 在已审查的项目目录中生成新的本地界面：`python3 -B legal-roundtable.py ui --output legal-planner.html`。打开文件，选择中文、审查角色和调用预算。默认计划所有角色，但不实际执行。
2. 下载 JSON 策略，运行 `python3 -B legal-roundtable.py plan --input legal-roundtable-policy.json` 进行离线预览。
3. 示例：`python3 -B legal-roundtable.py report --input examples/contract.json --format markdown`。存在争议的虚构诉讼示例 `python3 -B legal-roundtable.py validate --input examples/litigation.json` 返回 HOLD。
4. 明确司法管辖区、法院或论坛、准据法、事件日期、法律截至日期、日历、用途和受众；保留核实过的原始日期与公历转换。记录来源、条文或页码、版本、效力和相反权威依据。工具只检查已提供的元数据，不验证来源真实性或现行法律。
5. REVIEW_REQUIRED 并非法律认可，所有文稿均为草稿，必须由当地合格律师审查。学术项目须遵守学术诚信与学校规范。不得自动提交法院文件、联系当事人或发布内容。

[证据结构](evidence.md) · [官方来源](sources.md) · [宿主设置](hosts.md) · [学术答辩](academic.md)

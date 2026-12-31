# Results Writing · V2.1.3

用 Codex 撰写、比较和核对中英文科研论文的 Results。尤其适合植物、土壤、微生物与环境研究，支持多组学、跨层级证据与 Meta 分析。

A Codex skill for drafting, revising and checking scientific Results in English and Chinese.

## 安装

**从 GitHub 安装**　把下面这句话发给 Codex。

> 请从 GitHub 仓库 `kanhuang4-create/results-writing` 安装子目录 `results-writing` 中的技能，供我的所有项目使用。

**手动安装**　下载[正式安装包](Results_Writing_Skill_V2.1.3.zip)，解压后把整个 `results-writing` 文件夹放到个人技能目录。默认路径为 `~/.codex/skills/results-writing/SKILL.md`。如果设置了 `CODEX_HOME`，使用其下的 `skills` 目录。只供一个项目使用时，可改放在项目的 `.agents/skills/` 下。

两种方式任选其一。升级前先把旧版移到技能目录之外备份，避免同名副本。安装后在新对话里输入 `$results-writing` 即可调用。若列表尚未更新，重启 Codex 后再试。

## 日常使用

随任务附上可用的图表、图注、统计结果或源表，并指出采用的版本和比较基准。

- **写作**　`$results-writing 围绕所附科学问题写一个英文 Results 小节。保留关键验证的效应量及图号，只交正文。`
- **比较**　`$results-writing 比较两版，指出改变科学判断的删改及需要恢复的证据，先不合稿。`
- **压缩**　`$results-writing 将本节压缩至约 250 词，保留对照、关键效应、必要区间和反例。`
- **核查**　`$results-writing 对照图、图注与源表核查数据、统计和图号，列出差异及位置，不改稿。`

默认沿用已报告的结果。需要另算描述量时，明确指定工作表、分组、样本范围、参照、单位及计算内容。例如“授权按表 2 的分组计算各组均值及相对对照的变化率，沿用已有检验”。

安装包只含入口文件和六份按需读取的参考文件。示范中区分了模拟材料和公开研究，不能把案例中的数字移入自己的论文。版本差异见[修改说明](CHANGELOG.md)。

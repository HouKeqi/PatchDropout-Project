# PatchDropout 五人协作约定

本规则适用于整个正式仓库 [HouKeqi/PatchDropout-Project](https://github.com/HouKeqi/PatchDropout-Project)。所有人直接在 `main` 工作。

## 每轮开始前

1. 确认本轮角色和工作范围。运行 `git rev-parse --show-toplevel`、`git remote -v`、`git branch --show-current` 和 `git status -sb`。确认 origin 指向 `https://github.com/HouKeqi/PatchDropout-Project.git`，当前分支是 `main`。
2. 先同步远程最新代码。工作区和暂存区干净时运行 `git fetch origin`、`git merge --ff-only origin/main`。若存在未提交改动、来源不明的暂存内容或未完成的合并，先保留并核查，不能覆盖他人工作。仅因本地有未推送提交而发生分叉时，按下方同步规则处理。
3. 阅读自己目录中的说明。若仓库、角色或文件归属不清，先确认范围再编辑。

## 责任边界

| 角色 | 可写范围 | 主要任务 |
| --- | --- | --- |
| 队长 | `docs/` 及根目录公共文件 | 英文网页、公共约定与最终整合 |
| 组员 2 | 仅 `content/` | 英文论文解读和来源核对 |
| 组员 3 | 仅 `experiments/` | 实验脚本、真实结果与分析 |
| 组员 4 | 仅 `interactive/` | 独立英文演示及测试 |
| 组员 5 | 仅 `materials/` | 方法图及课程报告草稿 |

任何成员都不得擅自修改、移动或删除他人的文件。需要跨目录调整时，请对应负责人处理。最终整合时，队长可以读取所有目录，将核对和调整后的展示成果放入 `docs/`，保留各组员的源文件。

## 提交与同步

- 提交前检查 `git status --short` 和 `git diff`。只用 `git add -- 文件路径` 暂存本轮本人负责的明确文件。禁用 `git add .`、`git add -A`、`git commit -a` 等无差别操作。用 `git diff --cached` 核对全部暂存内容，发现夹带文件就暂停提交。
- 推送前再次执行 `git fetch origin`，用 `git log --oneline --left-right HEAD...origin/main` 核查差异。若只有远程领先，使用 `git merge --ff-only origin/main`。若双方都有新提交，确认本地仅含本人的未推送提交且工作区干净后，可执行 `git rebase origin/main`。
- 无冲突且验证通过后，正常执行 `git push origin main`。若有人抢先推送，重新抓取并按上述步骤同步。禁止强制推送、破坏性重置、清空工作区或删除他人成果。
- 如发生真实冲突，保留冲突文件和当前 Git 操作现场，停止提交和推送，报告 `git status`、冲突路径和涉及的变更。不要自行选择一方覆盖另一方，也不要擅自中止或继续 rebase。

## 内容与过程记录

- 所有网页展示内容必须使用英文，包括图中文字、按钮、提示、报错、替代文本和演示。核对论文出处，区分原论文结论、本组实测与理论估算。禁止编造论文内容、实验数据或验证结果。
- 每人在本人负责的目录中维护 `notes.md`。队长使用 `docs/notes.md`，其他成员使用各自目录的 `notes.md`。随实际工作记录代表性提示词、主要输出、实际检查及修改，未执行的检查如实说明。
- 公开仓库不得提交密码、密钥、令牌、个人学号、联系方式、完整聊天记录等敏感信息。检查截图、日志、笔记、素材及提交内容，先脱敏再提交。个人身份资料仅在仓库外的课程提交材料中处理。

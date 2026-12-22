# PatchDropout 课程报告初稿

## 论文信息与选题理由

论文 *PatchDropout: Economizing Vision Transformers Using Patch Dropout* 由 Yue Liu、Christos Matsoukas、Fredrik Strand、Hossein Azizpour 和 Kevin Smith 撰写，发表于 IEEE/CVF Winter Conference on Applications of Computer Vision（WACV 2023）。本报告的方法说明以论文第 3.1 节和图 3 为依据。[论文原文](https://arxiv.org/pdf/2208.07220) · [会议论文 PDF](https://openaccess.thecvf.com/content/WACV2023/papers/Liu_PatchDropout_Economizing_Vision_Transformers_Using_Patch_Dropout_WACV_2023_paper.pdf) · [作者代码](https://github.com/yueliukth/PatchDropout)

高分辨率图像在 patch 大小固定时会产生更多 token，使自注意力的分数矩阵增大。PatchDropout 用输入端的随机抽样缩短训练序列，可以用小例子讲清位置编码、序列长度和自注意力之间的关系，适合作为课程网页与实验的共同主题。

## 方法与统一示例

将 4×4 网格中的 16 个 patch 按行编号为 1 至 16。每个 patch 转为 token 后，先加上对应的位置编码。训练时对 patch token 随机进行无放回抽样，保留原位置信息。图中展示的一次 50% 保留样例为 1、3、6、8、9、12、14、16。推理时保留全部 16 个 patch token。示例中的 [CLS] 始终保留且不参与抽样，因此训练与推理分别向 Transformer 输入 9 和 17 个 token。[方法图](method.svg)

从全保留切换到训练时保留一半，序列长度由 17 变为 9，单头注意力分数矩阵由 17×17 变为 9×9，元素数由 289 变为 81。这些数值仅描述矩阵规模。实际速度、显存用量和准确率需通过实验测量。

## 五人分工

| 角色 | 计划职责 |
| --- | --- |
| 队长 | 构建英文课程网页，维护公共约定并整合最终材料。 |
| 组员 2 | 编写英文论文解读，核对论文出处。 |
| 组员 3 | 编写实验脚本，整理可复现的实测结果与分析。 |
| 组员 4 | 制作独立英文交互演示并测试。 |
| 组员 5 | 制作原创英文方法图，整理中文课程报告初稿。 |

## 待补与验收

| 内容 | 当前状态及待补材料 |
| --- | --- |
| 网页设计及截图 | 待补最终版的布局与交互说明、网页截图及图注。 |
| 实验结果 | 待验收。补录实际运行环境、实验设置、实测数据与分析。 |
| 各成员实际贡献 | 待各成员确认，按角色补录实际产出与对应提交。 |
| 代表性提示词与修改 | 本轮记录见 [材料笔记](notes.md)。待补其他环节的代表性提示词、实际修改及验收情况。 |
| 最终网页链接 | 待最终整合与发布验收后补入。 |

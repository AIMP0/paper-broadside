# 新主张 · https://arxiv.org/abs/2011.10033

## 一句话标题

Cylinder3D 的 19 类均值为 68.41%，改用榜单卡车分数仍对不上 67.8%

## 一分钟读懂

Cylinder3D 想让电脑从激光雷达扫描的街景中认出道路、卡车和行人。表1用预测与标注的重合程度给19类分别打分，再取平均。照表重算是68.41%，原表写67.8%。数据集榜单把卡车从59.0%记成50.8%，其余18项一样，均值变为67.98%，仍对不上。读者据此比较卡车或总体分数会遇到两套数字。可能混有不同提交的记录，实际成绩仍待原始预测核实。

## 原说法

Cylinder3D 第6页定义总分为所有类别交并比的平均数。SemanticKITTI 测试集表1的 Ours 行列出19类分数，卡车59.0%，总分67.8%。榜单同名行的总分也写67.8%。

## 动手核对

先合计除 truck 之外的18项，得到1240.8。加上表里的59.0，除以19。再改加榜单的50.8，仍除以19。假设分项及总分都四舍五入到一位，两次结果距67.8是否都超过0.1个百分点？

## 核对结果

两次复算为68.4105%和67.9789%，分别高约0.61和0.18个百分点。逐项舍入加上总分舍入最多解释0.1点。仅调整卡车这一格到榜单值，仍无法消除差异。

## 证据边界

这会影响读者复算表格和引用分类分数。可能是记录来自不同版本，或不止一处转录差异。没有原预测，也不能确认两处数据对应同一批输出，不能推断真实成绩或排名。

## 来源定位

https://arxiv.org/pdf/2011.10033v1 第6页表1与评测定义
https://semantic-kitti.org/data/semantic_single.json 2026-12-31 获取，Cylinder3D 的 truck 和 miou
https://github.com/xinge008/Cylinder3D/blob/30a0abb2ca4c657a821a5e9a343934b0789b2365/train_cylinder_asym.py#L103-L113 验证集汇总路径

## 调查记录

### 检验对象

[Cylindrical and Asymmetrical 3D Convolution Networks for LiDAR Segmentation](https://arxiv.org/pdf/2011.10033v1#page=6)，arXiv 2011.10033v1，2020-11-19，PDF 第6页表1，Ours 行。材料访问于2026-12-31。检索登记库、开放 PR 及可见的版本更正，未发现已解释本差异的记录，检索范围有限。

核查前预期同一组预测下各类交并比的等权均值应与表列总分相容。 从固定版本提取数值后逐格对照页面。按表顺序读取19个类别，所有表内分数均以百分数表示。

### 反查与运行边界

第6页评测段落给出每类交并比并说明平均范围，测试序列为11至21。检索到的 [CVPR 会议版第6页](https://openaccess.thecvf.com/content/CVPR2021/papers/Zhu_Cylindrical_and_Asymmetrical_3D_Convolution_Networks_for_LiDAR_Segmentation_CVPR_2021_paper.pdf#page=6) 索引行还含开销170，该数未算进类别。会议版未能直接下载，以预印本为准。表注提到有方法采用后处理或翻转、旋转集成，需同配置才能比较。

同名榜单行19项合计1291.6，均值区间下限67.92895%，比总分上界67.85%仍高约0.079点。另查 [2DPASS 第10页表1](https://arxiv.org/pdf/2207.04397v3#page=10)，其中 Cylinder3D 总分68.9且多列数值不同，不能按同一次评测直接替换。

作者[验证入口](https://github.com/xinge008/Cylinder3D/blob/30a0abb2ca4c657a821a5e9a343934b0789b2365/train_cylinder_asym.py#L103-L113) 累加混淆矩阵，按类计算后取 nanmean，跳过无定义项。提取[原计数和逐类函数](https://github.com/xinge008/Cylinder3D/blob/30a0abb2ca4c657a821a5e9a343934b0789b2365/utils/metric_util.py#L8-L23) 运行，19类都正确为100%，下述只出现两类的五点例配合 nanmean 得37.5%。本表19类分数都大于零，跳过无并集类别不能解释差异。没有运行模型，验证程序也不能代表评测服务器历史版本。

静态追踪 [SemanticKITTI 评测入口](https://github.com/PRBonn/semantic-kitti-api/blob/a9c749e8124b2243b6eef1b8bcf971a9f1173a2d/evaluate_semantics.py#L102-L214)，映射后忽略类别0，将全局混淆矩阵交给 [NumPy 评测类](https://github.com/PRBonn/semantic-kitti-api/blob/a9c749e8124b2243b6eef1b8bcf971a9f1173a2d/auxiliary/np_ioueval.py#L31-L64)，逐类交集除以并集，再取等权平均。实测单独调用这个类的 addBatch 和 getIoU。设两种有效类，真值为1、1、1、2，预测全为1，结果37.5%，按点准确率为75%。再多一个真值0但预测为1的点仍为37.5%。保留19种有效类时同一五点例为3.94737%，19类各测一点且都正确则100%。这验证了公开实现如何处理未出现和忽略的类，未跑论文模型或测试服务器。

### 数值复算

脚本按印刷精度给每个分项留半个末位单位的舍入量，裁入0到100后分别平均下界与上界。总分也留半个末位单位，端点接触就视为相容。实算 1299.8 ÷ 19 = 68.41052632，均值落在 [68.36052632, 68.46052632]，总分显示值允许 [67.75, 67.85]，区间相隔 0.51052632 点。所有列统一向零截位仍相隔 0.51052632 点。不同精度处理、不同模型或不同统计口径需另查。此处检验有限的数值约束，不能确认原始实验或推断动机。

### 复核与许可

[计算脚本](evidence/check.py) 与 [运行输出](evidence/results.txt)。在 evidence 目录运行 `python check.py`，默认只需标准库。脚本中列明分项与顺序，含全对对照。附件只复算公开表格和算术对照，原评测函数的额外小样例按上文所列版本及输入单独运行。 实测环境为 Python 3.12.14、NumPy 2.6.0。原创代码与文档拟按 MITNC-1.0，原创复算数据拟按 CC BY 4.0，待投稿人确认，第三方材料保留原许可。

OpenAI Codex 参与资料检索、表格复读、推导、脚本编写与执行、中文起草。上述自查不代表独立复核。操作者声明无相关利益关系，未亲自逐项核对。以下摘抄均为本稿公开附件的算术输出，不是模型实测值。

## 证据摘抄

### 差异 · 数据
来源 https://github.com/AIMP0/paper-broadside/blob/4f0f15a406a89a28d3e9ef5ce65edb73949a32b2/submissions/cylinder3d-miou/evidence/results.txt#L1-L2
定位 4f0f15a 的 results.txt 第 1–2 行，取表 1 的 Ours 行，19 类交并比等权平均，分数单位为 %。
批注 逐项按一位小数允许舍入，重算均值与表列总分的允许范围仍相隔约 0.51 个百分点。
~~~
paper nearest: sum=1299.8, n=19, ⟦mean=68.41052632, report=67.8⟧
mean range=[68.36052632,68.46052632], report range=[67.75,67.85], gap=0.51052632
~~~

### 对照 · 数据
来源 https://github.com/AIMP0/paper-broadside/blob/4f0f15a406a89a28d3e9ef5ce65edb73949a32b2/submissions/cylinder3d-miou/evidence/results.txt#L7-L10
定位 4f0f15a 的 results.txt 第 7–10 行，2026-12-31 取得的 SemanticKITTI 单帧榜单 Cylinder3D 同名行，单位为 %。
批注 仅将卡车一项替换为榜单值，差距缩小但仍超出舍入范围。两份记录未必来自同一次提交。
~~~
changed class, paper, board: [('truck', '59.0', '50.8')]
other 18 sum: 1240.8
board nearest: sum=1291.6, n=19, ⟦mean=67.97894737, report=67.8⟧
mean range=[67.92894737,68.02894737], report range=[67.75,67.85], gap=0.07894737
~~~

# 阶梯运费规则的交互边界测试

课程选题 3。实验只依赖 Python 3 标准库。在本目录运行 `python experiment.py`，终端会打印各组用例数和变异得分，并生成 `cases.csv`（全部输入与预期值）和 `results.csv`（每组每个变异体的首个检出样本）。地区编号 0、1 分别表示本地和跨区，金额为整数元，重量为整数克。

正常实现及变异均在 `shipping` 中。独立计价表见 `RULES`，选例和评价入口为 `main`。实验结果确定且无随机种子要求。复现报告可运行 `python make_report.py`，需要 ReportLab 和 Windows 宋体。

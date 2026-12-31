# Prototype failures retained

这些失败发生在 2026-12-30 UTC 的 GPT-6.1 Terra ultra 子会话中，均已保留为研究记录。

## 1. 边际加权检查方向错误

命令：

    env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
      python3 audit_tree_proto/tree_proto.py

输出：

    Traceback (most recent call last):
      File "audit_tree_proto/tree_proto.py", line 414, in <module>
        main()
      File "audit_tree_proto/tree_proto.py", line 384, in main
        marginals, edges, weights, ratios = make_count_case(4)
      File "audit_tree_proto/tree_proto.py", line 273, in make_count_case
        ratios[e] = centered_mark_ratio(...)
      File "audit_tree_proto/tree_proto.py", line 175, in centered_mark_ratio
        raise AssertionError("column-centering failed")
    AssertionError: column-centering failed

原因是 ratio.T 与第二端边际的矩阵乘法写反。修正为 ratio @ p_j = 1 后重跑。

## 2. 正值 mark ratio 不正

输出：

    Traceback (most recent call last):
      File "audit_tree_proto/tree_proto.py", line 414, in <module>
        main()
      File "audit_tree_proto/tree_proto.py", line 386, in main
        mask = mask_and_mark_check()
      File "audit_tree_proto/tree_proto.py", line 315, in mask_and_mark_check
        mark_edge_tables = {...}
      File "audit_tree_proto/tree_proto.py", line 316, in <dictcomp>
        e: centered_mark_ratio(..., 0.45)
      File "audit_tree_proto/tree_proto.py", line 171, in centered_mark_ratio
        raise ValueError("mark ratio is not positive")
    ValueError: mark ratio is not positive

原因是有限支持的中心化分数在零概率格点仍有较大范围，theta=0.45 使部分比率为负。保留失败并将 theta 降到 0.10，重跑通过。

## 3. 第一次标签排列检查失败

修正边际方向和 theta 后的第一次输出中，排列检查最大绝对差为 0.04025631099673685，最大相对差为 0.24347320328777（4 节点完全图）。原因是节点反转后新边端点顺序与原边顺序相反，却复用了未转置的二元 ratio 表。对反转边使用转置后，完整重跑最大绝对差降为 1.04e-16，最大相对差降为 4.31e-15。

## 4. 稀疏活动诱导图的结构性失败

固定链 0-1-2-3 的活动集合 {0,3} 诱导边集合为空，没有生成树。该情况被代码显式记录为 expected_structural_failure，没有通过添加隐含边来掩盖。稀疏图上的正值层需要额外的森林或跨分量规则。

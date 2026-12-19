"""Clean-room declarative SVG diagram builders for ByteML lessons.

Generates 9-10 progressive cumulative <g> SVG stages across 8 visual families
(scatter, prob, tree, neural, matrix, attention, gpu, pipeline) using theme CSS
custom properties (--ink, --panel, --panel2, --acc, --vio, --ok, --teal, --i-*)
compatible with both light and dark modes.
"""

from html import escape


def _box(x: int, y: int, w: int, h: int, title: str, subtitle: str = "", fill: str = "var(--panel)", delay: float = 0.0) -> str:
    title_esc = escape(title)
    sub_esc = escape(subtitle)
    sub_el = (
        f'<text x="{x + w // 2}" y="{y + h // 2 + 14}" text-anchor="middle" font-size="11" fill="var(--mut)">{sub_esc}</text>'
        if subtitle
        else ""
    )
    ty = y + h // 2 - (4 if subtitle else -4)
    return (
        f'<g class="pop" style="--d:{delay}s">'
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="var(--ink)" stroke-width="2"/>'
        f'<text x="{x + w // 2}" y="{ty}" text-anchor="middle" font-size="13" font-weight="700" fill="var(--ink)">{title_esc}</text>'
        f"{sub_el}</g>"
    )


def _arrow(x1: int, y1: int, x2: int, y2: int, marker: str = "ah-v", dashed: bool = True, delay: float = 0.15) -> str:
    cls = "dash fade" if dashed else "fade"
    da = 'stroke-dasharray="6 5"' if dashed else ""
    return (
        f'<line class="{cls}" style="--d:{delay}s" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
        f'stroke="var(--ink)" stroke-width="2" {da} marker-end="url(#{marker})"/>'
    )


def _pad_to_count(base: list[tuple[str, str, list[str]]], extras: list[tuple[str, str, list[str]]], short: list[str], count: int) -> list[tuple[str, str, list[str]]]:
    out = list(base)
    while len(out) < count:
        idx = len(out) - len(base)
        if idx < len(extras):
            out.append(extras[idx])
        else:
            lbl = short[len(out)] if len(out) < len(short) else "Synthesis"
            out.append((
                _box(135, 342, 650, 44, lbl, "next stage integration", "var(--i-neu0)", 0.1),
                _box(55, 376, 290, 40, lbl, "", "var(--i-neu0)", 0.1),
                [],
            ))
    return out[:count]


def build_stage_steps(family: str, topic: str, step_labels: list[str]) -> list[tuple[str, str, list[str]]]:
    """Return list of (desktop_svg, mobile_svg, hide_ids) matching len(step_labels)."""
    count = len(step_labels)
    short = [escape(s[:22]) for s in step_labels]
    t_esc = escape(topic[:30])

    def _s(idx: int, fallback: str) -> str:
        return short[idx] if idx < count else fallback

    if family == "scatter":
        pts = [(140, 340), (220, 305), (300, 260), (390, 235), (470, 195), (560, 165), (650, 145), (740, 105)]
        dots = "".join(
            f'<circle class="pop" style="--d:{0.04 * i:.2f}s" cx="{cx}" cy="{cy}" r="8" fill="var(--i-vio1)" stroke="var(--ink)" stroke-width="2"/>'
            for i, (cx, cy) in enumerate(pts)
        )
        m_pts = [(70, 340), (110, 310), (155, 275), (200, 240), (250, 210), (295, 170), (335, 140)]
        m_dots = "".join(
            f'<circle class="pop" style="--d:{0.04 * i:.2f}s" cx="{cx}" cy="{cy}" r="6" fill="var(--i-vio1)" stroke="var(--ink)" stroke-width="2"/>'
            for i, (cx, cy) in enumerate(m_pts)
        )
        s0_d = (
            '<rect x="70" y="46" width="780" height="360" rx="12" fill="var(--panel)" stroke="var(--ink)" stroke-width="2"/>'
            '<line x1="115" y1="370" x2="810" y2="370" stroke="var(--ink)" stroke-width="2"/>'
            '<line x1="115" y1="76" x2="115" y2="370" stroke="var(--ink)" stroke-width="2"/>'
            f'<text x="460" y="395" text-anchor="middle" font-size="12" fill="var(--mut)">input space x ({t_esc})</text>'
            '<text x="92" y="220" text-anchor="middle" font-size="12" fill="var(--mut)" transform="rotate(-90 92 220)">target y</text>'
            f"{dots}"
        )
        s0_m = (
            '<rect x="20" y="55" width="360" height="360" rx="12" fill="var(--panel)" stroke="var(--ink)" stroke-width="2"/>'
            '<line x1="50" y1="380" x2="355" y2="380" stroke="var(--ink)" stroke-width="2"/>'
            '<line x1="50" y1="85" x2="50" y2="380" stroke="var(--ink)" stroke-width="2"/>'
            f"{m_dots}"
        )
        s1_d = (
            '<g id="cand-lines" class="fade" style="--d:0.1s">'
            '<line x1="115" y1="380" x2="800" y2="65" stroke="var(--mut)" stroke-width="2" opacity="0.45"/>'
            '<line x1="115" y1="310" x2="800" y2="155" stroke="var(--mut)" stroke-width="2" opacity="0.45"/>'
            '<line x1="115" y1="360" x2="800" y2="85" stroke="var(--acc)" stroke-width="3.5"/>'
            "</g>"
        )
        s1_m = '<g id="cand-lines-m" class="fade"><line x1="50" y1="360" x2="350" y2="115" stroke="var(--acc)" stroke-width="3"/></g>'
        s2_d = '<g class="fade" style="--d:0.1s"><line x1="115" y1="358" x2="800" y2="92" stroke="var(--acc)" stroke-width="4"/>' + _box(340, 248, 240, 46, _s(2, "Fitted Model"), "parameterized curve", "var(--i-org0)", 0.15) + "</g>"
        s2_m = '<g class="fade"><line x1="50" y1="355" x2="350" y2="120" stroke="var(--acc)" stroke-width="3.5"/></g>'
        res_lines = "".join(
            f'<line class="fade" style="--d:{0.06*i:.2f}s" x1="{cx}" y1="{cy}" x2="{cx}" y2="{int(358 - (cx-115)*0.388)}" stroke="var(--vio)" stroke-width="2.5" stroke-dasharray="4 3"/>'
            for i, (cx, cy) in enumerate(pts[1::2])
        )
        s3_d = f'<g id="residuals-g">{res_lines}{_box(540, 255, 220, 46, _s(3, "Error Signal"), "measured miss", "var(--i-vio0)", 0.2)}</g>'
        s3_m = _box(105, 285, 195, 44, _s(3, "Error Signal"), "residual gap", "var(--i-vio0)", 0.1)
        s4_d = (
            '<g id="loss-curve" class="fade" style="--d:0.1s">'
            '<rect x="520" y="72" width="305" height="172" rx="10" fill="var(--panel2)" stroke="var(--ink)" stroke-width="2"/>'
            '<path d="M545 106 Q672 246 800 106" fill="none" stroke="var(--acc)" stroke-width="3.5"/>'
            '<circle class="pop" style="--d:0.2s" cx="672" cy="176" r="7" fill="var(--ok)" stroke="var(--ink)" stroke-width="2"/>'
            '<circle r="5" fill="var(--vio)" stroke="var(--ink)" stroke-width="1.5"><animateMotion dur="2.6s" repeatCount="indefinite" path="M555 114 Q612 178 672 176"/></circle>'
            f'<text x="672" y="216" text-anchor="middle" font-size="11" font-weight="700" fill="var(--ink)">{_s(4, "Objective Bowl")}</text>'
            "</g>"
        )
        s4_m = _box(60, 92, 280, 52, _s(4, "Objective"), "step toward optimum", "var(--i-grn0)", 0.1)
        s5_d = _box(135, 92, 280, 54, _s(5, "Optimization"), "iterative / closed-form", "var(--i-grn0)", 0.1)
        s5_m = _box(60, 158, 280, 48, _s(5, "Optimization"), "parameter update", "var(--i-grn0)", 0.1)
        extras = [
            (_box(135, 160, 280, 50, _s(6, "Tradeoff"), "variance vs bias", "var(--i-teal0)", 0.1), _box(60, 218, 280, 44, _s(6, "Tradeoff"), "", "var(--i-teal0)", 0.1), []),
            (_box(520, 315, 305, 56, _s(7, "Diagnostics"), "held-out check", "var(--i-org0)", 0.1), _box(60, 274, 136, 44, _s(7, "Diag."), "", "var(--i-org0)", 0.1), []),
            (_box(135, 224, 215, 48, _s(8, "Verification"), "python check", "var(--i-vio0)", 0.1), _box(204, 274, 136, 44, _s(8, "Code"), "", "var(--i-vio0)", 0.1), []),
            (_box(135, 315, 280, 56, _s(9, "Production Recap"), "reliable generalization", "var(--i-grn0)", 0.1), _box(60, 330, 280, 42, _s(9, "Recap"), "", "var(--i-grn0)", 0.1), []),
        ]
        return _pad_to_count([(s0_d, s0_m, []), (s1_d, s1_m, []), (s2_d, s2_m, ["cand-lines", "cand-lines-m"]), (s3_d, s3_m, []), (s4_d, s4_m, []), (s5_d, s5_m, [])], extras, short, count)

    if family == "prob":
        # Distributions, Bayes prior->posterior, hypothesis splits, ROC/precision-recall
        s0_d = (
            '<rect x="55" y="42" width="810" height="378" rx="14" fill="var(--panel)" stroke="var(--ink)" stroke-width="2"/>'
            '<line x1="100" y1="360" x2="820" y2="360" stroke="var(--ink)" stroke-width="2"/>'
            '<line x1="100" y1="80" x2="100" y2="360" stroke="var(--ink)" stroke-width="2"/>'
            '<path class="fade" d="M120 358 Q290 350 380 180 T640 358" fill="none" stroke="var(--vio)" stroke-width="3.5"/>'
            + _box(135, 76, 210, 48, _s(0, "Prior / Null"), t_esc, "var(--i-vio0)", 0.05)
        )
        s0_m = '<rect x="20" y="38" width="360" height="394" rx="12" fill="var(--panel)" stroke="var(--ink)" stroke-width="2"/>' + _box(55, 58, 290, 50, _s(0, "Baseline Distribution"), t_esc, "var(--i-vio0)", 0.05)
        s1_d = '<path class="fade" style="--d:0.1s" d="M220 358 Q430 345 535 125 T800 358" fill="none" stroke="var(--acc)" stroke-width="3.5"/>' + _box(435, 76, 230, 48, _s(1, "Observed Signal"), "evidence / likelihood", "var(--i-org0)", 0.1)
        s1_m = _arrow(200, 108, 200, 134, "ah-o") + _box(55, 134, 290, 50, _s(1, "Observed Signal"), "", "var(--i-org0)", 0.1)
        s2_d = '<path class="fade" style="--d:0.1s" d="M260 358 Q405 330 465 148 T690 358" fill="var(--i-grn0)" opacity="0.55" stroke="var(--ok)" stroke-width="3.5"/>' + _box(410, 208, 220, 46, _s(2, "Posterior / Split"), "calibrated estimate", "var(--i-grn0)", 0.15)
        s2_m = _arrow(200, 184, 200, 210, "ah-g") + _box(55, 210, 290, 50, _s(2, "Posterior / Split"), "", "var(--i-grn0)", 0.15)
        s3_d = '<line class="dash fade" x1="465" y1="88" x2="465" y2="360" stroke="var(--ink)" stroke-width="2" stroke-dasharray="6 4"/>' + _box(135, 208, 220, 46, _s(3, "Threshold / Interval"), "confidence region", "var(--i-teal0)", 0.15)
        s3_m = _arrow(200, 260, 200, 286, "ah-t") + _box(55, 286, 290, 48, _s(3, "Threshold / Metric"), "", "var(--i-teal0)", 0.15)
        s4_d = _box(665, 195, 175, 58, _s(4, "Calibration"), "error tails / alpha", "var(--i-neu0)", 0.1)
        s4_m = _box(55, 344, 138, 44, _s(4, "Calibration"), "", "var(--i-neu0)", 0.1)
        s5_d = _box(135, 272, 310, 52, _s(5, "Decision Rule"), "utility & regret", "var(--i-vio0)", 0.1)
        s5_m = _box(207, 344, 138, 44, _s(5, "Decision"), "", "var(--i-vio0)", 0.1)
        extras = [
            (_box(470, 272, 370, 52, _s(6, "Edge Cases"), "rare classes / skew", "var(--i-org0)", 0.1), _box(55, 394, 290, 32, _s(6, "Edge Cases"), "", "var(--i-org0)", 0.1), []),
            (_box(135, 372, 240, 42, _s(7, "Diagnostic Check"), "", "var(--i-teal0)", 0.1), _box(55, 394, 290, 32, _s(7, "Diag."), "", "var(--i-teal0)", 0.1), []),
            (_box(400, 372, 220, 42, _s(8, "Code Check"), "", "var(--i-grn0)", 0.1), _box(55, 394, 290, 32, _s(8, "Code"), "", "var(--i-grn0)", 0.1), []),
            (_box(640, 372, 200, 42, _s(9, "Recap"), "", "var(--i-vio0)", 0.1), _box(55, 394, 290, 32, _s(9, "Recap"), "", "var(--i-vio0)", 0.1), []),
        ]
        return _pad_to_count([(s0_d, s0_m, []), (s1_d, s1_m, []), (s2_d, s2_m, []), (s3_d, s3_m, []), (s4_d, s4_m, []), (s5_d, s5_m, [])], extras, short, count)

    if family == "tree":
        # Hierarchical splits / GBDT ensembles / GNN graphs / Trees & Tries / Search DP
        s0_d = '<rect x="55" y="42" width="810" height="378" rx="14" fill="var(--panel)" stroke="var(--ink)" stroke-width="2"/>' + _box(350, 62, 220, 50, _s(0, "Root / Full Space"), t_esc, "var(--i-vio0)", 0.0)
        s0_m = '<rect x="20" y="36" width="360" height="400" rx="12" fill="var(--panel)" stroke="var(--ink)" stroke-width="2"/>' + _box(85, 52, 230, 48, _s(0, "Root State"), t_esc, "var(--i-vio0)", 0.0)
        s1_d = _arrow(410, 112, 255, 165, "ah-v") + _arrow(510, 112, 665, 165, "ah-v") + _box(155, 165, 200, 50, _s(1, "Left Branch"), "condition A", "var(--i-grn0)", 0.1) + _box(565, 165, 200, 50, "Right Branch", "complement", "var(--i-org0)", 0.12)
        s1_m = _arrow(160, 100, 115, 134, "ah-v") + _arrow(240, 100, 285, 134, "ah-v") + _box(45, 134, 140, 46, _s(1, "Branch L"), "", "var(--i-grn0)", 0.1) + _box(215, 134, 140, 46, "Branch R", "", "var(--i-org0)", 0.12)
        s2_d = _arrow(210, 215, 145, 268, "ah-g") + _arrow(300, 215, 365, 268, "ah-g") + _box(75, 268, 155, 48, _s(2, "Sub-node 1"), "purity gain", "var(--i-teal0)", 0.1) + _box(275, 268, 170, 48, "Sub-node 2", "residual split", "var(--i-neu0)", 0.12)
        s2_m = _arrow(115, 180, 115, 206, "ah-g") + _box(45, 206, 310, 46, _s(2, "Deeper Split"), "impurity / value", "var(--i-teal0)", 0.1)
        s3_d = _arrow(665, 215, 665, 268, "ah-o") + _box(535, 268, 260, 48, _s(3, "Leaf / Aggregate"), "prediction weight", "var(--i-grn0)", 0.12)
        s3_m = _arrow(200, 252, 200, 276, "ah-o") + _box(45, 276, 310, 46, _s(3, "Aggregation"), "", "var(--i-grn0)", 0.12)
        s4_d = _box(75, 342, 370, 50, _s(4, "Regularize / Prune"), "depth, shrinkage & shrinkage lr", "var(--i-vio0)", 0.1)
        s4_m = _box(45, 336, 150, 42, _s(4, "Prune"), "", "var(--i-vio0)", 0.1)
        s5_d = _arrow(445, 367, 535, 367, "ah-g") + _box(535, 342, 290, 50, _s(5, "Final Ensemble"), "combine trees / paths", "var(--i-org0)", 0.12)
        s5_m = _box(205, 336, 150, 42, _s(5, "Ensemble"), "", "var(--i-org0)", 0.12)
        extras = [
            (_box(680, 62, 165, 50, _s(6, "Complexity"), "depth & memory", "var(--i-teal0)", 0.1), _box(45, 388, 310, 36, _s(6, "Complexity"), "", "var(--i-teal0)", 0.1), []),
            (_box(75, 62, 210, 50, _s(7, "Feature Attribution"), "split importance", "var(--i-grn0)", 0.1), _box(45, 388, 310, 36, _s(7, "Importance"), "", "var(--i-grn0)", 0.1), []),
            (_box(365, 165, 180, 50, _s(8, "Implementation"), "vectorized check", "var(--i-neu0)", 0.1), _box(45, 388, 310, 36, _s(8, "Code"), "", "var(--i-neu0)", 0.1), []),
            (_box(260, 268, 220, 48, _s(9, "Recap"), "key intuition", "var(--i-vio0)", 0.1), _box(45, 388, 310, 36, _s(9, "Recap"), "", "var(--i-vio0)", 0.1), []),
        ]
        return _pad_to_count([(s0_d, s0_m, []), (s1_d, s1_m, []), (s2_d, s2_m, []), (s3_d, s3_m, []), (s4_d, s4_m, []), (s5_d, s5_m, [])], extras, short, count)

    if family == "attention":
        # QKV projections -> S = QK^T / sqrt(d_k) -> causal mask -> softmax -> V weighted sum -> KV cache
        s0_d = '<rect x="55" y="42" width="810" height="378" rx="14" fill="var(--panel)" stroke="var(--ink)" stroke-width="2"/>' + _box(85, 165, 150, 90, _s(0, "Input X"), t_esc, "var(--i-vio0)", 0.0)
        s0_m = '<rect x="20" y="36" width="360" height="400" rx="12" fill="var(--panel)" stroke="var(--ink)" stroke-width="2"/>' + _box(55, 52, 290, 48, _s(0, "Input Tokens"), t_esc, "var(--i-vio0)", 0.0)
        s1_d = _arrow(235, 190, 285, 110, "ah-v") + _arrow(235, 210, 285, 210, "ah-g") + _arrow(235, 230, 285, 310, "ah-o") + _box(290, 75, 130, 56, "Query Q", "W_Q · x", "var(--i-vio0)", 0.08) + _box(290, 182, 130, 56, "Key K", "W_K · x", "var(--i-grn0)", 0.12) + _box(290, 288, 130, 56, "Value V", "W_V · x", "var(--i-org0)", 0.16)
        s1_m = _arrow(200, 100, 200, 126, "ah-v") + _box(55, 126, 290, 48, _s(1, "Q, K, V Split"), "", "var(--i-org0)", 0.1)
        s2_d = _arrow(420, 103, 470, 155, "ah-v") + _arrow(420, 210, 470, 175, "ah-g") + _box(475, 125, 165, 86, _s(2, "QK^T / sqrt(d)"), "raw affinity", "var(--i-teal0)", 0.1)
        s2_m = _arrow(200, 174, 200, 198, "ah-t") + _box(55, 198, 290, 48, _s(2, "Scaled Scores"), "QK^T / sqrt(d_k)", "var(--i-teal0)", 0.1)
        cells = "".join(
            f'<rect class="pop" style="--d:{0.02*(r*3+c):.2f}s" x="{495 + c*36}" y="{245 + r*36}" width="32" height="32" rx="5" fill="{"var(--i-grn1)" if r >= c else "var(--panel2)"}" stroke="var(--ink)" stroke-width="1.5"/>'
            for r in range(3) for c in range(3)
        )
        s3_d = cells + '<text x="552" y="378" text-anchor="middle" font-size="11" font-weight="700" fill="var(--ink)">Causal Softmax Mask</text>'
        s3_m = _arrow(200, 246, 200, 270, "ah-g") + _box(55, 270, 290, 48, _s(3, "Causal Mask & Softmax"), "", "var(--i-grn0)", 0.1)
        s4_d = _arrow(640, 168, 680, 210, "ah-g") + _arrow(420, 316, 680, 232, "ah-o") + _box(685, 170, 150, 96, _s(4, "Output Z"), "weights · V", "var(--i-grn0)", 0.12)
        s4_m = _box(55, 330, 138, 46, _s(4, "Blend V"), "", "var(--i-grn0)", 0.1)
        s5_d = _box(685, 286, 150, 74, _s(5, "Multi-Head"), "concat + W_O", "var(--i-vio0)", 0.12)
        s5_m = _box(207, 330, 138, 46, _s(5, "Concat Heads"), "", "var(--i-vio0)", 0.12)
        extras = [
            (_box(85, 75, 150, 56, _s(6, "Positional RoPE"), "rotate Q/K", "var(--i-teal0)", 0.1), _box(55, 386, 290, 36, _s(6, "Position Encoding"), "", "var(--i-teal0)", 0.1), []),
            (_box(85, 288, 150, 56, _s(7, "KV Cache / IO"), "memory reuse", "var(--i-org0)", 0.1), _box(55, 386, 290, 36, _s(7, "Memory / Cache"), "", "var(--i-org0)", 0.1), []),
            (_box(685, 75, 150, 56, _s(8, "Residual + Norm"), "stable depth", "var(--i-neu0)", 0.1), _box(55, 386, 290, 36, _s(8, "Residual Flow"), "", "var(--i-neu0)", 0.1), []),
            (_box(475, 58, 165, 48, _s(9, "Recap"), "sequence mixer", "var(--i-grn0)", 0.1), _box(55, 386, 290, 36, _s(9, "Recap"), "", "var(--i-grn0)", 0.1), []),
        ]
        return _pad_to_count([(s0_d, s0_m, []), (s1_d, s1_m, []), (s2_d, s2_m, []), (s3_d, s3_m, []), (s4_d, s4_m, []), (s5_d, s5_m, [])], extras, short, count)

    if family == "gpu":
        # Hardware roofline + HBM <-> SRAM shared-memory tiling + Warp occupancy / Compilers IR
        s0_d = '<rect x="55" y="42" width="810" height="378" rx="14" fill="var(--panel)" stroke="var(--ink)" stroke-width="2"/>' + _box(85, 78, 220, 120, _s(0, "Global HBM"), "high capacity, slow BW", "var(--i-org0)", 0.0)
        s0_m = '<rect x="20" y="36" width="360" height="400" rx="12" fill="var(--panel)" stroke="var(--ink)" stroke-width="2"/>' + _box(55, 52, 290, 48, _s(0, "Global HBM"), t_esc, "var(--i-org0)", 0.0)
        s1_d = _arrow(305, 138, 365, 138, "ah-o") + _box(370, 78, 210, 120, _s(1, "On-Chip SRAM"), "tile buffer (KB, fast)", "var(--i-teal0)", 0.1)
        s1_m = _arrow(200, 100, 200, 126, "ah-o") + _box(55, 126, 290, 48, _s(1, "On-Chip SRAM Tile"), "", "var(--i-teal0)", 0.1)
        s2_d = _arrow(580, 138, 635, 138, "ah-g") + _box(640, 78, 195, 120, _s(2, "Tensor / CUDA Cores"), "FLOPs & fused ops", "var(--i-grn0)", 0.12)
        s2_m = _arrow(200, 174, 200, 198, "ah-g") + _box(55, 198, 290, 48, _s(2, "Compute Cores"), "", "var(--i-grn0)", 0.12)
        s3_d = (
            '<g class="fade" style="--d:0.1s">'
            '<rect x="85" y="232" width="390" height="162" rx="10" fill="var(--panel2)" stroke="var(--ink)" stroke-width="2"/>'
            '<path d="M110 370 L250 265 L450 265" fill="none" stroke="var(--acc)" stroke-width="3.5"/>'
            '<circle class="pop" style="--d:0.2s" cx="250" cy="265" r="7" fill="var(--ok)" stroke="var(--ink)" stroke-width="2"/>'
            f'<text x="280" y="382" text-anchor="middle" font-size="11" font-weight="700" fill="var(--ink)">{_s(3, "Roofline: BW vs Compute")}</text>'
            "</g>"
        )
        s3_m = _arrow(200, 246, 200, 270, "ah-v") + _box(55, 270, 290, 48, _s(3, "Roofline Bound"), "arithmetic intensity", "var(--i-vio0)", 0.1)
        s4_d = _box(505, 232, 330, 72, _s(4, "Warp / Thread Tiling"), "coalesced loads & shared reuse", "var(--i-vio0)", 0.1)
        s4_m = _box(55, 330, 138, 46, _s(4, "Tiling / Coalesce"), "", "var(--i-vio0)", 0.1)
        s5_d = _box(505, 322, 330, 72, _s(5, "Operator Fusion"), "skip intermediate HBM writes", "var(--i-grn0)", 0.1)
        s5_m = _box(207, 330, 138, 46, _s(5, "Op Fusion"), "", "var(--i-grn0)", 0.1)
        extras = [
            (_box(210, 250, 185, 38, _s(6, "Occupancy / Stalls"), "", "var(--i-org0)", 0.1), _box(55, 386, 290, 36, _s(6, "Scheduling"), "", "var(--i-org0)", 0.1), []),
            (_box(210, 296, 185, 38, _s(7, "Register Budget"), "", "var(--i-neu0)", 0.1), _box(55, 386, 290, 36, _s(7, "Registers"), "", "var(--i-neu0)", 0.1), []),
            (_box(580, 108, 45, 24, "FP16", "", "var(--i-teal0)", 0.1), _box(55, 386, 290, 36, _s(8, "Precision"), "", "var(--i-teal0)", 0.1), []),
            (_box(370, 202, 210, 24, _s(9, "End-to-End Speedup"), "", "var(--i-grn0)", 0.1), _box(55, 386, 290, 36, _s(9, "Recap"), "", "var(--i-grn0)", 0.1), []),
        ]
        return _pad_to_count([(s0_d, s0_m, []), (s1_d, s1_m, []), (s2_d, s2_m, []), (s3_d, s3_m, []), (s4_d, s4_m, []), (s5_d, s5_m, [])], extras, short, count)

    if family == "neural":
        def col_nodes(x: int, n_nodes: int, fill: str, delay: float) -> str:
            top = 230 - (n_nodes - 1) * 35
            return "".join(
                f'<circle class="pop" style="--d:{delay + i*0.04:.2f}s" cx="{x}" cy="{top + i*70}" r="18" fill="{fill}" stroke="var(--ink)" stroke-width="2"/>'
                for i in range(n_nodes)
            )
        s0_d = '<rect x="55" y="45" width="810" height="370" rx="14" fill="var(--panel)" stroke="var(--ink)" stroke-width="2"/>' + col_nodes(150, 3, "var(--i-vio1)", 0.0) + '<text x="150" y="385" text-anchor="middle" font-size="12" font-weight="700" fill="var(--ink)">Inputs</text>'
        s0_m = '<rect x="20" y="45" width="360" height="380" rx="12" fill="var(--panel)" stroke="var(--ink)" stroke-width="2"/>' + _box(90, 75, 220, 48, _s(0, "Input Tensor"), t_esc, "var(--i-vio0)", 0.0)
        edges_1 = "".join(f'<line class="fade" style="--d:{0.03*(i+j):.2f}s" x1="168" y1="{160+i*70}" x2="342" y2="{125+j*70}" stroke="var(--mut)" stroke-width="1.6"/>' for i in range(3) for j in range(4))
        s1_d = edges_1 + col_nodes(360, 4, "var(--i-org1)", 0.1) + '<text x="360" y="385" text-anchor="middle" font-size="12" font-weight="700" fill="var(--ink)">Linear + Norm</text>'
        s1_m = _arrow(200, 123, 200, 155) + _box(90, 155, 220, 48, _s(1, "Linear + Norm"), "", "var(--i-org0)", 0.1)
        s2_d = _box(450, 175, 155, 90, _s(2, "Non-Linearity"), "activation / gate", "var(--i-teal0)", 0.1) + _arrow(378, 220, 450, 220, "ah-t")
        s2_m = _arrow(200, 203, 200, 235, "ah-t") + _box(90, 235, 220, 48, _s(2, "Non-Linearity"), "", "var(--i-teal0)", 0.1)
        s3_d = _arrow(605, 220, 675, 220, "ah-g") + col_nodes(700, 2, "var(--i-grn1)", 0.15) + '<text x="700" y="385" text-anchor="middle" font-size="12" font-weight="700" fill="var(--ink)">Output</text>'
        s3_m = _arrow(200, 283, 200, 315, "ah-g") + _box(90, 315, 220, 48, _s(3, "Prediction Head"), "", "var(--i-grn0)", 0.15)
        s4_d = '<path class="dash fade" style="--d:0.15s" d="M700 120 Q430 60 150 120" fill="none" stroke="var(--acc)" stroke-width="2.5" stroke-dasharray="6 4" marker-end="url(#ah-o)"/>' + _box(320, 56, 280, 38, _s(4, "Backprop / Gradients"), "chain rule signal", "var(--i-org0)", 0.15)
        s4_m = _box(40, 375, 150, 38, _s(4, "Gradients"), "", "var(--i-org0)", 0.1)
        s5_d = _box(605, 300, 230, 52, _s(5, "Stability & Init"), "", "var(--i-vio0)", 0.1)
        s5_m = _box(210, 375, 150, 38, _s(5, "Stability"), "", "var(--i-vio0)", 0.1)
        extras = [
            (_box(320, 300, 255, 52, _s(6, "Regularization"), "generalization", "var(--i-teal0)", 0.1), _box(40, 375, 320, 38, _s(6, "Regularization"), "", "var(--i-teal0)", 0.1), []),
            (_box(75, 300, 225, 52, _s(7, "Batch / Scale"), "compute tradeoff", "var(--i-neu0)", 0.1), _box(40, 375, 320, 38, _s(7, "Scale"), "", "var(--i-neu0)", 0.1), []),
            (_box(450, 112, 165, 44, _s(8, "Pitfalls & Fix"), "vanishing / exploding", "var(--i-org0)", 0.1), _box(40, 375, 320, 38, _s(8, "Pitfalls"), "", "var(--i-org0)", 0.1), []),
            (_box(640, 112, 190, 44, _s(9, "Recap"), "key insight", "var(--i-grn0)", 0.1), _box(40, 375, 320, 38, _s(9, "Recap"), "", "var(--i-grn0)", 0.1), []),
        ]
        return _pad_to_count([(s0_d, s0_m, []), (s1_d, s1_m, []), (s2_d, s2_m, []), (s3_d, s3_m, []), (s4_d, s4_m, []), (s5_d, s5_m, [])], extras, short, count)

    if family == "matrix":
        cells = "".join(
            f'<rect class="pop" style="--d:{0.02*(r*4+c):.2f}s" x="{130 + c*46}" y="{120 + r*46}" width="40" height="40" rx="6" fill="{"var(--i-vio1)" if r >= c else "var(--panel2)"}" stroke="var(--ink)" stroke-width="1.5"/>'
            for r in range(4) for c in range(4)
        )
        s0_d = '<rect x="55" y="45" width="810" height="370" rx="14" fill="var(--panel)" stroke="var(--ink)" stroke-width="2"/>' + _box(100, 65, 240, 42, _s(0, "Input Matrix"), t_esc, "var(--i-vio0)", 0.0) + cells
        s0_m = '<rect x="20" y="45" width="360" height="380" rx="12" fill="var(--panel)" stroke="var(--ink)" stroke-width="2"/>' + _box(50, 75, 300, 52, _s(0, "Input Matrix"), t_esc, "var(--i-vio0)", 0.0)
        s1_d = _arrow(330, 210, 405, 210, "ah-v") + _box(410, 125, 185, 170, _s(1, "Linear Transform"), "dot / matmul", "var(--i-org0)", 0.1)
        s1_m = _arrow(200, 127, 200, 160, "ah-v") + _box(50, 160, 300, 52, _s(1, "Transform"), "", "var(--i-org0)", 0.1)
        s2_d = _arrow(595, 210, 650, 210, "ah-g") + _box(655, 125, 180, 76, _s(2, "Output Space"), "shape check", "var(--i-grn0)", 0.1)
        s2_m = _arrow(200, 212, 200, 245, "ah-g") + _box(50, 245, 300, 52, _s(2, "Output"), "", "var(--i-grn0)", 0.1)
        s3_d = _box(655, 222, 180, 76, _s(3, "Transpose / Rank"), "", "var(--i-teal0)", 0.1)
        s3_m = _box(50, 310, 145, 48, _s(3, "Rank / Inverse"), "", "var(--i-teal0)", 0.1)
        s4_d = _box(100, 330, 340, 58, _s(4, "Conditioning & Memory"), "", "var(--i-org0)", 0.1)
        s4_m = _box(205, 310, 145, 48, _s(4, "Memory"), "", "var(--i-org0)", 0.1)
        s5_d = _box(470, 330, 365, 58, _s(5, "Production Check"), "", "var(--i-grn0)", 0.1)
        s5_m = _box(50, 370, 300, 44, _s(5, "Check"), "", "var(--i-grn0)", 0.1)
        extras = [
            (_box(410, 65, 225, 42, _s(6, "Decomposition"), "SVD / Eigen", "var(--i-teal0)", 0.1), _box(50, 370, 300, 44, _s(6, "Decomp."), "", "var(--i-teal0)", 0.1), []),
            (_box(655, 65, 180, 42, _s(7, "Complexity"), "O(n·d·k)", "var(--i-neu0)", 0.1), _box(50, 370, 300, 44, _s(7, "Complexity"), "", "var(--i-neu0)", 0.1), []),
            (_box(360, 65, 42, 42, "Py", "", "var(--i-vio0)", 0.1), _box(50, 370, 300, 44, _s(8, "Code"), "", "var(--i-vio0)", 0.1), []),
            (_box(50, 370, 1, 1, "", "", "transparent", 0.0) if False else _box(100, 10, 720, 26, _s(9, "Matrix Summary"), "", "var(--i-grn0)", 0.1), _box(50, 370, 300, 44, _s(9, "Recap"), "", "var(--i-grn0)", 0.1), []),
        ]
        return _pad_to_count([(s0_d, s0_m, []), (s1_d, s1_m, []), (s2_d, s2_m, []), (s3_d, s3_m, []), (s4_d, s4_m, []), (s5_d, s5_m, [])], extras, short, count)

    # Default "pipeline" family: cumulative multi-stage architecture flow + SMIL animateMotion packets
    packet_top = '<circle r="5.5" fill="var(--vio)" stroke="var(--ink)" stroke-width="1.5"><animateMotion dur="2.2s" repeatCount="indefinite" path="M168 188 L790 188"/></circle>'
    packet_bot = '<circle r="5.5" fill="var(--ok)" stroke="var(--ink)" stroke-width="1.5"><animateMotion dur="2.4s" repeatCount="indefinite" path="M190 322 L760 322"/></circle>'
    s0_d = '<rect x="45" y="38" width="830" height="414" rx="14" fill="var(--panel)" stroke="var(--ink)" stroke-width="2"/>' + _box(75, 145, 180, 86, _s(0, "1. Input / Goal"), t_esc, "var(--i-vio0)", 0.0)
    s0_m = '<rect x="20" y="32" width="360" height="408" rx="12" fill="var(--panel)" stroke="var(--ink)" stroke-width="2"/>' + _box(55, 52, 290, 50, _s(0, "1. Input / Goal"), t_esc, "var(--i-vio0)", 0.0)
    s1_d = _arrow(255, 188, 315, 188, "ah-v") + _box(320, 145, 185, 86, _s(1, "2. Signals"), "ingest & features", "var(--i-grn0)", 0.1) + packet_top
    s1_m = _arrow(200, 102, 200, 126, "ah-v") + _box(55, 126, 290, 50, _s(1, "2. Signals"), "", "var(--i-grn0)", 0.1)
    s2_d = _arrow(505, 188, 565, 188, "ah-g") + _box(570, 145, 225, 86, _s(2, "3. Mechanism"), "core transform", "var(--i-org0)", 0.1)
    s2_m = _arrow(200, 176, 200, 200, "ah-g") + _box(55, 200, 290, 50, _s(2, "3. Mechanism"), "", "var(--i-org0)", 0.1)
    s3_d = _box(75, 280, 215, 82, _s(3, "4. Scoring"), "ranking / loss", "var(--i-teal0)", 0.1) + _arrow(677, 231, 250, 280, "ah-o")
    s3_m = _arrow(200, 250, 200, 274, "ah-o") + _box(55, 274, 290, 50, _s(3, "4. Scoring"), "", "var(--i-teal0)", 0.1)
    s4_d = _arrow(290, 321, 355, 321, "ah-t") + _box(360, 280, 225, 82, _s(4, "5. Tradeoffs"), "latency & quality", "var(--i-neu0)", 0.1) + packet_bot
    s4_m = _box(55, 338, 138, 52, _s(4, "5. Tradeoffs"), "", "var(--i-neu0)", 0.1)
    s5_d = _arrow(585, 321, 645, 321, "ah-g") + _box(650, 280, 195, 82, _s(5, "6. Serving"), "production path", "var(--i-grn0)", 0.1)
    s5_m = _box(207, 338, 138, 52, _s(5, "6. Serving"), "", "var(--i-grn0)", 0.1)
    extras = [
        (_box(75, 62, 235, 58, _s(6, "7. Feature Store"), "freshness & skew", "var(--i-vio0)", 0.1), _box(55, 398, 290, 34, _s(6, "7. Features"), "", "var(--i-vio0)", 0.1), []),
        (_box(335, 62, 240, 58, _s(7, "8. Guardrails"), "diversity & safety", "var(--i-org0)", 0.1), _box(55, 398, 290, 34, _s(7, "8. Guardrails"), "", "var(--i-org0)", 0.1), []),
        (_box(600, 62, 245, 58, _s(8, "9. Online Eval"), "A/B & SLOs", "var(--i-teal0)", 0.1), _box(55, 398, 290, 34, _s(8, "9. Eval"), "", "var(--i-teal0)", 0.1), []),
        ('<path class="dash fade" style="--d:0.1s" d="M745 280 Q460 248 180 280" fill="none" stroke="var(--ok)" stroke-width="2.5" stroke-dasharray="5 4" marker-end="url(#ah-g)"/>' + _box(325, 382, 270, 52, _s(9, "10. Feedback Loop"), "continuous telemetry", "var(--i-grn0)", 0.15), _box(55, 398, 290, 34, _s(9, "10. Loop"), "", "var(--i-grn0)", 0.1), []),
    ]
    return _pad_to_count([(s0_d, s0_m, []), (s1_d, s1_m, []), (s2_d, s2_m, []), (s3_d, s3_m, []), (s4_d, s4_m, []), (s5_d, s5_m, [])], extras, short, count)

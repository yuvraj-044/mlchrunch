"""Clean-room declarative SVG diagram builders for ByteML lessons.

Each template generates cumulative <g> SVG fragments using CSS custom properties
(--ink, --panel, --panel2, --acc, --vio, --ok, --teal, --i-vio0..2, --i-grn0..2, --i-org0..2)
and animation classes (.fade, .pop, .grow, .dash) compatible with light and dark modes.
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


def build_stage_steps(family: str, topic: str, step_labels: list[str]) -> list[tuple[str, str, list[str]]]:
    """Return list of (desktop_svg, mobile_svg, hide_ids) matching len(step_labels)."""
    count = len(step_labels)
    short = [escape(s[:18]) for s in step_labels]
    t_esc = escape(topic[:28])

    if family == "scatter":
        # Progressive regression / curve fitting scatter plot (supports 6 to 10+ steps)
        pts = [(140, 340), (220, 305), (300, 260), (390, 235), (470, 195), (560, 165), (650, 145), (740, 105)]
        dots = "".join(
            f'<circle class="pop" style="--d:{0.05 * i:.2f}s" cx="{cx}" cy="{cy}" r="8" fill="var(--i-vio1)" stroke="var(--ink)" stroke-width="2"/>'
            for i, (cx, cy) in enumerate(pts)
        )
        m_pts = [(70, 340), (110, 310), (155, 275), (200, 240), (250, 210), (295, 170), (335, 140)]
        m_dots = "".join(
            f'<circle class="pop" style="--d:{0.05 * i:.2f}s" cx="{cx}" cy="{cy}" r="6" fill="var(--i-vio1)" stroke="var(--ink)" stroke-width="2"/>'
            for i, (cx, cy) in enumerate(m_pts)
        )
        s0_d = (
            '<rect x="70" y="46" width="780" height="360" rx="12" fill="var(--panel)" stroke="var(--ink)" stroke-width="2"/>'
            '<line x1="115" y1="370" x2="810" y2="370" stroke="var(--ink)" stroke-width="2"/>'
            '<line x1="115" y1="76" x2="115" y2="370" stroke="var(--ink)" stroke-width="2"/>'
            f'<text x="460" y="395" text-anchor="middle" font-size="12" fill="var(--mut)">input feature x ({t_esc})</text>'
            f'<text x="92" y="220" text-anchor="middle" font-size="12" fill="var(--mut)" transform="rotate(-90 92 220)">target y</text>'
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

        s2_d = (
            '<g class="fade" style="--d:0.1s">'
            '<line x1="115" y1="358" x2="800" y2="92" stroke="var(--acc)" stroke-width="4"/>'
            + _box(340, 248, 240, 46, "y_hat = w*x + b", "fitted linear trend", "var(--i-org0)", 0.15)
            + "</g>"
        )
        s2_m = '<g class="fade"><line x1="50" y1="355" x2="350" y2="120" stroke="var(--acc)" stroke-width="3.5"/></g>'

        res_lines = "".join(
            f'<line class="fade" style="--d:{0.06*i:.2f}s" x1="{cx}" y1="{cy}" x2="{cx}" y2="{int(358 - (cx-115)*0.388)}" stroke="var(--vio)" stroke-width="2.5" stroke-dasharray="4 3"/>'
            for i, (cx, cy) in enumerate(pts[1::2])
        )
        s3_d = f'<g id="residuals-g">{res_lines}{_box(540, 255, 220, 46, "residual e_i = y - y_hat", "signed vertical miss", "var(--i-vio0)", 0.2)}</g>'
        s3_m = _box(105, 285, 195, 44, "e_i = y - y_hat", "vertical residual", "var(--i-vio0)", 0.1)

        s4_d = (
            '<g id="loss-curve" class="fade" style="--d:0.1s">'
            '<rect x="520" y="72" width="305" height="172" rx="10" fill="var(--panel2)" stroke="var(--ink)" stroke-width="2"/>'
            '<path id="mse-bowl-path" d="M545 106 Q672 246 800 106" fill="none" stroke="var(--acc)" stroke-width="3.5"/>'
            '<circle class="pop" style="--d:0.2s" cx="672" cy="176" r="7" fill="var(--ok)" stroke="var(--ink)" stroke-width="2"/>'
            '<circle r="5" fill="var(--vio)" stroke="var(--ink)" stroke-width="1.5">'
            '<animateMotion dur="2.6s" repeatCount="indefinite" path="M555 114 Q612 178 672 176"/>'
            "</circle>"
            '<text x="672" y="216" text-anchor="middle" font-size="11" font-weight="700" fill="var(--ink)">MSE minimum w*</text>'
            "</g>"
        )
        s4_m = _box(60, 92, 280, 52, "Optimize MSE Loss", "step down convex bowl", "var(--i-grn0)", 0.1)

        s5_d = _box(135, 92, 280, 58, "Gradient & Penalty Check", short[5] if count > 5 else "Generalization", "var(--i-grn0)", 0.1)
        s5_m = _box(60, 158, 280, 52, "Gradient & Check", short[5] if count > 5 else "Generalization", "var(--i-grn0)", 0.1)

        base = [
            (s0_d, s0_m, []),
            (s1_d, s1_m, []),
            (s2_d, s2_m, ["cand-lines", "cand-lines-m"]),
            (s3_d, s3_m, []),
            (s4_d, s4_m, []),
            (s5_d, s5_m, []),
        ]
        extra_specs = [
            (
                _box(135, 165, 280, 52, "Parameter Update", short[6] if count > 6 else "w <- w - lr * grad", "var(--i-teal0)", 0.1),
                _box(60, 222, 280, 44, "Update Rule", short[6] if count > 6 else "w <- w - lr * g", "var(--i-teal0)", 0.1),
                [],
            ),
            (
                _box(520, 315, 305, 56, "Closed-Form / Reg", short[7] if count > 7 else "Matrix / Penalty", "var(--i-org0)", 0.1),
                _box(60, 276, 136, 44, "Matrix / Reg", short[7] if count > 7 else "Solver", "var(--i-org0)", 0.1),
                [],
            ),
            (
                _box(135, 232, 185, 48, "Code & Check", short[8] if count > 8 else "Verify & Code", "var(--i-vio0)", 0.1),
                _box(204, 276, 136, 44, "Code & Check", short[8] if count > 8 else "Check", "var(--i-vio0)", 0.1),
                [],
            ),
            (
                _box(135, 315, 280, 56, "Generalization Recap", short[9] if count > 9 else "Production", "var(--i-grn0)", 0.1),
                _box(60, 330, 280, 42, "Production Recap", short[9] if count > 9 else "Recap", "var(--i-grn0)", 0.1),
                [],
            ),
        ]
        while len(base) < count:
            idx = len(base) - 6
            if idx < len(extra_specs):
                base.append(extra_specs[idx])
            else:
                base.append((
                    _box(140, 320, 260, 46, short[len(base)], "summary stage", "var(--i-neu0)", 0.1),
                    _box(60, 332, 280, 40, short[len(base)], "", "var(--i-neu0)", 0.1),
                    [],
                ))
        return base[:count]

    if family == "neural":
        def col_nodes(x: int, n_nodes: int, fill: str, delay: float) -> str:
            top = 230 - (n_nodes - 1) * 35
            return "".join(
                f'<circle class="pop" style="--d:{delay + i*0.04:.2f}s" cx="{x}" cy="{top + i*70}" r="18" fill="{fill}" stroke="var(--ink)" stroke-width="2"/>'
                for i in range(n_nodes)
            )

        s0_d = '<rect x="55" y="45" width="810" height="370" rx="14" fill="var(--panel)" stroke="var(--ink)" stroke-width="2"/>' + col_nodes(150, 3, "var(--i-vio1)", 0.0) + '<text x="150" y="385" text-anchor="middle" font-size="12" font-weight="700" fill="var(--ink)">Inputs</text>'
        s0_m = '<rect x="20" y="45" width="360" height="380" rx="12" fill="var(--panel)" stroke="var(--ink)" stroke-width="2"/>' + _box(90, 75, 220, 48, "Input Tensor", t_esc, "var(--i-vio0)", 0.0)

        edges_1 = "".join(
            f'<line class="fade" style="--d:{0.03*(i+j):.2f}s" x1="168" y1="{160+i*70}" x2="342" y2="{125+j*70}" stroke="var(--mut)" stroke-width="1.6"/>'
            for i in range(3) for j in range(4)
        )
        s1_d = edges_1 + col_nodes(360, 4, "var(--i-org1)", 0.1) + '<text x="360" y="385" text-anchor="middle" font-size="12" font-weight="700" fill="var(--ink)">Linear + Norm</text>'
        s1_m = _arrow(200, 123, 200, 155) + _box(90, 155, 220, 48, "Linear + Norm", short[1], "var(--i-org0)", 0.1)

        s2_d = _box(450, 175, 145, 90, "Non-Linearity", short[2], "var(--i-teal0)", 0.1) + _arrow(378, 220, 450, 220, "ah-t")
        s2_m = _arrow(200, 203, 200, 235, "ah-t") + _box(90, 235, 220, 48, "Non-Linearity", short[2], "var(--i-teal0)", 0.1)

        s3_d = _arrow(595, 220, 675, 220, "ah-g") + col_nodes(700, 2, "var(--i-grn1)", 0.15) + '<text x="700" y="385" text-anchor="middle" font-size="12" font-weight="700" fill="var(--ink)">Output</text>'
        s3_m = _arrow(200, 283, 200, 315, "ah-g") + _box(90, 315, 220, 48, "Prediction Head", short[3], "var(--i-grn0)", 0.15)

        s4_d = '<path class="dash fade" style="--d:0.15s" d="M700 120 Q430 60 150 120" fill="none" stroke="var(--acc)" stroke-width="2.5" stroke-dasharray="6 4" marker-end="url(#ah-o)"/>' + _box(350, 58, 220, 36, "Backprop / Gradients", short[4], "var(--i-org0)", 0.15)
        s4_m = _box(40, 375, 150, 38, "Gradients", short[4], "var(--i-org0)", 0.1)

        s5_d = _box(610, 300, 220, 54, "Eval & Stability", short[5], "var(--i-vio0)", 0.1)
        s5_m = _box(210, 375, 150, 38, "Eval Check", short[5], "var(--i-vio0)", 0.1)
        base = [(s0_d, s0_m, []), (s1_d, s1_m, []), (s2_d, s2_m, []), (s3_d, s3_m, []), (s4_d, s4_m, []), (s5_d, s5_m, [])]
        while len(base) < count:
            idx = len(base)
            base.append((
                _box(195 + (idx - 6) * 140, 300, 190, 52, short[idx], "neural stage", "var(--i-neu0)", 0.1),
                _box(40, 375, 320, 38, short[idx], "", "var(--i-neu0)", 0.1),
                [],
            ))
        return base[:count]

    if family == "matrix":
        cells = "".join(
            f'<rect class="pop" style="--d:{0.02*(r*4+c):.2f}s" x="{130 + c*46}" y="{120 + r*46}" width="40" height="40" rx="6" fill="{"var(--i-vio1)" if r >= c else "var(--panel2)"}" stroke="var(--ink)" stroke-width="1.5"/>'
            for r in range(4) for c in range(4)
        )
        s0_d = '<rect x="55" y="45" width="810" height="370" rx="14" fill="var(--panel)" stroke="var(--ink)" stroke-width="2"/>' + _box(100, 65, 240, 42, "Input Matrix / Tokens", t_esc, "var(--i-vio0)", 0.0) + cells
        s0_m = '<rect x="20" y="45" width="360" height="380" rx="12" fill="var(--panel)" stroke="var(--ink)" stroke-width="2"/>' + _box(50, 75, 300, 52, "Input Tensor / Matrix", t_esc, "var(--i-vio0)", 0.0)

        s1_d = _arrow(330, 210, 405, 210, "ah-v") + _box(410, 125, 175, 170, "Projection / Op", short[1], "var(--i-org0)", 0.1)
        s1_m = _arrow(200, 127, 200, 160, "ah-v") + _box(50, 160, 300, 52, "Projection / Op", short[1], "var(--i-org0)", 0.1)

        s2_d = _arrow(585, 210, 650, 210, "ah-g") + _box(655, 125, 175, 76, "Output Block", short[2], "var(--i-grn0)", 0.1)
        s2_m = _arrow(200, 212, 200, 245, "ah-g") + _box(50, 245, 300, 52, "Output Block", short[2], "var(--i-grn0)", 0.1)

        s3_d = _box(655, 222, 175, 76, "Scaling / Mask", short[3], "var(--i-teal0)", 0.1)
        s3_m = _box(50, 310, 145, 48, "Scaling", short[3], "var(--i-teal0)", 0.1)

        s4_d = _box(100, 330, 340, 58, "Memory / Compute Bottleneck", short[4], "var(--i-org0)", 0.1)
        s4_m = _box(205, 310, 145, 48, "Compute", short[4], "var(--i-org0)", 0.1)

        s5_d = _box(470, 330, 360, 58, "Production Constraint", short[5], "var(--i-grn0)", 0.1)
        s5_m = _box(50, 370, 300, 44, "Production Tradeoff", short[5], "var(--i-grn0)", 0.1)
        base = [(s0_d, s0_m, []), (s1_d, s1_m, []), (s2_d, s2_m, []), (s3_d, s3_m, []), (s4_d, s4_m, []), (s5_d, s5_m, [])]
        while len(base) < count:
            idx = len(base)
            base.append((
                _box(410, 65, 220, 42, short[idx], "kernel / scale", "var(--i-neu0)", 0.1),
                _box(50, 370, 300, 44, short[idx], "", "var(--i-neu0)", 0.1),
                [],
            ))
        return base[:count]

    # Default "pipeline" family: cumulative multi-stage architecture flow + SMIL animateMotion packets
    packet_top = (
        '<circle r="5.5" fill="var(--vio)" stroke="var(--ink)" stroke-width="1.5">'
        '<animateMotion dur="2.2s" repeatCount="indefinite" path="M168 188 L790 188"/>'
        "</circle>"
    )
    packet_bot = (
        '<circle r="5.5" fill="var(--ok)" stroke="var(--ink)" stroke-width="1.5">'
        '<animateMotion dur="2.4s" repeatCount="indefinite" path="M190 322 L760 322"/>'
        "</circle>"
    )
    s0_d = (
        '<rect x="45" y="38" width="830" height="414" rx="14" fill="var(--panel)" stroke="var(--ink)" stroke-width="2"/>'
        + _box(75, 145, 175, 86, "1. Input / Problem", short[0], "var(--i-vio0)", 0.0)
    )
    s0_m = (
        '<rect x="20" y="32" width="360" height="408" rx="12" fill="var(--panel)" stroke="var(--ink)" stroke-width="2"/>'
        + _box(55, 52, 290, 50, "1. Input / Problem", short[0], "var(--i-vio0)", 0.0)
    )
    s1_d = _arrow(250, 188, 315, 188, "ah-v") + _box(320, 145, 185, 86, "2. Signals & Data", short[1], "var(--i-grn0)", 0.1) + packet_top
    s1_m = _arrow(200, 102, 200, 126, "ah-v") + _box(55, 126, 290, 50, "2. Signals & Data", short[1], "var(--i-grn0)", 0.1)

    s2_d = _arrow(505, 188, 565, 188, "ah-g") + _box(570, 145, 225, 86, "3. Core Mechanism", short[2], "var(--i-org0)", 0.1)
    s2_m = _arrow(200, 176, 200, 200, "ah-g") + _box(55, 200, 290, 50, "3. Core Mechanism", short[2], "var(--i-org0)", 0.1)

    s3_d = _box(75, 280, 215, 82, "4. Scoring / Update", short[3], "var(--i-teal0)", 0.1) + _arrow(677, 231, 250, 280, "ah-o")
    s3_m = _arrow(200, 250, 200, 274, "ah-o") + _box(55, 274, 290, 50, "4. Scoring / Update", short[3], "var(--i-teal0)", 0.1)

    s4_d = _arrow(290, 321, 355, 321, "ah-t") + _box(360, 280, 225, 82, "5. Tradeoffs & Scale", short[4], "var(--i-neu0)", 0.1) + packet_bot
    s4_m = _box(55, 338, 138, 52, "5. Scale", short[4], "var(--i-neu0)", 0.1)

    s5_d = _arrow(585, 321, 645, 321, "ah-g") + _box(650, 280, 195, 82, "6. Serving & Loop", short[5], "var(--i-grn0)", 0.1)
    s5_m = _box(207, 338, 138, 52, "6. Loop", short[5], "var(--i-grn0)", 0.1)

    base = [(s0_d, s0_m, []), (s1_d, s1_m, []), (s2_d, s2_m, []), (s3_d, s3_m, []), (s4_d, s4_m, []), (s5_d, s5_m, [])]
    extra_pipe = [
        (
            _box(75, 62, 235, 58, "7. Feature Store & Drift", short[6] if count > 6 else "Telemetry", "var(--i-vio0)", 0.1),
            _box(55, 398, 290, 34, short[6] if count > 6 else "Telemetry", "", "var(--i-vio0)", 0.1),
            [],
        ),
        (
            _box(335, 62, 240, 58, "8. Re-rank & Diversity", short[7] if count > 7 else "Re-rank", "var(--i-org0)", 0.1),
            _box(55, 398, 290, 34, short[7] if count > 7 else "Re-rank", "", "var(--i-org0)", 0.1),
            [],
        ),
        (
            _box(600, 62, 245, 58, "9. Online A/B & SLO", short[8] if count > 8 else "Online SLO", "var(--i-teal0)", 0.1),
            _box(55, 398, 290, 34, short[8] if count > 8 else "Online SLO", "", "var(--i-teal0)", 0.1),
            [],
        ),
        (
            '<path class="dash fade" style="--d:0.1s" d="M745 280 Q460 248 180 280" fill="none" stroke="var(--ok)" stroke-width="2.5" stroke-dasharray="5 4" marker-end="url(#ah-g)"/>'
            + _box(325, 382, 270, 52, "10. Closed Feedback Loop", short[9] if count > 9 else "Feedback Loop", "var(--i-grn0)", 0.15),
            _box(55, 398, 290, 34, short[9] if count > 9 else "Closed Loop", "", "var(--i-grn0)", 0.1),
            [],
        ),
    ]
    while len(base) < count:
        idx = len(base) - 6
        base.append(extra_pipe[idx] if idx < len(extra_pipe) else extra_pipe[-1])
    return base[:count]

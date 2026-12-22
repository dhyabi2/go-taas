# -*- coding: utf-8 -*-
"""go-taas platform architecture diagram (bilingual) -> SVG -> PNG.

The diagram matches the current deployment shape:

  * two audiences enter through two separate Envoy gateways: console / SDK /
    CLI / Skill on the control plane (TLS termination, `/` + `/admin` to
    taas-console, `/api/v1/*` straight to taas-server), and agents / SDK /
    chatbots on the data plane (inference hostname, `/v1/chat`, SSE);
  * the control plane runs taas-console, taas-server (20+ microservices in one
    Deployment), PostgreSQL, Redis, RabbitMQ, a multi-replica taas-controller
    (Lease leader election) and Kubernetes resources (LLMInferenceService,
    InferencePool, Job);
  * the data plane runs Envoy -> Wasm plugin (auth, rate limits, metering,
    routing) -> optional model-router -> vLLM / SGLang engines.

Run from the repository root (requires cairosvg):

    python3 assets/architecture/generate.py

It writes architecture-{en,zh}.{svg,png} next to this file. The site serves
its own copies under site/assets/architecture/; copy the PNGs after a change.
"""
import math
import os
from xml.sax.saxutils import escape

W, H = 1562, 732
FONT = ("font-family=\"'Helvetica Neue', Helvetica, Arial, 'PingFang SC', "
        "'Noto Sans CJK SC', 'Microsoft YaHei', 'WenQuanYi Zen Hei', sans-serif\"")

C_INK = "#0e1c22"
C_MUTED = "#5f7177"
C_TEAL = "#0f7c84"
C_TEAL_DARK = "#0a7078"
C_WHITE = "#ffffff"
C_TEAL_FILL = "#edf8f9"
C_BORDER = "#d6e0e2"
C_FRAME_STROKE = "#cbd7d9"
C_FRAME_FILL = "#f7fcfd"
C_ARROW = "#6f8085"

T = {
    "zh": dict(
        top_left=("控制台/SDK/CLI/Skill", "OpenAPI兼容 · 推理服务 · 计量计费 · 配额管理等控制面功能"),
        top_right=("智能体/SDK/Chatbot", "OpenAI 兼容 · 流式 SSE · 多模态"),
        url_left="https://taas.example.com",
        url_right="https://llm.example.com",
        plane_control=("控制面", "配置 · 计量 · 编排"),
        plane_data=("数据面", "推理流量"),
        envoy_control=("Envoy · 控制面", "TLS 终止 · 分别路由到 console 与 server"),
        console=("taas-console", ["静态页面", "管理 / 用户控制台"]),
        server=("taas-server · 20+微服务", "gRPC 9090 · REST 9091 · metrics 9092", "多副本"),
        branch_console="/ · /admin",
        branch_server="/api/v1/*",
        db="DB", postgres="PostgreSQL",
        redis=("Redis", "缓存 · 限流"),
        mq=("MQ · RabbitMQ", "期望状态 · 任务"),
        ctrl_title="taas-controller",
        ctrl_sub="消费 MQ · 调谐 K8s 对象 · 预热与清理",
        ctrl_replica="多副本 · Lease 选主",
        ctrl_badges=("主", "备", "备"),
        reconcile="调谐",
        k8s_title="Kubernetes 资源",
        k8s_sub="CRD: LLMInferenceService · InferencePool · Job (权重下载 / 预热)",
        envoy_data=("Envoy · 数据面", "推理主机名 · /v1/chat · SSE"),
        wasm=("Wasm 插件", "鉴权 · 限流 · 计量 · 路由"),
        router=("model-router（可选第二跳）", "按模型选端点 · 转发外部模型"),
        infer_req="推理请求",
        engines=("vLLM", "SGLang"),
        sizes=dict(top_title=19.5, top_sub=12.6, plane=16, plane_sub=12.5, envoy_title=17.5,
                   envoy_sub=12.2, card_title=16.6, card_sub=12.2, small=12.0,
                   url=13.0, k8s_title=15.5, engine=15.4),
        geom=dict(
            plane_ctrl_sub_x=118, plane_data_sub_x=1088,
            console_title_y=293, console_sub1_y=316, console_sub2_y=335,
            server_title_y=297, server_sub_y=325,
            replicas_label_y=286, replicas_sq_y=293,
            ctrl_replica_x=661,
            badge_widths=(40, 44, 44), badge_x0=753, badge_gap=8,
            k8s_sub_size=12.3,
        ),
    ),
    "en": dict(
        top_left=("Console / SDK / CLI / Skill", "OpenAPI-compatible · inference services · metering & billing · quotas · control-plane features"),
        top_right=("Agents / SDK / Chatbot", "OpenAI-compatible · streaming SSE · multimodal"),
        url_left="https://taas.example.com",
        url_right="https://llm.example.com",
        plane_control=("Control plane", "config · metering · orchestration"),
        plane_data=("Data plane", "inference traffic"),
        envoy_control=("Envoy · control plane", "TLS termination · routes to console and server"),
        console=("taas-console", ["static pages", "admin / user console"]),
        server=("taas-server · 20+ microservices", "gRPC 9090 · REST 9091 · metrics 9092", "Replicas"),
        branch_console="/ · /admin",
        branch_server="/api/v1/*",
        db="DB", postgres="PostgreSQL",
        redis=("Redis", "cache · rate limits"),
        mq=("MQ · RabbitMQ", "desired state · jobs"),
        ctrl_title="taas-controller",
        ctrl_sub="consume MQ · reconcile K8s objects · warmup & cleanup",
        ctrl_replica="Multi-replica · Lease",
        ctrl_badges=("Leader", "Standby", "Standby"),
        reconcile="reconcile",
        k8s_title="Kubernetes resources",
        k8s_sub="CRD: LLMInferenceService · InferencePool · Job (weight download / warmup)",
        envoy_data=("Envoy · data plane", "inference hostname · /v1/chat · SSE"),
        wasm=("Wasm plugin", "auth · rate limit · metering · routing"),
        router=("model-router (optional second hop)", "pick endpoint by model · forward external models"),
        infer_req="inference request",
        engines=("vLLM", "SGLang"),
        sizes=dict(top_title=19.5, top_sub=12.3, plane=15.5, plane_sub=12.2, envoy_title=17.2,
                   envoy_sub=12.0, card_title=16.2, card_sub=11.8, small=11.8,
                   url=13.0, k8s_title=15.3, engine=15.4),
        geom=dict(
            plane_ctrl_sub_x=162, plane_data_sub_x=1122,
            console_title_y=293, console_sub1_y=316, console_sub2_y=335,
            server_title_y=297, server_sub_y=325,
            replicas_label_y=286, replicas_sq_y=293,
            ctrl_replica_x=660,
            badge_widths=(54, 60, 60), badge_x0=748, badge_gap=6,
            k8s_sub_size=12.0,
        ),
    ),
}


def esc(s):
    return escape(str(s))


def text(x, y, s, size=13, fill=C_INK, weight="400", anchor="middle"):
    return (f'<text x="{x}" y="{y}" {FONT} font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{esc(s)}</text>')


def rect(x, y, w, h, fill, stroke="none", rx=12, sw=1.4, dash=None, shadow=False, opacity=None):
    a = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" ry="{rx}" '
         f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"')
    if dash:
        a += f' stroke-dasharray="{dash}"'
    if shadow:
        a += ' filter="url(#soft-shadow)"'
    if opacity is not None:
        a += f' opacity="{opacity}"'
    return a + '/>'


def box(x, y, w, h, title, sub="", fill=C_WHITE, stroke=C_BORDER, title_fill=C_INK,
        sub_fill=C_MUTED, tsize=16.5, ssize=12.2, rx=12, sw=1.4, dash=None,
        align="middle", pad=26, shadow=False, title_y=None, sub_y=None, subs=None):
    out = [rect(x, y, w, h, fill, stroke, rx=rx, sw=sw, dash=dash, shadow=shadow)]
    if align == "start":
        tx = x + pad
        anchor = "start"
    else:
        tx = x + w / 2
        anchor = "middle"
    if subs:
        ty = title_y if title_y is not None else y + h * 0.38
        out.append(text(tx, ty, title, size=tsize, fill=title_fill, weight="700", anchor=anchor))
        sy = sub_y if sub_y is not None else ty + ssize + 10
        for line in subs:
            out.append(text(tx, sy, line, size=ssize, fill=sub_fill, anchor=anchor))
            sy += ssize + 6
        return "\n".join(out)
    if sub:
        ty = title_y if title_y is not None else y + h * 0.42
        sy = sub_y if sub_y is not None else ty + ssize + 11
        out.append(text(tx, ty, title, size=tsize, fill=title_fill, weight="700", anchor=anchor))
        out.append(text(tx, sy, sub, size=ssize, fill=sub_fill, anchor=anchor))
    else:
        out.append(text(tx, y + h / 2 + tsize * 0.35, title, size=tsize, fill=title_fill, weight="700", anchor=anchor))
    return "\n".join(out)


def arrow(x1, y1, x2, y2, color=C_ARROW, sw=1.8, both=False, dash=None):
    a = (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" '
         f'stroke-width="{sw}" stroke-linecap="round"')
    if dash:
        a += f' stroke-dasharray="{dash}"'
    if both:
        a += ' marker-start="url(#arrowStart)"'
    a += ' marker-end="url(#arrow)"/>'
    return a


def build(lang):
    t = T[lang]
    z = t["geom"]
    s = t["sizes"]
    L = []
    L.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" '
             f'height="{H}" role="img" aria-label="{esc(t["top_left"][0])} — {esc(t["plane_control"][0])} / {esc(t["plane_data"][0])}">')
    L.append('''<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#f6fbfb"/>
    <stop offset="45%" stop-color="#f9fcfd"/>
    <stop offset="100%" stop-color="#f5fbfb"/>
  </linearGradient>
  <radialGradient id="glow-teal" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="#bfe9e9" stop-opacity="0.50"/>
    <stop offset="100%" stop-color="#bfe9e9" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="glow-blue" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="#d4e4fb" stop-opacity="0.50"/>
    <stop offset="100%" stop-color="#d4e4fb" stop-opacity="0"/>
  </radialGradient>
  <pattern id="grid" width="42" height="42" patternUnits="userSpaceOnUse">
    <path d="M 42 0 L 0 0 0 42" fill="none" stroke="#e6f0f1" stroke-width="1"/>
  </pattern>
  <filter id="soft-shadow" x="-8%" y="-25%" width="116%" height="170%">
    <feDropShadow dx="0" dy="2" stdDeviation="3.2" flood-color="#0d3b3f" flood-opacity="0.075"/>
  </filter>
  <marker id="arrow" markerWidth="9" markerHeight="9" refX="8.2" refY="4.5" orient="auto" markerUnits="userSpaceOnUse">
    <path d="M 0 0 L 9 4.5 L 0 9 Z" fill="#6f8085"/>
  </marker>
  <marker id="arrowStart" markerWidth="9" markerHeight="9" refX="0.8" refY="4.5" orient="auto" markerUnits="userSpaceOnUse">
    <path d="M 9 0 L 0 4.5 L 9 9 Z" fill="#6f8085"/>
  </marker>
</defs>''')
    L.append(f'<rect width="{W}" height="{H}" fill="url(#bg)"/>')
    L.append(f'<rect width="{W}" height="{H}" fill="url(#grid)" opacity="0.7"/>')
    L.append(f'<ellipse cx="70" cy="20" rx="500" ry="230" fill="url(#glow-teal)"/>')
    L.append(f'<ellipse cx="1520" cy="10" rx="330" ry="190" fill="url(#glow-blue)"/>')
    L.append(f'<ellipse cx="90" cy="690" rx="430" ry="180" fill="url(#glow-teal)" opacity="0.65"/>')

    # ---- entry boxes -----------------------------------------------------
    L.append(rect(80, 23, 676, 66, C_WHITE, "#e3ebec", rx=16, sw=1.3, shadow=True))
    L.append(rect(805, 23, 675, 66, C_WHITE, "#e3ebec", rx=16, sw=1.3, shadow=True))
    L.append(text(418, 54, t["top_left"][0], size=s["top_title"], fill=C_INK, weight="700"))
    L.append(text(418, 77, t["top_left"][1], size=s["top_sub"], fill=C_MUTED))
    L.append(text(1142, 54, t["top_right"][0], size=s["top_title"], fill=C_INK, weight="700"))
    L.append(text(1142, 77, t["top_right"][1], size=s["top_sub"], fill=C_MUTED))
    L.append(f'<line x1="40" y1="118" x2="1522" y2="118" stroke="#dde6e7" stroke-width="1"/>')

    # ---- plane labels & frames -------------------------------------------
    L.append(text(42, 154, t["plane_control"][0], size=s["plane"], fill=C_TEAL, weight="700", anchor="start"))
    L.append(text(z["plane_ctrl_sub_x"], 154, t["plane_control"][1], size=s["plane_sub"], fill=C_MUTED, anchor="start"))
    L.append(text(1010, 154, t["plane_data"][0], size=s["plane"], fill=C_TEAL, weight="700", anchor="start"))
    L.append(text(z["plane_data_sub_x"], 154, t["plane_data"][1], size=s["plane_sub"], fill=C_MUTED, anchor="start"))

    L.append(rect(41, 163, 941, 438, C_FRAME_FILL, C_FRAME_STROKE, rx=18, sw=1.4, dash="7 5"))
    L.append(rect(1008, 163, 511, 438, C_FRAME_FILL, C_FRAME_STROKE, rx=18, sw=1.4, dash="7 5"))

    # ---- top entry arrows + URLs -----------------------------------------
    L.append(arrow(504, 89, 504, 168))
    L.append(arrow(1263, 89, 1263, 168))
    L.append(text(522, 154, t["url_left"], size=s["url"], fill="#42545b", anchor="start"))
    L.append(text(1281, 154, t["url_right"], size=s["url"], fill="#42545b", anchor="start"))

    # ---- control plane: Envoy -> console / server -------------------------
    L.append(box(308, 168, 392, 52, t["envoy_control"][0], t["envoy_control"][1],
                 fill=C_TEAL_FILL, stroke=C_TEAL, tsize=s["envoy_title"], ssize=s["envoy_sub"],
                 rx=12, sw=1.7, title_y=194, sub_y=215))
    L.append(f'<path d="M504 220 L504 231 M222 231 L672 231" fill="none" stroke="{C_ARROW}" stroke-width="1.8" stroke-linecap="round"/>')
    L.append(arrow(222, 231, 222, 261))
    L.append(arrow(672, 231, 672, 261))
    L.append(text(232, 252, t["branch_console"], size=12.2, fill="#42545b", anchor="start"))
    L.append(text(682, 252, t["branch_server"], size=12.2, fill="#42545b", anchor="start"))
    L.append(box(81, 262, 283, 87, t["console"][0], subs=t["console"][1],
                 fill="#fbfefe", stroke=C_TEAL, tsize=s["card_title"], ssize=s["card_sub"],
                 rx=12, sw=1.4, title_y=z["console_title_y"], sub_y=z["console_sub1_y"]))
    L.append(box(403, 262, 538, 87, t["server"][0], t["server"][1],
                 fill=C_WHITE, stroke=C_BORDER, tsize=s["card_title"], ssize=s["card_sub"],
                 rx=13, sw=1.4, align="start", pad=26,
                 title_y=z["server_title_y"], sub_y=z["server_sub_y"], shadow=True))
    L.append(text(824, z["replicas_label_y"], t["server"][2], size=s["small"], fill=C_MUTED))
    for i in range(3):
        L.append(rect(796 + i * 26, z["replicas_sq_y"], 22, 22, C_WHITE, "#8fa2a6", rx=6, sw=1.3))

    # ---- database / queue / cache under the server ------------------------
    # DB cylinder
    L.append(f'<path d="M405 407 A34 8 0 0 1 473 407 L473 448 A34 8 0 0 1 405 448 Z" fill="{C_WHITE}" stroke="#9fb0b2" stroke-width="1.4"/>')
    L.append(f'<ellipse cx="439" cy="407" rx="34" ry="8" fill="{C_WHITE}" stroke="#9fb0b2" stroke-width="1.4"/>')
    L.append(text(439, 433, t["db"], size=14.5, fill=C_INK, weight="700"))
    L.append(text(439, 486, t["postgres"], size=12.8, fill=C_MUTED))
    # server <-> DB, MQ, Redis
    L.append(arrow(439, 349, 439, 399, both=True))
    L.append(arrow(658, 349, 658, 396, both=True))
    L.append(arrow(905, 349, 905, 396, both=True))
    L.append(box(508, 396, 302, 60, t["mq"][0], t["mq"][1], fill=C_WHITE, stroke=C_BORDER,
                 tsize=15.6, ssize=12.0, rx=12, sw=1.4, title_y=425, sub_y=449))
    L.append(box(842, 396, 128, 60, t["redis"][0], t["redis"][1], fill=C_WHITE, stroke=C_BORDER,
                 tsize=15.2, ssize=11.8, rx=11, sw=1.4, title_y=420, sub_y=443))
    L.append(arrow(658, 456, 658, 497))

    # ---- controller card ---------------------------------------------------
    L.append(box(403, 498, 538, 74, t["ctrl_title"], t["ctrl_sub"], fill=C_WHITE, stroke=C_BORDER,
                 tsize=s["card_title"], ssize=12.0, rx=12, sw=1.4, align="start", pad=26,
                 title_y=531, sub_y=560, shadow=True))
    L.append(text(z["ctrl_replica_x"], 507, t["ctrl_replica"], size=11.8, fill=C_MUTED))
    bx = z["badge_x0"]
    for i, (label, bw) in enumerate(zip(t["ctrl_badges"], z["badge_widths"])):
        if i == 0:
            L.append(rect(bx, 525, bw, 28, C_TEAL_DARK, C_TEAL_DARK, rx=8, sw=1.2))
            L.append(text(bx + bw / 2, 544, label, size=11.8, fill=C_WHITE, weight="700"))
        else:
            L.append(rect(bx, 525, bw, 28, C_WHITE, "#93a4a8", rx=8, sw=1.3, dash="4 3"))
            L.append(text(bx + bw / 2, 544, label, size=10.8, fill=C_MUTED, weight="600"))
        bx += bw + z["badge_gap"]

    # controller <-> Kubernetes resources
    L.append(arrow(672, 572, 672, 611, both=True))
    L.append(text(688, 592, t["reconcile"], size=12.4, fill=C_MUTED, anchor="start"))

    # ---- data plane --------------------------------------------------------
    L.append(box(1061, 168, 404, 63, t["envoy_data"][0], t["envoy_data"][1],
                 fill=C_TEAL_FILL, stroke=C_TEAL, tsize=s["envoy_title"], ssize=s["envoy_sub"],
                 rx=12, sw=1.7, title_y=200, sub_y=223))
    L.append(arrow(1263, 231, 1263, 317))
    L.append(box(1066, 318, 394, 58, t["wasm"][0], t["wasm"][1],
                 fill="#f1fbfc", stroke=C_TEAL, tsize=s["card_title"], ssize=s["card_sub"],
                 rx=12, sw=1.5, dash="5 4", title_y=346, sub_y=369))
    L.append(arrow(1263, 376, 1263, 463))
    L.append(box(1071, 464, 385, 59, t["router"][0], t["router"][1],
                 fill=C_WHITE, stroke="#c5d0d2", tsize=s["card_title"], ssize=s["card_sub"],
                 rx=12, sw=1.4, dash="5 4", title_y=491, sub_y=514))

    # ---- Kubernetes resources bar + engines --------------------------------
    L.append(rect(41, 611, 1477, 95, C_TEAL_FILL, "#d5e5e4", rx=16, sw=1.4, shadow=True))
    L.append(text(68, 649, t["k8s_title"], size=s["k8s_title"], fill=C_INK, weight="700", anchor="start"))
    L.append(text(68, 675, t["k8s_sub"], size=z["k8s_sub_size"], fill=C_MUTED, anchor="start"))
    L.append(box(1092, 638, 154, 57, t["engines"][0], fill=C_WHITE, stroke=C_BORDER,
                 tsize=s["engine"], rx=10, sw=1.4, shadow=False))
    L.append(box(1267, 638, 167, 57, t["engines"][1], fill=C_WHITE, stroke=C_BORDER,
                 tsize=s["engine"], rx=10, sw=1.4, shadow=False))
    # model-router -> engines (inference request path)
    L.append(f'<path d="M1263 523 L1263 611 M1169 611 L1350 611" fill="none" stroke="{C_ARROW}" stroke-width="1.8" stroke-linecap="round"/>')
    L.append(arrow(1169, 611, 1169, 637))
    L.append(arrow(1350, 611, 1350, 637))
    L.append(text(1280, 566, t["infer_req"], size=12.4, fill=C_MUTED, anchor="start"))

    L.append('</svg>')
    return "\n".join(L)


def main():
    out_dir = os.path.dirname(os.path.abspath(__file__))
    for lang in ("en", "zh"):
        svg_path = os.path.join(out_dir, f"architecture-{lang}.svg")
        png_path = os.path.join(out_dir, f"architecture-{lang}.png")
        svg = build(lang)
        with open(svg_path, "w", encoding="utf-8") as f:
            f.write(svg)
        print("wrote", svg_path)
        try:
            import cairosvg
        except ImportError:
            print("cairosvg not installed; SVG written but PNG skipped")
            continue
        cairosvg.svg2png(url=svg_path, write_to=png_path, scale=2)
        print("wrote", png_path)


if __name__ == "__main__":
    main()

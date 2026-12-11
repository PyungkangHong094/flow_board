"""Mermaid 그림에 테마 색을 붙인다.

데이터에는 노드의 역할 이름(`:::have`, `class A,B none`)만 쓴다. 이 모듈이
- 원문에 이미 적힌 classDef 줄을 지우고
- 쓰인 역할 이름마다 테마의 classDef 를 붙인다(역할 → 모양은 vocab.diagram_roles).
flowchart / graph 에만 붙인다. sequence·state·er 그림은 mermaid 초기화의 themeVariables 로 색을 맞춘다.
데이터 파일은 바꾸지 않는다. 출력물(data.js) 안의 원문만 바뀐다.
"""
import re

# 모양 → classDef 본문. 값은 tokens.css 와 같다
LOOKS = {
    "dark":    "fill:#1a1a1a,stroke:#1a1a1a,color:#ffffff",
    "plain":   "fill:#ffffff,stroke:#1a1a1a,stroke-width:1.6px,color:#1a1a1a",
    "cream":   "fill:#f4ecd9,stroke:#1a1a1a,stroke-width:1.6px,color:#1a1a1a",
    "lav":     "fill:#e0dcf3,stroke:#1a1a1a,stroke-width:1.6px,color:#1a1a1a",
    "green":   "fill:#e9f1e6,stroke:#1a1a1a,stroke-width:1.6px,color:#1a1a1a",
    "missing": "fill:#ffffff,stroke:#b9b9b9,stroke-width:1.4px,stroke-dasharray:6 4,color:#8a8a8a",
    "gate":    "fill:#c9504c,stroke:#1a1a1a,stroke-width:1.6px,stroke-dasharray:6 4,color:#ffffff,font-weight:bold",
    "actor":   "fill:#f4ecd9,stroke:#1a1a1a,stroke-width:2px,color:#1a1a1a,font-weight:bold",
    "ext":     "fill:#ffffff,stroke:#1a1a1a,stroke-width:2.5px,color:#1a1a1a",
    "guess":   "fill:#ffffff,stroke:#1a1a1a,stroke-width:1.6px,stroke-dasharray:2 3,color:#1a1a1a",
    "unknown": "fill:#ffffff,stroke:#6f6f6f,stroke-dasharray:2 3,color:#6f6f6f",
    "na":      "fill:#ffffff,stroke:#d9d9d9,color:#b9b9b9",
}

CLASSDEF = re.compile(r"^\s*classDef\s+\S+.*$\n?", re.M)


def used_classes(src):
    names = set(re.findall(r":::([A-Za-z_][\w-]*)", src))
    for line in re.findall(r"^\s*class\s+[^\n]+?\s+([A-Za-z_][\w-]*)\s*;?\s*$", src, re.M):
        names.add(line)
    return names


def theme(src, roles, states=None):
    """src 를 테마 classDef 로 바꿔 돌려준다. 모르는 역할 이름은 그대로 둔다(경고는 check 가)."""
    head = src.lstrip().split("\n", 1)[0].strip()
    if not re.match(r"^(flowchart|graph)\b", head):
        return src, []
    body = CLASSDEF.sub("", src).rstrip()
    unknown, defs = [], []
    for name in sorted(used_classes(body)):
        look = roles.get(name) or ((states or {}).get(name) or {}).get("look")
        if look in LOOKS:
            defs.append(f"classDef {name} {LOOKS[look]};")
        else:
            unknown.append(name)
    return body + ("\n" + "\n".join(defs) if defs else "") + "\n", unknown


# mermaid.initialize 에 넘기는 테마 값 (sequence·state·er 포함)
THEME_VARIABLES = {
    "fontFamily": '"Pretendard Variable", Pretendard, -apple-system, "Apple SD Gothic Neo", sans-serif',
    "fontSize": "14px",
    "background": "#e9f1e6",
    "primaryColor": "#ffffff",
    "primaryBorderColor": "#1a1a1a",
    "primaryTextColor": "#1a1a1a",
    "secondaryColor": "#f4ecd9",
    "tertiaryColor": "#ffffff",
    "lineColor": "#1a1a1a",
    "textColor": "#1a1a1a",
    "mainBkg": "#ffffff",
    "nodeBorder": "#1a1a1a",
    "clusterBkg": "#ffffff",
    "clusterBorder": "#1a1a1a",
    "edgeLabelBackground": "#ffffff",
    "actorBkg": "#f4ecd9",
    "actorBorder": "#1a1a1a",
    "actorTextColor": "#1a1a1a",
    "actorLineColor": "#1a1a1a",
    "signalColor": "#1a1a1a",
    "signalTextColor": "#1a1a1a",
    "labelBoxBkgColor": "#ffffff",
    "labelBoxBorderColor": "#1a1a1a",
    "loopTextColor": "#1a1a1a",
    "noteBkgColor": "#fffdf5",
    "noteBorderColor": "#1a1a1a",
    "noteTextColor": "#1a1a1a",
    "activationBkgColor": "#e0dcf3",
    "activationBorderColor": "#1a1a1a",
    "sequenceNumberColor": "#ffffff",
    "stateBkg": "#ffffff",
    "stateBorder": "#1a1a1a",
    "transitionColor": "#1a1a1a",
    "transitionLabelColor": "#1a1a1a",
    "compositeBackground": "#ffffff",
    "compositeTitleBackground": "#f4ecd9",
    "altBackground": "#f4ecd9",
    "attributeBackgroundColorOdd": "#ffffff",
    "attributeBackgroundColorEven": "#f7f7f4",
}

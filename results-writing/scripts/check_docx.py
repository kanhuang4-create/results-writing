#!/usr/bin/env python3
"""只读检查新建 Results 稿的 Word 正文结构。科学内容、上下标含义与版面需另查。"""
import argparse
import re
import zipfile
from xml.etree import ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
EMPTY = ET.Element("missing")
OFF = {"0", "false", "off", "no"}
SPECIAL = re.compile(r"[^\S ]|[\u00ad\u200b-\u200d\u2060\ufeff□■●•]")


def child(node, name):
    return next(node.iterfind(W + name), EMPTY)


def prop(layers, name):
    return next((node for layer in layers for node in layer.iterfind(W + name)), EMPTY)


def attr(layers, name, key="val", default=None):
    return next((node.get(W + key) for layer in layers for node in layer.iterfind(W + name)
                 if W + key in node.attrib), default)


def enabled(node):
    return node is not EMPTY and node.get(W + "val", "1").lower() not in OFF


def check_font(rpr, where, errors):
    fonts = child(rpr, "rFonts")
    if fonts.get(W + "eastAsia") not in {"宋体", "SimSun"}:
        errors.append(f"{where} 需显式设中文字体为宋体")
    if any(fonts.get(W + key) != "Times New Roman" for key in ("ascii", "hAnsi")):
        errors.append(f"{where} 需显式设 ascii 和 hAnsi 为 Times New Roman")
    if any(W + key in fonts.attrib for key in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme")):
        errors.append(f"{where} 有主题字体覆盖")
    if child(rpr, "sz").get(W + "val") != "24":
        errors.append(f"{where} 需显式设为 12 磅（sz=24）")


def check_paragraph(layers, where, errors):
    for name in ("keepNext", "keepLines", "pageBreakBefore", "suppressLineNumbers"):
        if enabled(prop(layers, name)):
            errors.append(f"{where} 需关闭 {name}")
    if attr(layers, "outlineLvl", default="9") != "9":
        errors.append(f"{where} 大纲级别应为正文")
    numbering = prop(layers, "numPr")
    if numbering is not EMPTY and child(numbering, "numId").get(W + "val") != "0":
        errors.append(f"{where} 存在编号或项目符号 numPr")
    if any(edge.get(W + "val") not in {"nil", "none"} for edge in prop(layers, "pBdr")):
        errors.append(f"{where} 存在段落边框 pBdr")
    for side in ("before", "after"):
        if (any(attr(layers, "spacing", side + suffix, "0") != "0" for suffix in ("", "Lines"))
                or attr(layers, "spacing", side + "Autospacing", "0").lower() not in OFF):
            errors.append(f"{where} 段前段后应为 0（{side}）")


def check(path, headings, italics):
    with zipfile.ZipFile(path) as archive:
        body = child(ET.fromstring(archive.read("word/document.xml")), "body")
        styles = ET.fromstring(archive.read("word/styles.xml"))
    records = {s.get(W + "styleId"): s for s in styles.iterfind(W + "style")}
    default = next((k for k, s in records.items() if s.get(W + "type") == "paragraph"
                    and s.get(W + "default", "0") not in OFF), "Normal")
    normal = next((k for k, s in records.items() if s.get(W + "type", "paragraph") == "paragraph"
                   and (k == "Normal" or child(s, "name").get(W + "val", "").lower() in {"normal", "正文"})), None)
    if normal is None:
        return ["styles.xml 缺少 Normal 正文样式"]

    def chain(key, name):
        seen = set()
        while key in records and key not in seen:
            seen.add(key)
            yield child(records[key], name)
            key = child(records[key], "basedOn").get(W + "val")

    defaults = child(styles, "docDefaults")
    pp = [*chain(normal, "pPr"), child(child(defaults, "pPrDefault"), "pPr")]
    rp = [*chain(normal, "rPr"), child(child(defaults, "rPrDefault"), "rPr")]
    errors, found = [], set()
    check_font(rp[0], "Normal", errors)
    check_paragraph(pp, "Normal", errors)
    paragraphs = list(body.iter(W + "p"))
    if not paragraphs:
        errors.append("正文没有段落")
    for number, p in enumerate(paragraphs, 1):
        where = f"第{number}段"
        ppr = child(p, "pPr")
        if child(ppr, "pStyle").get(W + "val", default) != normal:
            errors.append(f"{where} 应使用 Normal 正文样式")
        check_paragraph([ppr, *pp], where, errors)
        if not enabled(prop([ppr, *pp], "kinsoku")):
            errors.append(f"{where} 需启用中文标点首尾禁则 kinsoku")
        for tag in ("tab", "ptab", "br", "cr", "softHyphen"):
            if p.find(f".//{W}r/{W}{tag}") is not None:
                errors.append(f"{where} 有手动排版标记 w:{tag}")
        text, slanted = "", []
        for index, run in enumerate(p.iter(W + "r"), 1):
            part = "".join(t.text or "" for t in run.iterfind(W + "t"))
            if not part:
                continue
            place = f"{where}第{index}片段"
            rpr = child(run, "rPr")
            check_font(rpr, place, errors)
            layers = [rpr, *chain(child(rpr, "rStyle").get(W + "val"), "rPr"), *rp]
            if attr(layers, "lang", "eastAsia") != "zh-CN":
                errors.append(f"{place} 东亚语言应为 zh-CN")
            if attr(layers, "color") not in {None, "auto", "000000"}:
                errors.append(f"{place} 文字应为黑色")
            if number in headings and part.strip() and not enabled(child(rpr, "b")):
                errors.append(f"{place} 指定标题需直接加粗")
            text += part
            slanted.extend([enabled(prop(layers, "i"))] * len(part))
        if not text.strip():
            errors.append(f"{where} 空段")
        if re.search(r"^ | $|  |[一-鿿] [一-鿿]", text):
            errors.append(f"{where} 检查首尾、连续或中文间空格")
        for match in SPECIAL.finditer(text):
            errors.append(f"{where}第{match.start()+1}字符 特殊字符 U+{ord(match[0]):04X}")
        if re.search(r"\*\*|\*[\w.-]+\*", text):
            errors.append(f"{where} 检查残留的 Markdown 星号")
        for term in italics:
            for m in re.finditer(r"(?<![A-Za-z0-9_])" + re.escape(term) + r"(?![A-Za-z0-9_])", text):
                found.add(term)
                if not all(slanted[m.start():m.end()]):
                    errors.append(f"{where}第{m.start()+1}字符起 {term} 未全部斜体")
    errors.extend(f"指定的第{n}段不存在" for n in sorted(headings) if not 1 <= n <= len(paragraphs))
    errors.extend(f"未找到指定斜体词 {word}" for word in italics if word not in found)
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("docx")
    parser.add_argument("--headings", help="直接加粗的标题段号，正文从 1 计，含空段和表格，如 1,3")
    parser.add_argument("--italics", help="所有出现处均需斜体的完整词，区分大小写，以英文逗号分隔")
    args = parser.parse_args()
    try:
        headings = {int(x) for x in args.headings.split(",")} if args.headings else set()
        terms = [x.strip() for x in args.italics.split(",")] if args.italics else []
        if "" in terms:
            raise ValueError("斜体词不能为空")
        errors = check(args.docx, headings, terms)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, ET.ParseError, RuntimeError) as exc:
        print(f"请检查 DOCX 文件或参数，无法完成检查（{exc}）")
        return 1
    print(f"仅检查 Word 正文结构。指定标题 {len(headings)} 段，斜体词 {len(terms)} 项，未指定项未核对。")
    print("\n".join(errors) if errors else "所查项目通过。仍需人工核对科学内容、上下标和渲染版面。")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())

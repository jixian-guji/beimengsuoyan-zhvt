# -*- coding: utf-8 -*-
r"""《北夢瑣言》竖排雕版 1 册 + 独立总目 生成器（2026-12-26）。

定稿版式（与《夢溪筆談》《劇談錄》等同套）：
  · 每段只写一行 \hspace*{2em}…\\，折列全交 class；末段 \par 收尾。
  · 宫墙红 #9A2E2E 版框 + class 原生 title 框钤印 + 书口 18pt/16pt \hfil 居中。
  · 封面标题 2.0 倍（54.4pt，3 字书名入框）；卷题独占列。
  · 底本：D:/git/core-books/笔记/北梦琐言-宋-孙光宪.txt
    （UTF-8，简体，序 + 卷一~卷二十，465 段 81,191 汉字）。
  · 清洗：〔〕取补文、部件组合去括号、方括号占位→□、PUA→□、
    重文号々展开、OCR 噪声→□；繁体终形后查字体 cmap 缺字 → □。
  · 简繁 opencc s2t（保护说义「云」）；现代标点 → 圆圈句读（保留《》【】○◇）。
  · 目录：序 + 卷一~卷二十 + 卷二十内 21 条 ○条目，正文 PDF 回查实际首见页。
"""
import collections
import pathlib
import re
import shutil
import subprocess
import sys

import opencc

BASE = pathlib.Path(__file__).resolve().parent
ROOT = BASE.parent
OUT = ROOT / "源码"
DIST = ROOT / "成品"
SRC = pathlib.Path("D:/git/core-books/笔记/北梦琐言-宋-孙光宪.txt")
SEAL = ROOT / "模板" / "yshs.png"
MAIN_FONT_PATH = "C:/Users/Administrator/texmf/fonts/opentype/public/GenRyuMin2TW/"
XIELATEX = "xelatex"

CN = "一二三四五六七八九十"
BOX = "□"
HOLD = "\x02"
KEEP_SYMBOLS = set("，。、：；？！《》【】○◇·□（）“”‘’")

YUN_CLOUD_AFTER = (
    "南中州县陽龍夢氣表巖溪霄霧安漢峰洞嶺內臺城岡谷水海門寺宮觀樓橋棧"
    "騎旗車師物霓霞煙影色勢路程逵衢階閣榭廊窗軒亭蓋際居頂岫澤杜和兩雨"
    "雪霜露風日星天垓極端杪外間底頭"
)
YUN_CLOUD_BEFORE = "白密縉青蒼黃瑞祥浮屯積連凌攀乘駕騰飛景卿慶彩紫玄素紅丹翠碧煙風霄漢"

# 条目标题行判据：汉字 ≤16 且不含句末标点
TITLE_MAX_HAN = 16
SENT_PUNCT = "。？！；"


PREAMBLE = r"""\documentclass{zhvt-classic}
\usepackage{xcolor}
\usepackage{graphicx}
\definecolor{gongqianghong}{HTML}{9A2E2E}
\ExplSyntaxOn
\color_set:nnn { gongqianghong } { HTML } { 9A2E2E }
\ExplSyntaxOff
\zhvtset{
  grid color       = gongqianghong,
  main font        = GenRyuMin2TW-SB,
  main font path   = @MAIN_FONTPATH@,
  jiazhu font      = GenRyuMin2TW-M,
  jiazhu font path = @MAIN_FONTPATH@,
  shukou page number chars = 5,
  shukou title chars = 4,
}

\title{北夢瑣言}[@DISPLAY@][2.0]
\author{五代·孫光憲　撰}
\maker{闲叟漫记·重製}

\ExplSyntaxOn
\AtBeginDocument{
  \dim_set:Nn \l__zhvt_shukou_chapter_title_start_dim
    { \l__zhvt_shukou_title_height_dim + \l__zhvt_font_size_dim * 2 }
  \dim_set:Nn \l__zhvt_shukou_page_number_start_dim
    { \l__zhvt_shukou_chapter_title_start_dim + \l__zhvt_shukou_chapter_title_height_dim }
}
\NewDocumentCommand { \smartclear } { } {
  \int_compare:nNnTF { \value{thisframe} } = { 2 }
    { \newpage\newpage }
    { \clearpage }
}
\ExplSyntaxOff

\ExplSyntaxOn
% 卷/条目标题命令：#1=书口短题，#2=卷端完整题；目录单列（与《夢溪筆談》同定义）
\NewDocumentCommand { \juan } { mm } {
  \smartclear
  \tl_set:Nn \l__zhvt_chapter_title_tl { #1 }
  \tl_set:Nn \l_tmpa_tl { #2 }
  \tl_set:Nx \l_tmpb_tl { \zhnum { page } }
  \tl_put_left:Nn \l_tmpb_tl { \hspace { 1em } }
  \tl_put_left:Nn \l_tmpb_tl { #2 }
  \tl_put_left:Nn \l_tmpb_tl { \par \hspace { 2em } \fontsize{27.2pt}{14.4mm}\selectfont }
  \addtocontents { toc } { \l_tmpb_tl }
  \skip_horizontal:n { \l__zhvt_font_size_dim * 4 }
  \l_tmpa_tl
  \par
  \thispagestyle { empty }
}
\ExplSyntaxOff

\begin{document}
\xeCJKDeclareCharClass{CJK}{"25A1,"25CB,"25C7,"25CE}

\ExplSyntaxOn
\cs_set_protected:Npn \__zhvt_set_shukou_content: {
  \setstaticcontents * { title } {
    \vbox_to_ht:nn { \l__zhvt_baseline_skip_dim } {
      \vskip 14.2pt
      \hbox_to_wd:nn { \l__zhvt_shukou_title_height_dim } {
        \hfil
        \rotatebox [ origin = c ] { 90 } {
          \includegraphics [ width = 7mm , height = 33.8mm ] { yshs.png }
        }
        \hfil
      }
    }
  }
  \setdynamiccontents * { chapter }
  { \color{gongqianghong} \vbox { \vskip 8.2pt \hbox to \l__zhvt_shukou_chapter_title_height_dim
      { \hfil \fontsize{18pt}{18pt}\selectfont \l__zhvt_title_str \quad \l__zhvt_chapter_title_tl \hfil } } }
  \setdynamiccontents * { page~number }
  { \color{gongqianghong} \vbox { \vskip 9.2pt \hbox to \l__zhvt_shukou_page_number_height_dim
      { \hfil \fontsize{16pt}{16pt}\selectfont \zhnum { page } \hfil } } }
}
\__zhvt_set_shukou_content:
\ExplSyntaxOff

\maketitle
\tableofcontents
"""


TOC_PREAMBLE_EXTRA = r"""
\RenewDocumentCommand \tableofcontents { } {
  \clearpage
  目錄
  \input{mulu.toc}
  \clearpage
}
"""


def head(display):
    return (PREAMBLE.replace("@MAIN_FONTPATH@", MAIN_FONT_PATH)
                    .replace("@DISPLAY@", display))


def int2cn(n):
    d = "零一二三四五六七八九"
    s = ""
    if n >= 100:
        a, n = divmod(n, 100)
        s += (d[a] if a > 1 else "") + "百"
        if n == 0:
            return s
        if n < 10:
            s += "零"
    if n >= 10:
        a, n = divmod(n, 10)
        s += (d[a] if a > 1 else "") + "十"
    if n:
        s += d[n]
    return s


def cn2int(s):
    s = s.replace("零", "").replace("〇", "")
    d = {c: i for i, c in enumerate(CN, 1)}
    total = 0
    if "百" in s:
        a, b = s.split("百", 1)
        total += (d.get(a, 1) if a else 1) * 100
        s = b
    if "十" in s:
        a, b = s.split("十", 1)
        total += (d.get(a, 1) if a else 1) * 10
        s = b
    if s:
        total += d.get(s, 0)
    return total


CC = opencc.OpenCC("s2t")


def is_pua(c):
    return "\ue000" <= c <= "\uf8ff"


def is_han(c):
    return "\u4e00" <= c <= "\u9fff" or 0x3400 <= ord(c) <= 0x4DBF or ord(c) > 0x20000


def load_cmap():
    from fontTools.ttLib import TTFont
    return TTFont(str(pathlib.Path(MAIN_FONT_PATH) / "GenRyuMin2TW-SB.otf")).getBestCmap()


def clean_text(s, log):
    def ctx(tok):
        i = s.find(tok)
        if i < 0:
            return s[:80]
        a, b = max(0, i - 18), min(len(s), i + len(tok) + 22)
        return ("…" if a else "") + s[a:b] + ("…" if b < len(s) else "")

    def m_sq(m):
        log[("〔〕取补文", m.group(1))] += 1
        return m.group(1)
    s = re.sub(r"〔([^〕]{0,20})〕", m_sq, s)

    def m_part(m):
        inner = (m.group(1) if m.group(1) is not None else m.group(2)).strip()
        log[("部件组合去括号", m.group())] += 1
        return inner if inner else BOX
    s = re.sub(r"\{([^{}]{0,16})\}|<([^<>]{0,16})>", m_part, s)

    def m_brk(m):
        log[("方括号占位→□", m.group())] += 1
        return BOX
    s = re.sub(r"\[[^\]]{0,20}\]", m_brk, s)

    rest = [c for c in s if is_pua(c)]
    if rest:
        for c in set(rest):
            log[("PUA→□", "U+%04X %s" % (ord(c), ctx(c)))] += rest.count(c)
        s = "".join(BOX if is_pua(c) else c for c in s)

    while "々" in s:
        s2 = re.sub(r"(.)々", lambda m: m.group(1) * 2, s)
        if s2 == s:
            s = s.replace("々", BOX)
            break
        s = s2

    bad = [c for c in s if not is_han(c) and c not in KEEP_SYMBOLS and not c.isspace()]
    if bad:
        for c in set(bad):
            log[("OCR噪声→□", "%s %s" % (c, ctx(c)))] += bad.count(c)
        s = "".join(BOX if (not is_han(c) and c not in KEEP_SYMBOLS and not c.isspace()) else c
                    for c in s)
    return s.strip()


def check_glyphs(s, log, cmap):
    miss = sorted({c for c in s if is_han(c) and ord(c) not in cmap})
    if miss:
        for c in miss:
            i = s.find(c)
            ctx = ("…" if i > 25 else "") + s[max(0, i - 25):min(len(s), i + 65)]
            log[("字体缺字形→□", "%s U+%04X %s" % (c, ord(c), ctx))] += s.count(c)
        for c in miss:
            s = s.replace(c, BOX)
    return s


def to_fan(s):
    s = s.replace("云", HOLD)
    s = CC.convert(s)
    out = []
    for i, c in enumerate(s):
        if c == HOLD:
            nxt = s[i + 1] if i + 1 < len(s) else ""
            prv = s[i - 1] if i else ""
            out.append("雲" if (nxt in YUN_CLOUD_AFTER or prv in YUN_CLOUD_BEFORE) else "云")
        else:
            out.append(c)
    return "".join(out)


def to_judu(s):
    for ch in "“”‘’（）()…—":
        s = s.replace(ch, "")
    s = s.replace("：", "。").replace("！", "。").replace("？", "。")
    s = s.replace("；", "、").replace("，", "、")
    s = s.replace(":", "。").replace("!", "。").replace("?", "。")
    s = s.replace(",", "、").replace(".", "。")
    return s


def han_count(s):
    return sum(1 for c in s if "\u4e00" <= c <= "\u9fff")


def is_title_line(t):
    """条目标题行：汉字 ≤16 且无句末标点。"""
    if any(p in t for p in SENT_PUNCT):
        return False
    return han_count(t) <= TITLE_MAX_HAN


def parse():
    lines = open(SRC, encoding="utf-8").read().splitlines()
    cmap = load_cmap()
    log = collections.Counter()

    items = []
    cur_v = None  # current volume dict: {"title":..., "short":..., "paras":[], "entries":[]}

    # Parse: 序 → first volume; 卷一~卷二十 → volumes; ○ entries within volumes
    for raw in lines:
        t = raw.strip().replace("\ufeff", "")
        if not t:
            continue

        # 序
        if t == "序":
            cur_v = {"title": "序", "short": "序", "paras": [], "entries": []}
            items.append(("juan", "序", "序"))
            continue

        # 卷 markers
        m_j = re.match(r"^卷([一二三四五六七八九十]+)$", t)
        if m_j:
            title = check_glyphs(to_fan(t), log, cmap)
            cur_v = {"title": title, "short": m_j.group(0), "paras": [], "entries": []}
            items.append(("juan", m_j.group(0), title))
            continue

        if cur_v is None:
            continue

        # ○ entry markers (only in 卷二十)
        if t.startswith("○"):
            entry_title = check_glyphs(to_fan(t[1:].strip()), log, cmap)
            cur_v["entries"].append({"title": entry_title, "paras": []})
            items.append(("entry", entry_title[:4], entry_title))
            continue

        # Title line (short, no sentence-ending punctuation)
        if is_title_line(t):
            title = check_glyphs(to_fan(re.sub(r"[　\s]+", "　", t)), log, cmap)
            cur_v["entries"].append({"title": title, "paras": []})
            items.append(("entry", title[:4], title))
            continue

        # Paragraph
        c = to_judu(to_fan(clean_text(t, log)))
        c = check_glyphs(c, log, cmap)
        if c:
            if cur_v["entries"]:
                cur_v["entries"][-1]["paras"].append(c)
            else:
                cur_v["paras"].append(c)
            items.append(("para", "", c))

    return items, log


def body_lines(items):
    out = []
    npara = nchar = nentry = 0
    for kind, short, text in items:
        if kind == "juan":
            out.append("\\juan{%s}{%s}" % (short, text))
        elif kind == "entry":
            out.append("\\juan{%s}{%s}" % (short, text))
            nentry += 1
        else:
            out.append("\\hspace*{2em}%s" % text)
            npara += 1
            nchar += han_count(text)
    # 末段 \par 收尾
    for i in range(len(out) - 1, -1, -1):
        if out[i].startswith("\\hspace*{2em}"):
            out[i] += "\\par"
            break
    return out, nentry, nchar, npara


def compile_tex(tex_path, jobname):
    cwd = str(tex_path.parent)
    log = ""
    for _ in range(2):
        r = subprocess.run([XIELATEX, "-cnf-line=pool_size=12000000",
                            "-interaction=nonstopmode", "-jobname", jobname,
                            "-output-directory", cwd, str(tex_path)],
                           capture_output=True, cwd=cwd)
        log = r.stdout.decode("utf-8", "ignore") + r.stderr.decode("utf-8", "ignore")
    pdf = pathlib.Path(cwd) / (jobname + ".pdf")
    pages = -1
    if pdf.exists():
        try:
            import pymupdf
            with pymupdf.open(str(pdf)) as d:
                pages = len(d)
        except Exception:
            pages = -1
    return pages, log


def pad_toc(toc_path, width=13, cell="\u3000"):
    """目录条目标题补齐到定长，页码纵向对齐成直线。用全角空格 U+3000 做补齐，
    每格占一字符宽，不受标点后 \hspace 被吃掉的影响。"""
    lines = toc_path.read_text(encoding="utf-8").splitlines()
    out = []
    n = 0
    for line in lines:
        m = re.search(r"(selectfont )(.+?)(\s*\\hspace\s*\{1em\})", line)
        if not m:
            out.append(line)
            continue
        title = "".join(m.group(2).split())
        title_han = sum(1 for c in title if "\u4e00" <= c <= "\u9fff")
        k = max(0, width - title_han)
        if k:
            n += 1
            line = (line[:m.start(2)] + m.group(2)
                    + cell * k + m.group(3) + line[m.end(3):])
        out.append(line)
    toc_path.write_text("\n".join(out) + "\n", encoding="utf-8")
    return n


def fix_toc_pages(pdf_path, toc_path, skip_pages):
    import pymupdf
    with pymupdf.open(str(pdf_path)) as d:
        pages = ["".join(p.get_text().split()) for p in d]
        n = len(pages)
    lines = toc_path.read_text(encoding="utf-8").splitlines()
    fixed = 0
    for i, line in enumerate(lines):
        m = re.search(r"selectfont (.+?)\s*\\hspace\s*\{1em\}(\S+)", line)
        if not m:
            continue
        title = "".join(m.group(1).split())
        old = cn2int(m.group(2))
        # 章节标题独占列（\juan → \smartclear → \clearpage），标题在页面开头
        hit = next((p + 1 for p in range(skip_pages, n)
                    if pages[p].startswith(title)), None)
        if hit and hit != old:
            lines[i] = line[:m.start(2)] + int2cn(hit) + line[m.end(2):]
            fixed += 1
    toc_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return fixed


def write_logs(log, nentry):
    lines = ["《北夢瑣言》底本清洗汇总",
             "底本：D:/git/core-books/笔记/北梦琐言-宋-孙光宪.txt",
             "口径：〔〕取补文、部件组合去括号、方括号占位→□、PUA→□、重文号展开、"
             "OCR 噪声→□、字体缺字→□；底本原样保留。",
             "=" * 72, ""]
    by_kind = collections.defaultdict(list)
    for (kind, tok), n in log.most_common():
        by_kind[kind].append((tok, n))
    for kind, items_ in by_kind.items():
        lines.append("【%s】共 %d 类 / %d 处" % (kind, len(items_), sum(x[1] for x in items_)))
        for tok, n in items_[:60]:
            lines.append("   %-24s × %d" % (tok[:24], n))
        if len(items_) > 60:
            lines.append("   … 其余 %d 类" % (len(items_) - 60))
        lines.append("")
    (BASE / "清洗汇总.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    items, log = parse()
    write_logs(log, 0)
    nentry = sum(1 for k, _, _ in items if k == "entry")
    njuan = sum(1 for k, _, _ in items if k == "juan")
    nchar = sum(han_count(t) for k, _, t in items if k == "para")
    npara = sum(1 for k, _, _ in items if k == "para")
    print("卷 %d | 条目 %d | 段 %d | 汉字 %d | 清洗类别 %d" %
          (njuan, nentry, npara, nchar, len(log)), flush=True)
    shutil.copyfile(SEAL, OUT / "yshs.png")

    body, nentry2, nchar2, npara2 = body_lines(items)
    tex = head("北夢瑣言") + "\n" + "\n".join(body) + "\n\\end{document}\n"
    tex_path = OUT / "北夢瑣言.tex"
    tex_path.write_text(tex, encoding="utf-8")
    pages, lg = compile_tex(tex_path, "beimengsuoyan")
    over = lg.count("Overfull")
    missing = lg.count("Missing character")
    err = len(re.findall(r"^!", lg, re.M))
    print("正文: %d 条目 %d 段 %d 汉字 → %d 页 (Overfull %d / Missing %d / Error %d)" %
          (nentry, npara, nchar, pages, over, missing, err), flush=True)

    import pymupdf
    pdf_path = OUT / "beimengsuoyan.pdf"
    first_para = re.sub(r"[^一-鿿]", "", next(t for k, _, t in items if k == "para"))[:12]
    with pymupdf.open(str(pdf_path)) as d:
        skip = next((p.number for p in d
                     if first_para in "".join(p.get_text().split())), 0)

    toc_path = OUT / "beimengsuoyan.toc"
    fixed = fix_toc_pages(pdf_path, toc_path, skip_pages=skip)
    print("目录回查：正文起始索引 %d，修正 %d 处" % (skip, fixed), flush=True)

    npad = pad_toc(toc_path)
    print("目录定长补齐：%d 条 → 13 字，页码纵对齐" % npad, flush=True)

    toc_text = toc_path.read_text(encoding="utf-8")
    (OUT / "mulu.toc").write_text(toc_text, encoding="utf-8")

    # 正文改用 \input{mulu.toc} 重编，使嵌入目录也显示对齐的页码
    tex2 = (head("北夢瑣言")
            .replace("\n\\tableofcontents\n", "\n" + TOC_PREAMBLE_EXTRA + "\n\\tableofcontents\n")
            + "\n" + "\n".join(body) + "\n\\end{document}\n")
    tex_path.write_text(tex2, encoding="utf-8")
    pages, lg = compile_tex(tex_path, "beimengsuoyan")
    over = lg.count("Overfull")
    missing = lg.count("Missing character")
    err = len(re.findall(r"^!", lg, re.M))
    print("正文(重编): %d 页 (Overfull %d / Missing %d / Error %d)" %
          (pages, over, missing, err), flush=True)

    mulu = (head("北夢瑣言　總目")
            .replace("\n\\tableofcontents\n", "\n" + TOC_PREAMBLE_EXTRA + "\n\\tableofcontents\n")
            + "\n\\end{document}\n")
    mp = OUT / "北夢瑣言_總目.tex"
    mp.write_text(mulu, encoding="utf-8")
    p2, lg2 = compile_tex(mp, "beimengsuoyan_mulu")
    print("總目: %d 条 → %d 页 (Overfull %d / Error %d)" %
          (len(toc_text.splitlines()), p2, lg2.count("Overfull"),
           len(re.findall(r"^!", lg2, re.M))), flush=True)

    DIST.mkdir(exist_ok=True)
    shutil.copyfile(pdf_path, DIST / "北夢瑣言.pdf")
    shutil.copyfile(OUT / "beimengsuoyan_mulu.pdf", DIST / "北夢瑣言_總目.pdf")


if __name__ == "__main__":
    main()

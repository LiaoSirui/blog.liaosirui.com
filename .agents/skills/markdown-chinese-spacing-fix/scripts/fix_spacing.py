#!/usr/bin/env python3
"""中文排版批量检查/修复:中英文、中文与数字之间补空格。

保护区(绝不修改内部内容):
- 围栏代码块 (``` / ~~~)
- 行内代码 (`...`)
- URL(http/https、自动链接 <...>、Markdown 链接目标)
- 图片 ![alt](url) 整体(alt 与路径都不动)

规则(只插入空格,永不删除/移动任何字符):
A. 汉字 <-> ASCII 字母/数字 紧邻 -> 插入一个空格
B. 汉字 <-> 行内代码 紧邻 -> 插入一个空格
C. 汉字 <-> 强调标记包裹的 ASCII(**x**、*x*、~~x~~) -> 标记外侧加空格
D. 汉字 <-> Markdown 链接/图片 紧邻 -> 链接外侧加空格

--fix 模式下逐行强制校验:
1. 去掉所有空白后,新旧行必须完全一致(证明只插入了空格)
2. 新旧行的 URL、行内代码、链接目标集合必须一致(证明语法未被破坏)
任何一行校验失败 -> 立即中止,不写入任何文件。
"""
import os
import re
import sys

HAN_CLASS = r'\u4e00-\u9fff\u3400-\u4dbf\uf900-\ufaff'
HAN_RE = re.compile(f'[{HAN_CLASS}]')

RE_CODE_SPAN = re.compile(r'(`+)(.+?)\1')
RE_URL = re.compile(r'https?://[^\s<>\[\]()`]+')
RE_AUTOLINK = re.compile(r'<((?:https?|ftp|mailto):[^>\s]+)>')
RE_LINK_DEST_ANGLE = re.compile(r'(!?\[[^\]]*\]\()\s*<[^>]*>\s*(\))')
RE_LINK_DEST_PLAIN = re.compile(r'(!?\[[^\]]*\]\()([^)\s][^)]*)(\))')
RE_EMPH_BEFORE = re.compile(f'(?<=[{HAN_CLASS}])(\\*{{1,3}}|_{{1,3}}|~~)(?=[A-Za-z0-9])')
RE_EMPH_AFTER = re.compile(f'(?<=[A-Za-z0-9])(\\*{{1,3}}|_{{1,3}}|~~)(?=[{HAN_CLASS}])')
RE_LINK = re.compile(r'!?\[[^\]]*\]\([^)]*\)')
RE_IMAGE = re.compile(r'!\[[^\]]*\]\([^)]*\)')
RE_LINK_TARGET = re.compile(r'(?<!!)\[[^\]]*\]\(([^)]*)\)')
RE_FENCE = re.compile(r'^\s*(```|~~~)')


def is_han(s, i):
    return 0 <= i < len(s) and HAN_RE.match(s[i]) is not None


def is_alnum(s, i):
    if not (0 <= i < len(s)):
        return False
    c = s[i]
    return c.isascii() and c.isalnum()


def protected_spans(line):
    """返回 [(start, end)] 受保护区间(行内代码、URL、链接目标),互不重叠。"""
    spans = []
    for m in RE_CODE_SPAN.finditer(line):
        spans.append(m.span())
    for m in RE_URL.finditer(line):
        spans.append(m.span())
    for m in RE_AUTOLINK.finditer(line):
        spans.append(m.span(1))
    for m in RE_LINK_DEST_ANGLE.finditer(line):
        spans.append(m.span(0))
    for m in RE_LINK_DEST_PLAIN.finditer(line):
        spans.append(m.span(2))
    for m in RE_IMAGE.finditer(line):
        spans.append(m.span())  # 图片(含 alt)整体保护
    spans.sort()
    # 保留全部区间(允许重叠):小区间(如 URL 在空格处截断)不能吞掉
    # 大区间(如含空格的完整链接目标),否则大区间尾部会暴露给规则 A
    return spans


def in_spans(spans, i):
    for s, e in spans:
        if s <= i < e:
            return True
        if s > i:
            break
    return False


def fix_text_segment(seg, stats):
    """对一段非保护文本应用规则 A,返回新文本。"""
    out = []
    for i, c in enumerate(seg):
        out.append(c)
        nxt = seg[i + 1] if i + 1 < len(seg) else ''
        if is_han(seg, i) and nxt.isascii() and nxt.isalnum():
            out.append(' ')
            stats['han_then_alnum'] = stats.get('han_then_alnum', 0) + 1
            k = 'digit' if nxt.isdigit() else 'letter'
            stats[k] = stats.get(k, 0) + 1
        elif is_alnum(seg, i) and is_han(seg, i + 1):
            out.append(' ')
            stats['alnum_then_han'] = stats.get('alnum_then_han', 0) + 1
    return ''.join(out)


def process_line(line, stats):
    # 规则 A:把行切成 保护段/文本段,仅对文本段插入空格
    spans = protected_spans(line)
    new_line = []
    seg_chars = []
    i = 0

    def flush_seg():
        if seg_chars:
            new_line.append(fix_text_segment(''.join(seg_chars), stats))
            seg_chars.clear()

    while i < len(line):
        if in_spans(spans, i):
            j = i
            while j < len(line) and in_spans(spans, j):
                j += 1
            flush_seg()
            new_line.append(line[i:j])
            i = j
        else:
            seg_chars.append(line[i])
            i += 1
    flush_seg()
    line = ''.join(new_line)

    # 规则 C:强调标记外侧(标记不在保护段内才生效)
    spans = protected_spans(line)

    def sub_outside(rex, repl_fn):
        out = []
        last = 0
        for m in rex.finditer(line):
            if any(s <= m.start() < e for s, e in spans):
                continue
            out.append(line[last:m.start()])
            out.append(repl_fn(m))
            last = m.end()
        out.append(line[last:])
        return ''.join(out)

    def rep_before(m):
        stats['emph'] = stats.get('emph', 0) + 1
        return ' ' + m.group(0)

    def rep_after(m):
        stats['emph'] = stats.get('emph', 0) + 1
        return m.group(0) + ' '

    line = sub_outside(RE_EMPH_BEFORE, rep_before)
    line = sub_outside(RE_EMPH_AFTER, rep_after)

    # 规则 B:行内代码外侧(汉字紧邻代码 span 时补空格)
    # 注意:规则 C 可能已插入空格改变了位置,必须重新计算保护区间
    spans = protected_spans(line)
    out = []
    last = 0
    for m in RE_CODE_SPAN.finditer(line):
        s, e = m.span()
        if any(ps <= s < pe and (ps, pe) != (s, e) for ps, pe in spans):
            continue  # 该代码 span 嵌套在更大保护段内,跳过
        add_s = s > 0 and is_han(line, s - 1)
        add_e = e < len(line) and is_han(line, e)
        if add_s or add_e:
            stats['code'] = stats.get('code', 0) + 1
            out.append(line[last:s])
            out.append((' ' if add_s else '') + line[s:e] + (' ' if add_e else ''))
            last = e
    out.append(line[last:])
    line = ''.join(out)

    # 规则 D:链接/图片外侧(仅汉字紧邻且尚无空格时)
    spans = protected_spans(line)
    out = []
    last = 0
    for m in RE_LINK.finditer(line):
        s, e = m.span()
        if any(ps <= s < pe for ps, pe in spans):
            continue
        add_s = s > 0 and is_han(line, s - 1)
        add_e = e < len(line) and is_han(line, e)
        if add_s or add_e:
            stats['link'] = stats.get('link', 0) + 1
            out.append(line[last:s])
            out.append((' ' if add_s else '') + m.group(0) + (' ' if add_e else ''))
            last = e
    out.append(line[last:])
    return ''.join(out)


def strip_ws(s):
    return re.sub(r'\s+', '', s)


def protected_contents(line):
    """提取一行中所有受保护内容,用于校验。

    代码段、URL、自动链接、图片(整体)、链接目标 URL 必须逐字不变;
    链接的可见文本允许被规则 A 加空格,故只校验其目标部分。
    """
    items = []
    items.extend(m.group(0) for m in RE_CODE_SPAN.finditer(line))
    items.extend(m.group(0) for m in RE_URL.finditer(line))
    items.extend(m.group(0) for m in RE_AUTOLINK.finditer(line))
    items.extend('IMG:' + m.group(0) for m in RE_IMAGE.finditer(line))
    items.extend('LINKTGT:' + m.group(1) for m in RE_LINK_TARGET.finditer(line))
    return sorted(items)


def verify(old, new, path, lineno):
    if strip_ws(old) != strip_ws(new):
        raise SystemExit(
            f'校验失败(字符变化!): {path}:{lineno}\n  旧: {old}\n  新: {new}')
    if protected_contents(old) != protected_contents(new):
        raise SystemExit(
            f'校验失败(URL/代码/链接被改动!): {path}:{lineno}\n  旧: {old}\n  新: {new}')


def process_file(path, stats, fix):
    # newline='' 禁用换行符翻译:保留文件原有的 CRLF/LF 风格,避免整文件 diff 噪声
    with open(path, encoding='utf-8', newline='') as f:
        content = f.read()
    lines = content.split('\n')
    out_lines = []
    in_fence = False
    changed = 0
    for idx, line in enumerate(lines, 1):
        if RE_FENCE.match(line):
            in_fence = not in_fence
            out_lines.append(line)
            continue
        if in_fence:
            out_lines.append(line)
            continue
        new = process_line(line, stats)
        if new != line:
            if fix:
                verify(line, new, path, idx)
            changed += 1
        out_lines.append(new)
    if fix and changed:
        with open(path, 'w', encoding='utf-8', newline='') as f:
            f.write('\n'.join(out_lines))
    return changed


def main():
    root = sys.argv[1]
    fix = '--fix' in sys.argv
    skip_dirs = {'.git', 'node_modules', '.obsidian', '.idea', '.vscode',
                 'site', '.venv', '.assets'}
    stats = {}
    files_changed = 0
    files_total = 0
    lines_changed = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in skip_dirs]
        for fn in sorted(filenames):
            if not fn.endswith('.md'):
                continue
            files_total += 1
            path = os.path.join(dirpath, fn)
            local = {}
            changed = process_file(path, local, fix)
            if changed:
                files_changed += 1
                lines_changed += changed
            for k, v in local.items():
                stats[k] = stats.get(k, 0) + v
    mode = 'FIXED' if fix else 'SCAN'
    print(f'[{mode}] 文件总数={files_total} 修改文件={files_changed} 修改行数={lines_changed}')
    print(f'  规则A 汉字<->字母/数字: {stats.get("han_then_alnum", 0)} 处'
          f'(接数字 {stats.get("digit", 0)}, 接字母 {stats.get("letter", 0)})')
    print(f'  规则B 行内代码外侧: {stats.get("code", 0)} 处')
    print(f'  规则C 强调标记外侧: {stats.get("emph", 0)} 处')
    print(f'  规则D 链接外侧: {stats.get("link", 0)} 处')


if __name__ == '__main__':
    main()

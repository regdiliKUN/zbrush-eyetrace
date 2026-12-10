# -*- coding: utf-8 -*-
"""Build EyeTrace.txt (pure ASCII ZScript) from EyeTrace.src.txt (UTF-8).

Lines of the form   [VarSet,NAME,CN("中文文本")]   are expanded into chained
StrFromAsc VarSets, because the ZScript compiler strips non-ASCII bytes.
"\\n" inside CN("...") becomes a real newline (byte 10).
Usage: python build.py [--lang zh|en|ja] [debuglogpath]
  --lang zh (default)  Chinese UI  -> dist/EyeTrace.txt
  --lang en            English UI  -> dist/en/EyeTrace.txt (text from strings_en.py)
  --lang ja            Japanese UI -> dist/ja/EyeTrace.txt (text from strings_ja.py)
"""
import re, sys, pathlib

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / 'EyeTrace.src.txt'
DST = HERE / 'dist' / 'EyeTrace.txt'
CHUNK = 9
HELP_PAGES = 7   # etMHelp is split into etMHelp1..N (one ZScript string holds 255 bytes)
PAGE_BYTES = 240
pat = re.compile(r'^(\s*)\[VarSet,\s*(\w+)\s*,\s*CN\("(.*)"\)\s*\]\s*$')


def expand(indent, name, text):
    data = text.replace('\\n', '\n').encode('utf-8')
    parts = ['[StrFromAsc,%d]' % b for b in data]
    out = []
    if not parts:   # [StrMerge,""] is a load-time error (Insufficient inputs)
        return ['%s[VarSet,%s,""]' % (indent, name)]
    for i in range(0, max(len(parts), 1), CHUNK):
        chunk = parts[i:i + CHUNK]
        if i == 0:
            out.append('%s[VarSet,%s,[StrMerge,%s]]' % (indent, name, ','.join(chunk) if chunk else '""'))
        else:
            out.append('%s[VarSet,%s,[StrMerge,#%s,%s]]' % (indent, name, name, ','.join(chunk)))
    return out


def help_pages(text):
    """Split the help text at line breaks into pages of at most PAGE_BYTES UTF-8 bytes."""
    lines = text.replace('\\n', '\n').split('\n')
    pages, cur = [], ''
    for ln in lines:
        cand = ln if not cur else cur + '\n' + ln
        if len(cand.encode('utf-8')) <= PAGE_BYTES:
            cur = cand
            continue
        if cur.strip():
            pages.append(cur.strip('\n'))
        if len(ln.encode('utf-8')) > PAGE_BYTES:
            raise SystemExit('help line longer than %d bytes: %s' % (PAGE_BYTES, ln[:40]))
        cur = ln
    if cur.strip():
        pages.append(cur.strip('\n'))
    if len(pages) > HELP_PAGES:
        raise SystemExit('help needs %d pages, only %d defined' % (len(pages), HELP_PAGES))
    return pages + [''] * (HELP_PAGES - len(pages))


def main():
    args = sys.argv[1:]
    lang = 'zh'
    if '--lang' in args:
        i = args.index('--lang')
        lang = args[i + 1] if i + 1 < len(args) else ''
        del args[i:i + 2]
    if lang not in ('zh', 'en', 'ja'):
        sys.exit('--lang must be zh, en or ja')
    en = {}
    if lang == 'en':
        sys.path.insert(0, str(HERE))
        from strings_en import EN as en
    elif lang == 'ja':
        sys.path.insert(0, str(HERE))
        from strings_ja import JA as en
    dst = DST if lang == 'zh' else HERE / 'dist' / lang / 'EyeTrace.txt'
    dbg = args[0] if len(args) > 0 else ''
    lines = SRC.read_text(encoding='utf-8').splitlines()
    out = []
    missing = []
    texts = {}
    for ln in lines:
        m = pat.match(ln)
        if m:
            indent, name, text = m.groups()
            if lang in ('en', 'ja'):
                if name not in en:
                    missing.append(name)
                    continue
                text = en[name]  # real newlines; expand() encodes them as byte 10
            texts[name] = text.replace('\\n', '\n')
            if name == 'etMHelp':
                for i, page in enumerate(help_pages(text), 1):
                    out.extend(expand(indent, 'etMHelp%d' % i, page))
                continue
            out.extend(expand(indent, name, text))
            continue
        out.append(ln)
    if missing:
        sys.exit('strings_%s.py is missing: ' % lang + ', '.join(missing))
    # Messages joined at run time must stay within one ZScript string (255 bytes), or ZBrush cuts them off.
    # The numbers allow for the values put in between (Rgb values, percentages).
    joined = [(('etMStartOK', 'etMZadd'), 0), (('etMBrushOK', 'etMZadd'), 0), (('etMApplyOK', 'etMZadd'), 6),
              (('etMRgbA', 'etMRgbB', 'etMRgbC'), 8), (('etMStart1', 'etMStart2'), 20)]
    for keys, extra in joined:
        n = sum(len(texts.get(k, '').encode('utf-8')) for k in keys) + extra
        if n > 250:
            sys.exit('%s: %s joined at run time is %d bytes (max 250)' % (lang, ' + '.join(keys), n))
    text = '\r\n'.join(out) + '\r\n'
    dev = args[1] if len(args) > 1 else 'ETApply'
    text = text.replace('__DBGPATH__', dbg).replace('__DBGON__', '1' if dbg else '0')
    text = text.replace('__DEVACTION__', dev)
    # strip non-ASCII from comments (compiler would drop them anyway)
    bad = [c for c in text if ord(c) > 127]
    if bad:
        text = ''.join(c if ord(c) < 128 else '?' for c in text)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(text.encode('ascii'))
    print('built', dst, len(text), 'chars; non-ascii replaced:', len(bad))


if __name__ == '__main__':
    main()

# Карточка репетиции первых 4:30 доклада о Зализняке, часть 2 из 4 — протокол и скрипт проверки

_Created: 28-12-2026 · Last updated: 29-12-2026_

_к.ф.н. М.Ю. Гасунс_ · [оглавление](https://github.com/gasyoun/gasyoun.github.io/blob/master/mt-rehearsal/README.md) · [часть 1](https://github.com/gasyoun/gasyoun.github.io/blob/master/mt-rehearsal/01-karta-repeticii.md)

## §9. Протокол автоматической проверки

Скрипт ниже извлекается из этого файла и берёт источник по открытому адресу закреплённой ревизии (ревизия и sha256 зашиты в константы); при `--file` — из локальной копии, без сети — из `git show`. Коды выхода: 0 = PASS; 2 = источник не совпал с закреплённой ревизией; 3 = расхождение с эталоном или неполнота карты; 4 = самопроверка не обнаружила подмену; 6 = `master` отличается от закреплённой ревизии, карту надо пересобрать.

На Windows команда та же, но Python запускайте с `PYTHONUTF8=1` (`export PYTHONUTF8=1`): там вывод по умолчанию идёт в кодировке cp1251, и `--emit` падает на знаке ударения (U+0301).

```bash
D="${TMPDIR:-/tmp}"
sed -n '/^```python$/,/^```$/p' mt-rehearsal/02-protokol-proverki.md | sed '1d;$d' > "$D/mt_rehearsal_check.py"
python3 "$D/mt_rehearsal_check.py" --master --self-test; echo "exit=$?"    # расчёт, лишняя минута, 4 мутации, сверка с master
python3 "$D/mt_rehearsal_check.py" --card mt-rehearsal/01-karta-repeticii.md; echo "exit=$?"    # тексты в карте построчно равны разметке
sed 's/ надо прочитать камень\. (7)$/ надо прочитать камень./' mt-rehearsal/01-karta-repeticii.md > "$D/bad1.md"
python3 "$D/mt_rehearsal_check.py" --card "$D/bad1.md"; echo "exit=$?"                 # контроль: убран счётчик слов, ждём 3
awk '/^## §3/{print "А1 полный 0:00–2:15: слова 125 (+эпиграф 16), ремарок 3, пауз 25 с"} {print}' mt-rehearsal/01-karta-repeticii.md > "$D/bad2.md"
python3 "$D/mt_rehearsal_check.py" --card "$D/bad2.md"; echo "exit=$?"                 # контроль: лишняя строка отчёта, ждём 3
python3 "$D/mt_rehearsal_check.py" --emit                                   # разметка обеих версий построчно
```

Фактический прогон 28-12-2026 (macOS, Python 3.13.15, источник по сети):

| Команда | Код выхода | Итог |
|---|---|---|
| `--master --self-test` | 0 | `RESULT: PASS`; эталон совпал; границы непрерывны; план 1146 слов, 93 с пауз, пограничный темп 85,2 сл/мин; лишняя минута даёт 16:00; `ОТРИЦАТЕЛЬНЫЕ КОНТРОЛИ: обнаружено 4 из 4`; `master: совпадает с PIN` |
| `--card mt-rehearsal/01-karta-repeticii.md` | 0 | `ПОЛНОТА КАРТЫ: 20 строк текстов совпадают с разметкой построчно` |
| `--card` на копии без счётчика слов в одной строке (`bad1.md`) | 3 | `РАСХОЖДЕНИЕ: потеряно 2, лишних 2` |
| `--card` на копии с врезанной строкой отчёта (`bad2.md`) | 3 | `РАСХОЖДЕНИЕ: потеряно 0, лишних 1` |
| скрипт, извлечённый командой выше, против исходника | 0 | `diff` пуст; sha256 извлечённого `615c243c65b06a831053774b8086dd853c4a8e9088f79b6bf4ed95365949c3ac` |

Отрицательные контроли (внутри `--self-test`, каждая мутация источника обязана быть замеченной):

| Мутация | Что портит | Итог |
|---|---|---|
| ремарку «Покажите обложку» прочли вслух (снят `class="cue"`) | А2: +2 слова, −3 с паузы | обнаружена |
| вырезан переход «Через год, на Летней лингвистической школе…» | А2: −11 слов, потеряна опора перехода | обнаружена |
| эпиграф не читается (ремарка заменена на «Пауза») | А1: −16 слов, −3 с | обнаружена |
| все паузы отброшены | запасы к 2:15 и 4:30 | обнаружена |

Проверка карты двусторонняя: тексты версий в части 1 должны построчно равняться разметке `--emit`, лишняя строка тоже проваливает её. Так в черновике была поймана и убрана врезка отчёта скрипта в блок В2 (строки 71–113): односторонней проверки «всё на месте» такой мусор не виден.

Контроль контроля: немутантный источник даёт код 0, то есть проверка не падает «всегда». Эталон `REF` посчитан вручную по правилу §3 части 1 до первого прогона скрипта (А1: 7 + 30 + 34 + 41 + 13 = 125; В1: 7 + 35 + 19 = 61). Отладка: первый прогон дал расхождения по двум причинам — дефект скрипта (название блока короткой заготовки попало в произносимое) и неучтённые в ручном счёте чистые числа (204, а не 207; 65, а не 66). Обе устранены, правило зафиксировано.

```python
#!/usr/bin/env python3
"""H9115: разметка «слова/ремарки», хронометраж двух блоков, пограничный темп.
Источник (открытый): gasyoun/gasyoun.github.io, mt/doklad-15-min.html @ PIN.
Запуск: check.py [--file F] [--master] [--emit] [--card F.md] [--self-test]
Коды выхода: 0 PASS; 2 источник не совпал с PIN; 3 расхождение с эталоном;
4 самопроверка не обнаружила подмену; 6 master отличается от PIN."""
import sys, re, hashlib, subprocess, urllib.request
from html.parser import HTMLParser

PIN = "2cc7ffe40e5544af13dbfea2f1fff02ab8bd523e"
SRC = "mt/doklad-15-min.html"
SHA = "61936e82ba404322aa50ca2fd535c3caf5745c2de7ce683ef7f6da8fd9e23980"
RAW = "https://raw.githubusercontent.com/gasyoun/gasyoun.github.io/%s/%s"
TEMPOS = (80, 120)  # слов/мин: границы среднего темпа русской речи (80–120)
PAR = 2             # с между двумя соседними произносимыми сегментами
PAUSES = {"Книга закрыта": 3, "эпиграф": 3, "догадк": 15, "обложку": 3,
          "прислушаться": 5, "Посмотрите на голоса": 10, "Откройте с.": 3,
          "Дождитесь": 5, "Закройте книгу": 3}
KEEP = ("камен", "Какую букву", "Малани", "чи\u0301шь, вари\u0301шь",
        "ерез год", "Летней лингвистической школе")  # что должно сохраниться
REF = {"epi": 16, "A1": (141, 25, 3), "A2": (204, 7, 1), "B1": (77, 21, 3),
       "B2": (65, 3, 1)}  # эталон (слова, паузы с, ремарок): ручной счёт по §2
RANGE = re.compile(r"^(\d+):(\d\d)–(\d+):(\d\d)(?:\. | \| )")


def words(s):
    """Слово = токен хотя бы с одной буквой; чистые числа (2005, 266) не считаются."""
    return sum(1 for t in s.split() if re.search(r"[^\W\d_]", t))


class Page(HTMLParser):
    """Верхнеуровневые <p>, <h2>, <blockquote>: (тег, class, id, текст)."""
    def __init__(s):
        super().__init__(); s.items = []; s.cur = None
    def handle_starttag(s, tag, attrs):
        if tag in ("p", "h2", "blockquote") and s.cur is None:
            a = dict(attrs); s.cur = [tag, a.get("class", ""), a.get("id", ""), ""]
    def handle_endtag(s, tag):
        if s.cur and tag == s.cur[0]:
            s.items.append(s.cur); s.cur = None
    def handle_data(s, d):
        if s.cur: s.cur[3] += d


def sec(m, i): return int(m.group(i)) * 60 + int(m.group(i + 1))


def parse(html):
    """-> (эпиграф с автором, короткая заготовка[7], полный текст[7], границы, границы); блок = [(ремарка?, текст)]."""
    pg = Page(); pg.feed(html); short, full, spans, epi = [], [], [], ""
    for tag, cls, i, raw in pg.items:
        text = " ".join(raw.split()); m = RANGE.match(text)
        if tag == "blockquote" and "epigraph" in cls:
            epi = re.search(r"«(.*?)»", text).group(1) + " " + text.split("»", 1)[1].split(",")[0].strip()
        elif m and tag == "p":    # блок короткой заготовки: «0:00–2:15 | Название.» + тело
            parts = re.split(r"\[([^\]]*)\]", text[m.end():])
            if not parts[0].strip().startswith("«"): parts[0] = ""  # название не произносят
            short.append([(j % 2 == 1, p.strip()) for j, p in enumerate(parts) if p.strip()])
            spans.append((sec(m, 1), sec(m, 3)))
        elif m and tag == "h2":   # заголовок блока полного текста
            full.append([]); spans.append((sec(m, 1), sec(m, 3)))
        elif tag == "h2" and i == "classes":
            break
        elif full and tag == "p":
            cue = "cue" in cls.split()
            full[-1].append((cue, text[1:-1] if cue and text.startswith("[") else text))
    return epi, short, full, spans[:7], spans[7:]


def measure(segs, epi, pauses):
    """-> (слова, паузы с, ремарок). Слова эпиграфа добавляет ремарка с «эпиграф»."""
    w = p = n = 0; prev = None
    for cue, text in segs:
        if cue:
            n += 1; p += sum(v for k, v in pauses.items() if k in text)
            w += words(epi) if "эпиграф" in text else 0
        else:
            w += words(text); p += PAR if prev is False else 0
        prev = cue
    return w, p, n


def dur(w, p, t): return w * 60.0 / t + p
def mmss(x): return "%d:%02d" % divmod(int(x + 0.5), 60)
def bare(t):
    t = t.strip()
    if t.startswith("«"):
        t = t.rstrip(".!?…").strip()
        if t.endswith("»"): t = t[1:-1]
    return t


def verify(html, pauses=PAUSES):
    """-> (всё верно?, расчёты, строки отчёта)."""
    epi, short, full, sp, sp2 = parse(html)
    A = [measure(b, epi, pauses) for b in full]; B = [measure(b, epi, pauses) for b in short]
    r = {"epi": words(epi), "W7": sum(w for w, _, _ in A), "P7": sum(p for _, p, _ in A)}
    for k in (1, 2): r["A%d" % k], r["B%d" % k] = A[k - 1], B[k - 1]
    same = all(r.get(k) == v for k, v in REF.items())
    lost = {n: [q for q in KEEP if q not in " ".join(bare(t) for b in bl[:2] for c, t in b)]
            for n, bl in (("А", full), ("В", short))}
    W, P = r["W7"], r["P7"]; tb = W * 60.0 / (900 - P); ta = W * 60.0 / (840 - P)
    Wr, Pr = W - A[0][0] - A[1][0], P - A[0][1] - A[1][1]
    tr, tr0 = Wr * 60.0 / (570 - Pr), Wr * 60.0 / (630 - Pr)
    r["fits"] = fits = dur(W, P, tb) <= 900 + 1e-6 < dur(W, P, tb) + 60 and dur(Wr, Pr, tr) + 60 <= 630 + 1e-6
    cont = sp == sp2 and sp[0][0] == 0 and sp[-1][1] == 900 and all(sp[i][1] == sp[i + 1][0] for i in range(6))
    L = []
    for name, bl, M in (("А", full, A), ("В", short, B)):
        cum = dict.fromkeys(TEMPOS, 0.0)
        for k in (0, 1):
            w, p, n = M[k]; s, e = sp[k]; ew = r["epi"] if any(c and "эпиграф" in t for c, t in bl[k]) else 0
            L.append("%s%d %s %s–%s: слова %d%s, ремарок %d, пауз %d с" % (
                name, k + 1, "полный" if name == "А" else "короткий", mmss(s), mmss(e),
                w - ew, " (+эпиграф %d)" % ew if ew else "", n, p))
            for t in TEMPOS:
                cum[t] += dur(w, p, t)
                L.append("   %d сл/мин: %s (%.1f с), конец %s, запас %+.1f с" % (
                    t, mmss(dur(w, p, t)), dur(w, p, t), mmss(cum[t]), e - cum[t]))
        L.append("   пограничный темп двух блоков: %.1f сл/мин" % ((M[0][0] + M[1][0]) * 60.0 / (270 - M[0][1] - M[1][1])))
    L.append("ГРАНИЦЫ %s: непрерывны, сумма %d с" % ("|".join(mmss(a) for a, _ in sp) + "|" + mmss(sp[-1][1]), sp[-1][1]))
    L.append("ПЛАН (полный текст, 7 блоков): %d слов, пауз %d с, пограничный темп %.1f сл/мин" % (W, P, tb))
    L.append("   при нём план = %s (запас %+.1f с); ЛИШНЯЯ МИНУТА (+60 с) даёт %s, превышение %.0f с" % (
        mmss(dur(W, P, tb)), 900 - dur(W, P, tb), mmss(dur(W, P, tb) + 60), dur(W, P, tb) - 840))
    L.append("   на всём докладе минута влезает лишь при темпе от %.1f сл/мин; либо блоки 3–7 не медленнее %.1f вместо %.1f" % (ta, tr, tr0))
    L.append("СОХРАНЕНО: " + ("все %d опор в обеих версиях" % len(KEEP) if not any(lost.values()) else "НЕТ " + repr(lost)))
    L.append("ГРАНИЦЫ СВЯЗАНЫ: " + ("да" if cont else "НЕТ"))
    L.append("ЭТАЛОН: " + ("совпал" if same else "РАСХОЖДЕНИЕ " + repr({k: (v, r.get(k)) for k, v in REF.items() if r.get(k) != v})))
    return same and cont and fits and not any(lost.values()), r, L


def markup(short, full):
    """Построчная разметка обеих версий: (блок, строка)."""
    return [("%s%d" % (name, k + 1), "[%s] (пауза %d с)" % (t, sum(v for q, v in PAUSES.items() if q in t)) if c
             else "%s (%d)" % (bare(t), words(t)))
            for name, bl in (("А", full), ("В", short)) for k in (0, 1) for c, t in bl[k]]


def emit(short, full):
    last = None
    for b, line in markup(short, full):
        if b != last: print("#### " + b); last = b
        print(line)


def card(path, short, full):
    """Тексты версий в карте построчно равны разметке: ничего не потеряно и ничего лишнего."""
    want = [l for _, l in markup(short, full)]
    txt = open(path, encoding="utf-8").read().splitlines()
    a = next(i for i, l in enumerate(txt) if l.startswith("### Действующий текст"))
    b = next(i for i, l in enumerate(txt) if l.startswith("## §3"))
    have = [l.strip().strip("*").strip() for l in txt[a:b]
            if l.strip() and not l.startswith("#") and not re.match(r"\*\*[АВ]\d\. ", l)]
    ok = have == want
    print("ПОЛНОТА КАРТЫ: " + ("%d строк текстов совпадают с разметкой построчно" % len(want) if ok else
          "РАСХОЖДЕНИЕ: потеряно %d, лишних %d (первое лишнее: %s)" % (
              sum(w not in have for w in want), sum(h not in want for h in have),
              next((h[:40] for h in have if h not in want), "-"))))
    return ok


def self_test(html):
    n = found = 0
    for name, a, b in (
            ("ремарка прочитана вслух (снят class=cue)", '<p class="cue">[Покажите обложку.]</p>', "<p>[Покажите обложку.]</p>"),
            ("потерян переход школа -> ЛЛШ", "Через год, на Летней лингвистической школе, он посвятил этому отдельный доклад: ", ""),
            ("эпиграф не читается", "[Прочитайте эпиграф Лизы и назовите автора.]", "[Пауза.]")):
        n += 1
        if a not in html: print("   мутация НЕПРИМЕНИМА: " + name); continue
        hit = not verify(html.replace(a, b))[0]; found += hit
        print("   %s: %s" % ("обнаружена" if hit else "НЕ ОБНАРУЖЕНА", name))
    n += 1; hit = not verify(html, dict.fromkeys(PAUSES, 0))[0]; found += hit
    print("   %s: паузы отброшены" % ("обнаружена" if hit else "НЕ ОБНАРУЖЕНА"))
    fits = verify(html)[1]["fits"]
    print("   %s: лишняя минута при пограничном темпе даёт превышение (контроль: без неё план влезает)" % ("ПОДТВЕРЖДЕНО" if fits else "ОПРОВЕРГНУТО"))
    print("ОТРИЦАТЕЛЬНЫЕ КОНТРОЛИ: обнаружено %d из %d" % (found, n))
    return found == n and fits


def main(argv):
    if "--file" in argv:
        html = open(argv[argv.index("--file") + 1], encoding="utf-8").read()
    else:
        try: html = urllib.request.urlopen(RAW % (PIN, SRC), timeout=30).read().decode("utf-8")
        except OSError:
            html = subprocess.run(["git", "show", PIN + ":" + SRC], capture_output=True, check=True).stdout.decode("utf-8")
    h = hashlib.sha256(html.encode("utf-8")).hexdigest()
    if h != SHA: print("ИСТОЧНИК НЕ СОВПАЛ с закреплённой ревизией, sha256=" + h); return 2
    print("ИСТОЧНИК %s @ %s: sha256=%s, %d Б" % (SRC, PIN[:12], h[:16], len(html.encode("utf-8"))))
    epi, short, full, _, _ = parse(html)
    if "--emit" in argv: emit(short, full)
    ok, _, L = verify(html); print("\n".join(L))
    if "--card" in argv: ok = card(argv[argv.index("--card") + 1], short, full) and ok
    print("RESULT: " + ("PASS" if ok else "FAIL"))
    if "--self-test" in argv: ok = self_test(html) and ok
    if "--master" in argv and ok:
        try:
            same = hashlib.sha256(urllib.request.urlopen(RAW % ("master", SRC), timeout=30).read()).hexdigest() == h
        except OSError:
            g = lambda rev: subprocess.run(["git", "rev-parse", rev + ":" + SRC], capture_output=True, text=True, check=True).stdout
            same = g(PIN) == g("origin/master")
        print("master: " + ("совпадает с PIN" if same else "ОТЛИЧАЕТСЯ от PIN — карту надо пересобрать"))
        return 0 if same else 6
    return 0 if ok else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
```


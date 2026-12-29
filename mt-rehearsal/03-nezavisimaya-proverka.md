# Карточка репетиции первых 4:30 доклада о Зализняке, часть 3 из 4 — независимая проверка

_Created: 28-12-2026 · Last updated: 29-12-2026_

_к.ф.н. М.Ю. Гасунс_ · [оглавление](https://github.com/gasyoun/gasyoun.github.io/blob/master/mt-rehearsal/README.md) · [часть 1](https://github.com/gasyoun/gasyoun.github.io/blob/master/mt-rehearsal/01-karta-repeticii.md) · [часть 2](https://github.com/gasyoun/gasyoun.github.io/blob/master/mt-rehearsal/02-protokol-proverki.md)

## §10. Независимая проверка другой моделью

Проверяющий — `qwen/qwen4-35b-a3b` (бесплатный маршрут), 28-12-2026, только открытые источники: своё чтение закреплённой страницы и свой счётчик. Первая попытка на `moonshotai/kimi-k3.1-pro` оборвалась по таймауту API, отчёта не дала. Вердикт: **PASS** — все четыре пункта пересчитаны, числа совпали до десятых.

Что проверка не доказывает: темпы и паузы — допущения автора (§3 части 1); проверяющий пересчитал их следствия, а не их верность. Мутация проверяющего в файле источника остановлена «воротами» целостности (код 2) раньше смысловой проверки. Смысловая проверка мутаций — встроенный `--self-test` (код 3); собственный счётчик проверяющего увидел ту же мутацию и без ворот: А1 = 118 вместо 125.

Перезапуск скрипта проверяющего (из корня репозитория, нужна сеть):

```bash
curl -sL "https://raw.githubusercontent.com/gasyoun/gasyoun.github.io/2cc7ffe40e5544af13dbfea2f1fff02ab8bd523e/mt/doklad-15-min.html" > "${TMPDIR:-/tmp}/pinned.html"
sed -n '/^```python$/,/^```$/p' mt-rehearsal/03-nezavisimaya-proverka.md | sed '1d;$d' > "${TMPDIR:-/tmp}/indep_verify.py"
python3 "${TMPDIR:-/tmp}/indep_verify.py" "${TMPDIR:-/tmp}/pinned.html"; echo "exit=$?"    # 28-12-2026: exit=0, 21 строка, tb=85.2
```

Отчёт проверяющего дословно, без его собственной шапки (sha256 `afa065569cbd…`):

> Дата: 28-12-2026 · Модель: qwen/qwen4-35b-a3b
>
> Модель: qwen/qwen4-35b-a3b; sha256 источника: совпал (pinned.html = 61936e82…980; скрипт = 615c243c…c3ac).
>
> ## 1. Разметка и счёт слов — PASS
>
> Мой парсер (свой regex-разбор + правило «токен хотя бы с одной буквой»), без импорта функций автора.
>
> | Блок | Моё (произн.+эпиграф) | Заявлено | Ремарки | Паузы |
> |---|---|---|---|---|
> | А1 | 125 + 16 = 141 | 125 + 16 | 3 / 3 | 25 / 25 |
> | А2 | 204 | 204 | 1 / 1 | 7 / 7 |
> | В1 | 61 + 16 = 77 | 61 + 16 | 3 / 3 | 21 / 21 |
> | В2 | 65 | 65 | 1 / 1 | 3 / 3 |
>
> Эпиграф: 16 = цитата 14 + «Елизавета Щеголькова» 2 — совпало.
> Ручной контроль счётчика: сегмент В2 — 66 токенов, минус чистое число «266» = 65 (сошлось); последний абзац А1 «Грамоту нашли в 1963-м… одна буква.» = 13 слов, «1963-м»/«2014-м» считаются (есть буква «м») — сошлось. Расхождений нет.
>
> ## 2. Запас времени с паузами — PASS
>
> T = слова×60/темп + паузы; конец кумулятивно от 0:00 (модель автора, воспроизведена независимо).
>
> | | 80 сл/мин | 120 сл/мин |
> |---|---|---|
> | А1 | 130,8 с, конец 2:11, +4,2 | 95,5 с, +39,5 |
> | А2 | 160,0 с, конец 4:51, −20,8 | 109,0 с, конец 3:25, +65,5 |
> | В1 | 78,8 с, +56,2 | 59,5 с, +75,5 |
> | В2 | 51,8 с, конец 2:11, +139,5 | 35,5 с, конец 1:35, +175,0 |
>
> Все восемь значений и четыре конца совпали с заявленными. Расхождений нет.
>
> ## 3. Пограничный темп и лишняя минута — PASS
>
> 7 блоков полного текста: 1146 слов, пауз 93 с (заявлено 1146/93). tb = 1146×60/(900−93) = 85,2 сл/мин. При tb план = ровно 900 с (запас 0,0). +60 с → 960 с = 16:00, превышение над 15:00 = 60 с — подтверждено. Минута влезает лишь при темпе от 92,0 сл/мин (всё в 840 с + паузы); либо блоки 3–7 (801 слово, 61 с пауз) не медленнее 94,4 вместо 84,5 сл/мин — сошлось. Границы 0:00|2:15|4:30|6:30|8:45|10:10|13:30|15:00 непрерывны, сумма 900 с; совпадают в обеих версиях.
>
> ## 4. Авторский скрипт и моя мутация — PASS
>
> `python3 mt_rehearsal_check.py --master --self-test` → код выхода 0; RESULT: PASS; ЭТАЛОН совпал; master совпадает с PIN; негативные контролы 4/4 обнаружены.
> Моя мутация (verify/mutated.html): в А1 «Грамоту нашли в 1963-м. Имя так прочли в 2014-м.» → «Грамоту нашли.» (−7 слов). Обнаружена: код выхода 2 (ворота SHA). Независимо: мой счётчик на том же файле даёт А1 = 118 ≠ 125, т.е. мутация ловится и семантически.
>
> ## Непроверено
>
> - Фактическая точность источников и цитат (Васнецов, грамоты №579/№879, страницы книги) — вне задачи.
> - Реальный темп речи и живые ответы зала; паузы для ремарок без ключевых слов приняты 0 с по описанной модели.
> - Блоки 3–7 короткой заготовки (счёт только А1/А2/В1/В2 + план целиком).
>
> ## Итог
>
> PASS — все четыре пункта независимо пересчитаны и совпали с заявленными автором числами до десятых; расхождений нет; мутация обнаружена и авторским скриптом (выход 2), и моим счётчиком.

Скрипт проверяющего дословно (sha256 `6157ed29b889…`; в оригинале нет перевода строки в конце файла, извлечённая копия отличается только им):

```python
#!/usr/bin/env python3
# H9115 независимая проверка (read-only). Свой парсер, свой счётчик слов, своя модель пауз.
# 28-12-2026 · qwen/qwen4-35b-a3b
import re, sys, html as H

PIN = "/private/var/folders/17/xycv_hps0w5_b67s84q43vr40000gp/T/opencode/h9115/pinned.html"
src = open(sys.argv[1] if len(sys.argv) > 1 else PIN, encoding="utf-8").read()

# --- извлечение элементов (свой способ: плоский regex по хорошо размеченному HTML) ---
elems = []
for m in re.finditer(r'<(p|h2|blockquote)\b([^>]*)>(.*?)</\1>', src, re.S):
    tag, attrs, inner = m.group(1), m.group(2), m.group(3)
    text = ' '.join(H.unescape(re.sub(r'<[^>]+>', ' ', inner)).split())
    elems.append((tag, attrs, text))

RANGE = re.compile(r'^(\d+):(\d\d)[–-](\d+):(\d\d)(?:\. | \| )')
def sec(m, a, b): return int(m.group(a)) * 60 + int(m.group(b))

# --- эпиграф: цитата + автор (до первой запятой) ---
epi = epi_q = epi_a = ""
for tag, attrs, text in elems:
    if tag == "blockquote" and "epigraph" in attrs:
        epi_q = re.search(r'«(.*?)»', text).group(1)
        epi_a = text.split('»', 1)[1].split(',')[0].strip()
        epi = epi_q + " " + epi_a
        break

def nwords(s):  # слово = токен хотя бы с одной буквой; чистые числа не считаем
    return sum(1 for t in re.split(r'\s+', s) if t and any(c.isalpha() for c in t))

# --- блоки ---
short, full, spans, cur = [], [], [], None
for tag, attrs, text in elems:
    if tag == "h2" and 'id="classes"' in attrs:
        break
    m = RANGE.match(text)
    if m and tag == "p":                      # короткая заготовка: «0:00–2:15 | Название.»
        parts = re.split(r'\[([^\]]*)\]', text[m.end():])
        if not parts[0].strip().startswith('«'):
            parts[0] = ''                     # название не произносят
        short.append([(j % 2 == 1, p.strip()) for j, p in enumerate(parts) if p.strip()])
        spans.append((sec(m, 1, 2), sec(m, 3, 4)))
    elif m and tag == "h2":                   # заголовок полного блока
        cur = []; full.append(cur); spans.append((sec(m, 1, 2), sec(m, 3, 4)))
    elif tag == "p" and cur is not None:
        cue = 'class="cue"' in attrs
        t = text[1:-1] if cue and text.startswith('[') and text.endswith(']') else text
        cur.append((cue, t))

# --- модель пауз (по описанию автора; ключи суммируются внутри ремарки) ---
PAUSE_KEYS = {"Книга закрыта": 3, "эпиграф": 3, "догадк": 15, "обложку": 3,
              "прислушаться": 5, "Посмотрите на голоса": 10, "Откройте с.": 3,
              "Дождитесь": 5, "Закройте книгу": 3}
PAR = 2  # с между двумя соседними произносимыми сегментами без ремарки между ними

def measure(segs, with_epi=True):
    w = p = n = 0; prev = None
    for cue, text in segs:
        if cue:
            n += 1
            p += sum(v for k, v in PAUSE_KEYS.items() if k in text)
            if with_epi and "эпиграф" in text:
                w += nwords(epi)
        else:
            w += nwords(text)
            if prev is False:
                p += PAR
        prev = cue
    return w, p, n

A = [measure(b) for b in full]
B = [measure(b) for b in short]
A1w, P1, A1n = A[0]; A2w, P2, A2n = A[1]
B1w, PB1, B1n = B[0]; B2w, PB2, B2n = B[1]
epiw = nwords(epi)
print("эпиграф: %d слов (цитата %d + автор %d)" % (epiw, nwords(epi_q), nwords(epi_a)))
print("А1: произн %d + эпиграф %d = %d, ремарок %d, пауз %d" % (A1w - epiw, epiw, A1w, A1n, P1))
print("А2: %d слов, ремарок %d, пауз %d" % (A2w, A2n, P2))
print("В1: произн %d + эпиграф %d = %d, ремарок %d, пауз %d" % (B1w - epiw, epiw, B1w, B1n, PB1))
print("В2: %d слов, ремарок %d, пауз %d" % (B2w, B2n, PB2))
# ручной контроль счётчика: два сегмента
b2seg = [t for c, t in short[1] if not c]
a1last = [t for c, t in full[0][-1:] if not c][0]
print("ручной контроль: сегмент В2 = %d слов; посл. абзац А1 (%r) = %d" % (nwords(b2seg[0]), a1last[:30], nwords(a1last)))

def dur(w, p, t): return w * 60.0 / t + p
def mmss(x): return "%d:%02d" % divmod(int(x + 0.5), 60)
print("--- хронометраж (T = слова×60/темп + паузы; конец = кумулятивно от 0:00) ---")
cum = {"B": 0.0}
for name, (w, p) in (("А1", (A1w, P1)), ("А2", (A2w, P2))):
    for t in (80, 120):
        d = dur(w, p, t); cum[t] = cum.get(t, 0.0) + d
        bnd = 135 if name == "А1" else 270
        print("%s@%d: T=%.1f (%s), конец %s, запас %+.1f" % (name, t, d, mmss(d), mmss(cum[t]), bnd - cum[t]))
cumB = {80: 0.0, 120: 0.0}  # накопительно от 0:00, отдельно по темпам
for name, (w, p) in (("В1", (B1w, PB1)), ("В2", (B2w, PB2))):
    bnd = 135 if name == "В1" else 270
    for t in (80, 120):
        d = dur(w, p, t); cumB[t] += d
        print("%s@%d: T=%.1f (%s), конец %s, запас %+.1f" % (name, t, d, mmss(d), mmss(cumB[t]), bnd - cumB[t]))

# --- весь план: 7 блоков полного текста ---
W7 = sum(w for w, _, _ in A); P7 = sum(p for _, p, _ in A)
tb = W7 * 60.0 / (900 - P7)
Wr = W7 - A1w - A2w; Pr = P7 - P1 - P2
tr = Wr * 60.0 / (570 - Pr); tr0 = Wr * 60.0 / (630 - Pr)
ta = W7 * 60.0 / (840 - P7)
print("--- план ---")
print("W7=%d, P7=%d, пограничный темп tb=%.1f" % (W7, P7, tb))
print("dur(W7,P7,tb)=%.1f с; +60 с -> %s (%s), превышение над 15:00 = %.0f с" % (dur(W7, P7, tb), mmss(dur(W7, P7, tb) + 60), mmss(dur(W7, P7, tb) + 60), dur(W7, P7, tb) + 60 - 900))
print("минута влезает при темпе от %.1f (всё в 840 с Reading+паузы); блоки 3–7: %d слов, %d пауз, tr=%.1f vs tr0=%.1f" % (ta, Wr, Pr, tr, tr0))
print("проверка: dur(Wr,Pr,tr)+60 = %.1f <= 630: %s" % (dur(Wr, Pr, tr) + 60, dur(Wr, Pr, tr) + 60 <= 630 + 1e-6))
# границы
sp, sp2 = spans[:7], spans[7:]
cont = sp == sp2 and sp[0][0] == 0 and sp[-1][1] == 900 and all(sp[i][1] == sp[i + 1][0] for i in range(6))
print("границы: %s | непрерывны: %s, сумма %d с; short==full spans: %s" % ("|".join(mmss(a) for a, _ in sp) + "|" + mmss(sp[-1][1]), cont, sp[-1][1], sp == sp2))
```

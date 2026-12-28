# Паспорт долей девяти классов, часть 2 из 3 — протокол, независимая перепроверка, границы

_к.ф.н. М.Ю. Гасунс · [оглавление](README.md)_

## §6. Протокол автоматической проверки (команды, ревизии, коды выхода)

Скрипт (ниже) извлекается из этого файла и работает с закреплённой ревизией источника (URL и ревизия `d36902e` зашиты в константу `PINNED_URL`); при опции `--file` — с локальной копией. Коды выхода: 0 = PASS, 3 = расхождение с эталоном (подмена обнаружена), 5 = дубликаты строк в исходнике, 4/8 = ошибка проверки.

```bash
# 1) извлечь верификатор из этого файла и запустить по сети (закреплённый URL внутри)
sed -n '/^```python$/,/^```$/p' mt-index-shares/02-protokol-nezavisimaya-granicy.md | sed '1d;$d' > /tmp/mt_index_shares_check.py
python3 /tmp/mt_index_shares_check.py; echo "exit=$?"               # → exit=0, RESULT: PASS
# 2) элементы управления (отрицательный + дубликат)
python3 /tmp/mt_index_shares_check.py --self-test; echo "exit=$?"   # → exit=0
```

Фактический прогон 28-12-2026 (источник по сети; sha256 в §1 части [01](01-obekt-kluch-sverka.md)): единственный исключённый пункт-указатель — `- (Купюры обвязки публикации — см. класс I.)` (лекция 04, A); все девять классов совпали с эталоном (таблица §3 воспроизведена построчно), total 464/464, сумма округлённых 99,9%, `RESULT: PASS`, `exit=0`.

Повторный прогон 28-12-2026 при закрытии задания (скрипт извлечён из `origin/master`, источник по сети, `source sha256[:16] = 18afe238608bf024`): вывод совпал построчно, `RESULT: PASS`, `exit=0`; `--self-test` → `MUTATION-CONTROL: DETECTED (A 34→33; mismatch exit)`, `DUP-CONTROL: STABLE (shares unchanged; duplicate flagged: 1)`, `exit=0`. Якорь отрицательного контроля сверен по источнику: строка «1. «Хорошо, а теперь давайте посмотрим первый слайд.»» встречается в документе ровно один раз — лекция 07, класс A (строка 861).

Дополнительная пара контролей другого класса (исполнитель, 28-12-2026; `src.md` — скачанный источник): неизменённый файл `--file src.md` → `exit=0`; копия с удалённой одной строкой класса I (`sed '201d' src.md > mut_I.md`, `--file mut_I.md`) → `I | 47 | 48 <-- MISMATCH`, `RESULT: FAIL`, `exit=3`. На ней же найдено и исправлено: в режиме `--file` скрипт печатал закреплённый URL рядом с отпечатком чужого файла. Теперь рядом с отпечатком стоит то, что реально прочитано (`url …` или `file …`); сетевой вывод не изменился.

```python
#!/usr/bin/env python3
"""H9113 verifier: recount A-I class rows of the pinned BookIndex RESULTS doc.

Source (pinned revision): docs/RESULTS_BOOK_VS_ELEMENTY_TEXT_COMPARISON_2026-12-16.md
@ d36902e83466bfa526098d5d2d9c10b2d8398df1 (repo gasyoun/BookIndex).

Row (stringa ukazatelya) = one top-level item of a per-lecture per-class list:
"1." numbered, "- B1."-labeled, or "- " plain bullet at column 0, EXCEPT pure
pointer bullets ("- ( ... см. класс ...)" — a cross-reference, not a row of the
razbor). Uniqueness key: (lecture, class, normalized row text).
The lecture-01 class-A section lists 4 obvyazka rows (doc's own summary
"A/I = 4"); as-listed markup is followed, the HTML caveat discloses that A
carries separately-listed obvyazka rows and I merges the web decoration.

Exit codes: 0 = check PASS; 3 = counts differ from --expect (mutation detected);
4 = source fetch/parse failure; 5 = duplicate rows inside one section.
"""
import hashlib
import json
import re
import sys
import urllib.request

PINNED_URL = ("https://raw.githubusercontent.com/gasyoun/BookIndex/"
              "d36902e83466bfa526098d5d2d9c10b2d8398df1"
              "/docs/RESULTS_BOOK_VS_ELEMENTY_TEXT_COMPARISON_2026-12-16.md")
EXPECT = dict(A=34, B=46, C=37, D=28, E=68, F=86, G=66, H=51, I=48)
TOTAL = 464
CLASSES = "ABCDEFGHI"


def is_pointer(raw):
    return bool(re.match(r"^-\s+\(.*см\. класс", raw))


def load_text(argv):
    """-> (text, label); the label names what was ACTUALLY read, so the printed
    fingerprint is never sitting next to a URL whose content it is not."""
    if "--file" in argv:
        path = argv[argv.index("--file") + 1]
        return open(path, encoding="utf-8").read(), "file " + path
    return urllib.request.urlopen(PINNED_URL, timeout=60).read().decode("utf-8"), "url " + PINNED_URL


def parse(text):
    lectures, cur_l, cur_c = {}, None, None
    dups = []
    for ln in text.split("\n"):
        hm = re.match(r"^(#{1,4})\s+(.*)$", ln)
        if hm:
            lm = re.match(r"^Лекция (\d+)", hm.group(2))
            cm = (hm.group(1) in ("###", "####") and
                  re.match(r"^\*{0,2}\(?([A-I])\)?\*{0,2}(?=[.\s—:–)-])", hm.group(2)))
            if lm:
                cur_l, cur_c = int(lm.group(1)), None
                lectures.setdefault(cur_l, {})
                continue
            if cur_l is not None:
                cur_c = cm.group(1) if cm else None
                if cur_c:
                    lectures[cur_l].setdefault(cur_c, [])
                continue
        if cur_l is None or cur_c is None:
            continue
        if re.match(r"^\s", ln):
            continue  # indented = sub-item / continuation, not a row
        row = (re.match(r"^(\d+)\.\s", ln) or re.match(r"^-\s+", ln) or
               re.match(r"^\*{0,2}[A-I]\d+\.", ln))
        if not row:
            continue
        key = re.sub(r"\s+", " ", ln.strip())
        if key in [k for k, _ in lectures[cur_l][cur_c]]:
            dups.append((cur_l, cur_c, key[:60]))
            continue  # duplicate row: flagged, counted once (share stays stable)
        lectures[cur_l][cur_c].append((key, ln.strip()))
    return lectures, dups


def apply_convention(lectures):
    counts = {c: 0 for c in CLASSES}
    excluded = []
    for n in sorted(lectures):
        for c, rows in lectures[n].items():
            for key, raw in rows:
                if is_pointer(raw):
                    excluded.append((n, c, key[:60]))
                    continue
                counts[c] += 1
    return counts, excluded


def share(n):
    v = n / TOTAL * 100.0
    return ("%d/%d·100%% = %.4f%% → %.1f%%" % (n, TOTAL, v, v)).replace(".", ",")


def main():
    argv = sys.argv
    if "--self-test" not in argv:
        text, src = load_text(argv)
        lectures, dups = parse(text)
        if dups:
            print("DUP-FAIL: duplicate identical rows in one section:", dups)
            return 5
        counts, excluded = apply_convention(lectures)
        sha = hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
        print("source sha256[:16] =", sha, src)
        print("excluded pointer bullets (not rows of the razbor):", len(excluded), excluded)
        print("class | recount | expect | share (denominator %d)" % TOTAL)
        ok = True
        for c in CLASSES:
            dev = "" if counts[c] == EXPECT[c] else "  <-- MISMATCH"
            if counts[c] != EXPECT[c]:
                ok = False
            print("%5s | %7d | %6d | %s%s" % (c, counts[c], EXPECT[c], share(counts[c]), dev))
        tot = sum(counts.values())
        print("total | %7d | %6d | %s" % (tot, TOTAL, share(tot)))
        rounded = sum(round(counts[c] / TOTAL * 1000) / 10 for c in CLASSES)
        print(("sum of rounded shares = %.1f%% (HTML cue: 99,9%%)" % rounded).replace(".", ","))
        f_pct, d_pct = counts["F"] / TOTAL * 100, counts["D"] / TOTAL * 100
        # decimal comma only inside the numbers — the literal «п.п.» keeps its periods
        print(("oral claims: F=%d → %s%% («почти каждая пятая», 20%%, Δ=%s п.п.); "
               "D=%d → %s%% («шесть из ста», 6%%)" % (
                   counts["F"], ("%.2f" % f_pct).replace(".", ","),
                   ("%.2f" % (20 - f_pct)).replace(".", ","),
                   counts["D"], ("%.2f" % d_pct).replace(".", ","))))
        print("RESULT:", "PASS" if ok and tot == TOTAL else "FAIL")
        return 0 if ok and tot == TOTAL else 3

    # ---- negative control: mutated copy must be DETECTED (exit 3) ----
    text, _ = load_text(argv)
    m = re.search(r"^1\. «Хорошо, а теперь давайте посмотрим первый слайд.».*$", text, re.M)
    if not m:
        print("MUTATION-CONTROL INCONCLUSIVE: anchor row not found")
        return 4
    row = m.group(0)  # full line
    mutated = text.replace(row, "", 1)  # drop one A-row line: numerator A shifts
    lec, _ = parse(mutated)
    mut_counts, _ = apply_convention(lec)
    det = any(mut_counts[c] != EXPECT[c] for c in CLASSES)
    print("MUTATION-CONTROL:", "DETECTED (A %d→%d; mismatch exit)" % (EXPECT["A"], mut_counts["A"])
          if det else "NOT DETECTED")
    rc1 = 3 if det else 9

    # ---- duplicate control: duplicated row must NOT change any share ----
    dup_text = text.replace(row, row + "\n" + row, 1)
    lec2, dups2 = parse(dup_text)
    dup_counts, _ = apply_convention(lec2)
    stable = dup_counts == EXPECT and len(dups2) == 1
    print("DUP-CONTROL:", "STABLE (shares unchanged; duplicate flagged: %d)" % len(dups2)
          if stable else "CHANGED: %s dups=%s" % (dup_counts, dups2))
    rc2 = 0 if stable else 9
    return 0 if (rc1 == 3 and rc2 == 0) else 8


if __name__ == "__main__":
    sys.exit(main())
```

### Отрицательный контроль (подмена должна выявляться)

`--self-test` удаляет из копии источника одну строку класса A («1. «Хорошо, а теперь давайте посмотрим первый слайд.»», лекция 07) и сравнивает с эталоном. Результат прогона 28-12-2026: `MUTATION-CONTROL: DETECTED (A 34→33; mismatch exit)` — детект срабатывает, счётчик даёт код 3.

### Контроль дубликата (копия с дубликатом не должна менять долю)

Та же строка добавляется в копию второй раз; ключ (лекция, класс, текст) делает дубликат тем же рядом. Результат: `DUP-CONTROL: STABLE (shares unchanged; duplicate flagged: 1)` — все доли неизменны, дубликат помечен, код 0.

## §7. Независимая перепроверка (другая модель)

### 7.1 Перепроверка 28-12-2026 и уточнение её происхождения (правка 28-12-2026)

Выполнена субагентом в фоновой сессии `ses_d45fff5c3ffeqSd7MUo5HMHy1b`, 28-12-2026, по тому же закреплённому URL из открытых источников. При закрытии задания журнал сессии сверен с формулировками первой редакции этого пункта — две из них неточны и отменяются:

- «модель отличается от исполнителя GLM» — неверно: перепроверка шла на `glm-5.3-flash` (zai), то есть на модели того же семейства GLM, что и исполнитель. Другая версия, а не другая модель.
- «перепроверяющая модель получила только задание, без чисел исполнителя» — неверно для лекции 01: в задании было сказано, что секция A лекции 01 содержит 4 пункта и что строка с датой перенесена в колонтитул, а не изъята. Это и есть число лекции 01 и ответ по границе A/I.

Что в этой перепроверке независимо: счёт по лекциям 02–10 (9 · 8 · 1 · 1 · 0 · 5 · 4 · 1 · 1) — механическим пересчётом по источнику; сверка с десятью сводными таблицами; находка по лекции 08 (та же схема переноса даты 13.02.2015 в колонтитул; строгий счёт «только изъятые» = 32), которой в задании не было; разбор пунктов 2–4 блока.

Числа от этого не меняются: 34 как перечислено, 3 из 4 подлинных изъятий в блоке лекции 01. Меняется сила доказательства — слепым образом эта перепроверка подтверждает лекции 02–10 и находку по лекции 08, а лекцию 01 — нет. Слепая перепроверка другим семейством моделей выполнена при закрытии задания: [часть 03](03-slepaya-pereproverka.md), §10.

Результаты перепроверки:

- Правило перепроверки: одна строка = один нумерованный пункт секции класса A; указательные буллеты, итоговые примечания и строки сводных таблиц не считаются; форматы заголовков учтены (`#### (A)`, `### A.`, `### A —`).
- Пер-лекционный итог по классу A (как перечислено в секциях): 01:4 · 02:9 · 03:8 · 04:1 · 05:1 · 06:0 · 07:5 · 08:4 · 09:1 · 10:1 → **34**; все десять производных цифр сводных таблиц источника сошлись с прямым подсчётом (L01 «A=0, A/I=4», L04 «1 + 3 обвязочных → I», L06 «купюр нет» и т. д.).
- Вердикт по границе A/I лекции 01: подлинных изъятий **3 из 4** (пункт-дата — перенос в колонтитул, подтверждён дважды самим источником: E2 и I1); строгий подсчёт «только изъятые» = 33 при коррекции одной лекции 01 и = 32 с учётом той же схемы в лекции 08 (дата 13.02.2015 «замещена изд. колонтитулом»). HTML-числитель 34 — подсчёт строк разметки (§4 части [01](01-obekt-kluch-sverka.md)), а не строгих изъятий; обе модели сошлись на 34 как перечислено.
- Попутные находки перепроверки: двойное перечисление обвязки лекции 01 в A и I (и отсылка I→A в лекции 08) — сквозная сумма A+I считает эти строки дважды; внутренняя несогласованность источника (лекция 01 кладёт обвязку в I, лекция 08 — ту же обвязку в A); разнородность форматов заголовков классов. Всё отражено в §8.

## §8. Границы проверки и непроверенное

- Пересчёт — это подсчёт **строк указателя**, не физических правок и не мест: одна строка может описывать несколько мест (оговорка HTML), прозаические абзацы F лекции 02 (~57 правок) строк не образуют и в числитель F не входят, а блок обвязки лекции 01 перечислен и в A, и в I (§4). 464 — сумма строк разметки источника по зафиксированному ключу, а не инвентаризация правок книги и не пересчёт мест.
- Уникальность проверена на уровне ключа (лекция, класс, текст) и отсутствия дубликатов внутри секций; совпадения текстов строк **между** секциями или лекциями не анализировались (вне контракта задачи).
- Проверка выполнена на закреплённых ревизиях (`2cc7ffe`, `cf1ce13`, `d36902e`); дрейф живых страниц против закреплённых не проверялся — это отдельный GTD-остаток самого разбора BookIndex.
- Из BookIndex сверены только итоговые разметки классов; типографский PDF, аудиозаписи и постраничные маркеры не привлекались (задача ограничена открытыми источниками).
- Платные модели не использовались; сайт, навигация и публичные страницы не менялись.

## §9. Инструкция повторного подсчёта (редактору, без скрипта)

1. Открыть [первичный документ @ `d36902e`](https://github.com/gasyoun/BookIndex/blob/d36902e83466bfa526098d5d2d9c10b2d8398df1/docs/RESULTS_BOOK_VS_ELEMENTY_TEXT_COMPARISON_2026-12-16.md) и найти секции `## Лекция 01` … `## Лекция 10`.
2. Внутри лекции классы — заголовки `### A. …` … `### I. …` (лекция 01: `#### (A)…`, лекция 03: `### A — …`). Считать только пункты верхнего уровня: `1.`, `- …`, `- B1.` — по одному на строку; подпункты с отступом не считать; сводные таблицы и пункты-указатели вида `- (… — см. класс I.)` не считать.
3. В лекции 01 блок обвязки «A/I» перечислен в разделе A четырьмя строками — считаются все четыре как перечисленные (§4 части [01](01-obekt-kluch-sverka.md)).
4. Сложить по каждому классу, сверить с таблицей §3 части [01](01-obekt-kluch-sverka.md) (34/46/37/28/68/86/66/51/48), поделить на 464, округлить до 0,1 п.п., сверить с HTML и с cue «99,9%».

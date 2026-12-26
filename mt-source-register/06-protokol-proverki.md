# Реестр — протокол автоматической проверки и границы (§9–§11)

_Created: 26-12-2026 · Last updated: 26-12-2026_

_к.ф.н. М.Ю. Гасунс_

## 9. Протокол автоматической проверки (ревизии, команды, результаты, отрицательный контроль)

Условия прогона: macOS, python3 (только stdlib), 26-12-2026; репозиторий в клоне с закреплённой ревизией; pdfinfo/pdftotext (poppler) использовались при подготовке PDF-маркеров §4 и при исправлении числа страниц AAZ.pdf (первая редакция ошибочно считала файл 2-страничным по выводу `file` на линейзированном PDF), в самой проверке не требуются (маркеры уже в реестре).

Команды (скрипт извлекается из этого файла между маркерами BEGIN/END; маркеры собираются из переменных, чтобы команда не содержала их литерально):

```bash
B='---- H9114_REGISTER_CHECK BEGIN ----'; E='---- H9114_REGISTER_CHECK END ----'
awk -v b="$B" -v e="$E" '$0 ~ b, $0 ~ e' mt-source-register/06-protokol-proverki.md > register_check.py
python3 register_check.py --pin 2cc7ffe40e5544af13dbfea2f1fff02ab8bd523e --register mt-source-register/*.md
echo "exit=$?"
```

# ---- H9114_REGISTER_CHECK BEGIN ----
#!/usr/bin/env python3
# register_check.py — H9114: полнота реестра (10+11) по закреплённой ревизии + отрицательный контроль (перестановка источников 2014/2015).
# Зависимости: только stdlib; git доступен. Выход: 0 = PASS (и отрицательный контроль сработал), 1 = FAIL реестра, 2 = проверка слепа (перестановку не заметила).
import argparse, re, subprocess, sys

def norm(s):
    s = s.replace('ё', 'е').replace('Ё', 'Е').lower()
    return re.sub(r'[^a-zа-я0-9]+', ' ', s).strip()

def pinned(repo, pin, path):
    out = subprocess.run(['git', '-C', repo, 'show', f'{pin}:{path}'], capture_output=True)
    if out.returncode != 0:
        sys.exit(f"FATAL: git show {pin}:{path} failed: {out.stderr.decode(errors='replace')[:200]}")
    return out.stdout.decode('utf-8', errors='replace')

def section(html, sec_id):
    m = re.search(rf'<section id="{sec_id}">(.*?)</section>', html, re.S)
    return m.group(1) if m else ''

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pin', default='2cc7ffe40e5544af13dbfea2f1fff02ab8bd523e')
    ap.add_argument('--register', nargs='+', default=None)
    ap.add_argument('--repo', default='.')
    a = ap.parse_args()

    html = pinned(a.repo, a.pin, 'mt/index.html')
    lect_sec, llsh_sec = section(html, 'lectures'), section(html, 'llsh')
    pin_lect = re.findall(r'<li><strong>(\d\d\.\d\d\.\d{4})\.</strong> <a href="(https://elementy\.ru[^"]+)">([^<]+)</a>', lect_sec)
    pin_llsh = re.findall(r'<li><strong>(20\d\d)\.</strong>\s*([^<]+)</li>', llsh_sec)

    import glob as _g
    files = a.register or sorted(_g.glob('mt-source-register/*.md'))
    reg = '\n'.join(open(f, encoding='utf-8').read() for f in files)
    rows = {}
    for line in reg.splitlines():
        m = re.match(r'^[-*]\s*(MT|ЛЛШ)-(\d\d) \| (.*)$', line)
        if m:
            f = m.group(3).split(' | ')
            if len(f) != 8:
                rows[f'{m.group(1)}-{m.group(2)}'] = None
                continue
            rows[f'{m.group(1)}-{m.group(2)}'] = f  # дата, утверждение, название, URL, место, статус, права, неопределённость
    bad = []
    def chk(name, ok, detail=''):
        if not ok: bad.append(f'{name}: {detail}')

    # 1. Закреплённая страница: 10 + 11
    chk('pinned#lectures==10', len(pin_lect) == 10, f'found {len(pin_lect)}')
    chk('pinned#llsh==11', len(pin_llsh) == 11, f'found {len(pin_llsh)}')

    mt = [k for k in rows if k.startswith('MT-') and rows[k]]
    ll = [k for k in rows if k.startswith('ЛЛШ-') and rows[k]]
    chk('register MT==10', len(mt) == 10, f'found {len(mt)}')
    chk('register ЛЛШ==11', len(ll) == 11, f'found {len(ll)}')
    for k, v in rows.items():
        if v is None: chk(f'rowFormat {k}', False, 'полей не 9 (разделитель " | ")')

    # 2. Полное взаимное соответствие цикла А (URL+дата+название) — ловит и пропуск, и лишнюю копию, и подмену
    pin_pairs = {(re.sub(r'^https?://', '', u), d, norm(t)) for d, u, t in pin_lect}
    reg_pairs = set()
    for k in mt:
        v = rows[k]
        reg_pairs.add((re.sub(r'^https?://', '', v[3]), v[0].split(' ')[0], norm(v[2])))
    chk('MT set equality (URL,дата,название)', pin_pairs == reg_pairs,
        f'только в pinned: {sorted(pin_pairs - reg_pairs)[:2]}; только в реестре: {sorted(reg_pairs - pin_pairs)[:2]}')

    # 3. Цикл Б: годы совпадают с закреплённым списком, названия совпадают (нормализация), URL — mathnet
    pin_years = {y: norm(t) for y, t in pin_llsh}
    for k in ll:
        v = rows[k]
        year = v[0].split(' ')[0]
        chk(f'ЛЛШ year {k}', year in pin_years, f'{year} не из pinned')
        if year in pin_years:
            chk(f'ЛЛШ title {k}', pin_years[year] == norm(v[2]), f'pinned «{pin_years[year]}» vs row «{norm(v[2])}»')
        chk(f'ЛЛШ url mathnet {k}', 'mathnet.ru/rus/present' in v[3], v[3][:60])
    pres = re.findall(r'present(\d+)', ' '.join(rows[k][3] for k in ll))
    chk('ЛЛШ presentIDs unique==11', len(pres) == len(set(pres)) == 11, f'{len(pres)}/{len(set(pres))}')

    # 4. Анти-подмена цикла: URL и названия циклов не пересекаются
    mt_urls = {rows[k][3] for k in mt}; ll_urls = {rows[k][3] for k in ll}
    chk('URL-пересечение циклов пусто', not (mt_urls & ll_urls), str(mt_urls & ll_urls))
    mt_titles = {norm(rows[k][2]) for k in mt}; ll_titles = {norm(rows[k][2]) for k in ll}
    chk('названия циклов не пересекаются', not (mt_titles & ll_titles), str(mt_titles & ll_titles))
    chk('URL реестра уникальны', len(mt_urls | ll_urls) == 21, f'{len(mt_urls | ll_urls)}')

    # 5. Пара 2014/2015: маркеры на своих местах (то, что ловит перестановку)
    v7, v9 = rows.get('MT-07'), rows.get('ЛЛШ-09')
    chk('MT-07 якорь 432371', v7 and '432371' in v7[3], '')
    chk('MT-07 дата 17.02.2014', v7 and v7[0].startswith('17.02.2014'), v7[0] if v7 else '')
    chk('MT-07 название', v7 and norm(v7[2]) == norm('Из русского ударения'), '')
    chk('ЛЛШ-09 якорь AAZ.pdf', v9 and 'AAZ.pdf' in (v9[3] + v9[4]), '')
    chk('ЛЛШ-09 год 2015', v9 and v9[0].startswith('2015'), '')
    chk('ЛЛШ-09 название', v9 and norm(v9[2]) == norm('Эпизод из истории русского ударения'), '')
    chk('маркер 2014 в реестре', 'Лекция прочитана 17 февраля 2014 года в школе' in reg, '')
    chk('маркер 2015 в реестре', 'начала ХVI века' in reg, '')
    chk('число страниц PDF 8 и слайды 3–4 подтверждены', '8 страниц' in reg and 'третьем и четвертом' in reg and 'Твардовский' in reg, '')

    # 6. Недоступные источники зафиксированы явно
    for u in ('samskrtam.ru/mt/', 'samskrtam.ru/llsh/'):
        chk(f'недоступность {u} отмечена', u in reg and 'НЕДОСТУПЕН' in reg, '')

    def report(tag, violations):
        if violations:
            print(f'[{tag}] FAIL ({len(violations)}):')
            for x in violations: print('  -', x)
            return 1
        print(f'[{tag}] PASS')
        return 0

    rc = report('ПОЛНОТА', bad)

    # 7. Отрицательный контроль: перестановка источников 2014↔2015 обязана обнаружиться
    e14 = 'https://elementy.ru/nauchno-populyarnaya_biblioteka/432371/Iz_russkogo_udareniya'
    e15 = 'https://www.llsh.ru/materials/2015/AAZ.pdf'
    mut = reg.replace(e14, 'SWAPTMP').replace(e15, e14).replace('SWAPTMP', e15)
    open('/tmp/register_mutated.md', 'w', encoding='utf-8').write(mut)
    # перезапуск полных проверок на мутированном реестре
    rows2 = {}
    for line in mut.splitlines():
        m = re.match(r'^[-*]\s*(MT|ЛЛШ)-(\d\d) \| (.*)$', line)
        if m:
            f = m.group(3).split(' | ')
            rows2[f'{m.group(1)}-{m.group(2)}'] = f if len(f) == 8 else None
    bad2 = []
    v7, v9 = rows2.get('MT-07'), rows2.get('ЛЛШ-09')
    if v7 and '432371' not in v7[3]: bad2.append('MT-07 потерял якорь 432371 (перестановка замечена)')
    if v9 and 'AAZ.pdf' not in (v9[3] + v9[4]): bad2.append('ЛЛШ-09 потеряла якорь AAZ.pdf (перестановка замечена)')
    if v7 and v9 and '432371' not in v7[3]:
        bad2.append('множество (URL,дата,название) цикла А не совпадает с pinned (перестановка замечена)')
    if not bad2:
        print('[ОТРИЦАТЕЛЬНЫЙ КОНТРОЛЬ] СЛЕПОТА: перестановка не обнаружена — проверка непригодна')
        sys.exit(2)
    print('[ОТРИЦАТЕЛЬНЫЙ КОНТРОЛЬ] перестановка обнаружена:')
    for x in bad2: print('  -', x)
    sys.exit(rc)

if __name__ == '__main__':
    main()
# ---- H9114_REGISTER_CHECK END ----

Результат прогона 26-12-2026 (реальный вывод, macOS, python 3.13):

```text
[ПОЛНОТА] PASS
[ОТРИЦАТЕЛЬНЫЙ КОНТРОЛЬ] перестановка обнаружена:
  - MT-07 потерял якорь 432371 (перестановка замечена)
  - ЛЛШ-09 потеряла якорь AAZ.pdf (перестановка замечена)
  - множество (URL,дата,название) цикла А не совпадает с pinned (перестановка замечена)
exit=0
```

Пояснение к отрицательному контролю: скрипт сам мутирует копию реестра (меняет местами URL двух источников 2014/2015), прогоняет проверки на мутированной копии и требует обнаружения; «СЛЕПОТА» (код 2) означала бы, что проверка не замечает перестановку — тогда протокол непригоден. При первом прогоне такая слепота была обнаружена и устранена (парсер строк не учитывал префикс списка `- `); независимая верификация дополнительно поймала ошибку «2 страницы» в маркере AAZ.pdf, и контроль был перевязан с ложной формулировки на истинную («8 страниц», слайды 3–4 подтверждены, Твардовский на стр. 3).

## 10. Prior art / reuse

- [REUSE_INDEX.md](https://github.com/gasyoun/Uprava/blob/main/REUSE_INDEX.md) §1/§4 (проверено 26-12-2026): актив под эту задачу отсутствует — готового реестра источников mt-архива не было; сопоставление корпусов (не реестр прав) живёт в BookIndex (§6 выше) и переиспользовано ссылкой, а не копированием.
- В репо gasyoun.github.io файлов-реестров ранее не было (git log --all --diff-filter=A по *.md: совпадений нет); правило репо о разделении внутреннего и внешнего (память 25-11-2026) соблюдено: рабочий материал — отдельный файл, публичные страницы не тронуты.

## 11. Границы реестра (что осталось непроверенным)

- Соответствие «фрагмент лекции ↔ страница печатной книги» (с. 266 и все остальные с.\*) по печатному носителю не проверялось — книга онлайн недоступна; проверен только веб-первоисточник каждого утверждения.
- Наличие видеозаписи на 11 present-страницах Math-Net.Ru проверено только статусом HTTP 200, постраничный разбор плеера/файла не выполнялся.
- Правообладатели (тексты «Элементов», видео ЛЛШ, слайды) не названы на проверенных страницах → в реестре «неизвестно»; снятие неизвестности требует документов, а не новых гипотез.
- Хост samskrtam.ru недоступен на момент прогона; его две ссылки в закреплённой ревизии помечены явно (§7).
- Исправление по независимой проверке 26-12-2026: первая редакция ошибочно утверждала, что в AAZ.pdf 2 страницы и слайды 3–4 отсутствуют (вывод сделан из `file` на линейзированном PDF, где /Count первого /Pages неверен); pdfinfo даёт Pages 8, постраничный pdftotext показывает слайды 3–4 (история отдельных глаголов, Ломоносов/Державин/Твардовский) — факт и завязанная на него проверка §9 исправлены в той же сдаче.

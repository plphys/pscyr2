# AGENTS.md — памятка для агентов

Репозиторий — дистрибутив шрифта pscyr2 для LaTeX: Academy из PSCyr с исправленными буквами P, Р, p, р. Кода здесь почти
нет; главное — готовые бинарные файлы шрифта и установщик. Описание для людей — `README.md`.

## Если задача — набрать документ этим шрифтом

1. Проверить установку: `kpsewhich pscyr2.sty acad2r.pfb pscyr2.map` должен вернуть три пути. Если нет — `./install.sh`
   (системно, может спросить пароль `sudo`: тогда попросить пользователя запустить самому) или `./install.sh --user`.
2. Преамбула (pdflatex):
   ```latex
   \usepackage[T2A]{fontenc}
   \usepackage[utf8]{inputenc}
   \usepackage[english,russian]{babel}
   \usepackage[math]{pscyr2}
   ```
3. Правила:
   - не писать `\usepackage{pscyr}` и `\renewcommand{\rmdefault}{fac}` — это исходная Academy с «греческими» P и р;
   - `bm` подключать после `pscyr2`, иначе жирные цифры в формулах берутся из Computer Modern;
   - формулы при `[math]` набираются Antiqua PSCyr, не Academy — это так и задумано;
   - полужирного курсива нет, подставляется полужирное наклонное;
   - LuaLaTeX и XeLaTeX файлы Type 1 через `pscyr2.sty` не используют: для них `otf/Academy2-*.otf` и fontspec
     (пример в `README.md`); буквы ß в шрифте нет.
4. Проверка результата: `pdffonts файл.pdf` показывает `AcademyPSCyr2-*` типа `Type 1`. `Type 3` означает, что не подключён
   map-файл (`updmap-sys --enable Map=pscyr2.map`, а если пользователь запускал `updmap-user` — ещё и `updmap-user`).

## Если задача — изменить сам репозиторий

Что откуда берётся:

| Путь | Происхождение | Править руками |
|---|---|---|
| `pscyr/texmf/`, `pscyr/doc/` | PSCyr 0.4d из пакета Debian `tex-pscyr 0.4d~beta9-1` без гарнитур Monotype (Arial, Courier New, Times New Roman) и их строк в `pscyr.map` | нет; гарнитуры Monotype не возвращать |
| `texmf/` | результат `python3 src/build_pscyr2.py --out texmf` | нет — менять скрипт и пересобирать |
| `otf/` | результат `src/pscyr2_to_otf.py` (команды в `README.md`, «Пересборка») | нет |
| `src/`, `install.sh`, `test/test.tex`, `*.md` | исходники | да |
| `test/test.pdf` | сборка `test/test.tex` установленным шрифтом | пересобрать после изменений шрифта или sty |

Правила:

- `pscyr2.sty`, `*.fd` и `pscyr2.map` генерирует `build_pscyr2.py` (текст sty — в конце функции `main` и в константе
  `BOLD_MATH`). Правка готового файла в `texmf/` пропадёт при следующей сборке.
- Ширины букв менять нельзя: TFM и VF взяты из PSCyr как есть, и только поэтому переиспользуются. Изменение ширины требует
  новых метрик.
- Имена `acad2*`, `fyc*`, `fac2`, `AcademyPSCyr2-*` не менять: на них завязаны существующие документы, а переименование
  относительно PSCyr — требование лицензии LPPL.
- Жирная версия формул (`\boldmath`, `\bm`) дописывается только к версии `bold`; обычная версия формул должна оставаться
  побайтно прежней. После правки `BOLD_MATH` проверить оба случая на `test/test.tex`.
- `install.sh` должен работать в bash 3.2 (macOS): без `declare -A`, `mapfile`, `${x,,}`; из внешних команд — только
  `kpsewhich`, `mktexlsr`, `updmap-sys`, `updmap-user`, `tar`, `sudo` и POSIX-утилиты.
- В раздел «Откуда исходная версия» файла `README.md` вносить любое изменение происхождения файлов (новая версия PSCyr,
  другой источник, новые изменённые буквы).

Проверка без вмешательства в систему и в настройки пользователя — установка в отдельное дерево:

```sh
T=$(mktemp -d)   # если /tmp в оперативной памяти — это около 10 МБ
export TEXMFHOME=$T/home TEXMFVAR=$T/var TEXMFCONFIG=$T/config
./install.sh --user --with-pscyr
(cd $T && pdflatex -interaction=nonstopmode "$OLDPWD/test/test.tex" && pdffonts test.pdf)
./install.sh --user --uninstall
```

Ожидается: установщик печатает «Готово», в `pdffonts` есть `AcademyPSCyr2-Regular`, `-Italic`, `-Bold`,
`AntiquaPSCyr-Bold`, `CMEXB10` и нет `CMBX*` и `Type 3`.

Не делать без просьбы пользователя: системную установку через `sudo`, `updmap-user` в настоящем домашнем каталоге (меняет
то, как TeX пользователя видит системные шрифты), коммиты и отправку в удалённый репозиторий.

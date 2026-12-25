# pscyr2 — шрифт Academy для LaTeX с обычными P, Р, p, р

> **In English.** pscyr2 is a Cyrillic and Latin text font for LaTeX: Academy from the PSCyr collection, with the letters
> P, p (and Cyrillic Р, р) redrawn, because in the original they look like Greek rho. Everything needed is included.
> Install on Linux or macOS with `./install.sh` (system-wide) or `./install.sh --user`, then put
> `\usepackage[math]{pscyr2}` in the preamble (T2A, T1 or OT1 encoding). OpenType files for LuaLaTeX and XeLaTeX are in
> [otf/](otf/). License: LPPL 1.2 or later, see [LICENSE.md](LICENSE.md). The rest of the documentation is in Russian.

Шрифт Academy («Академическая») из коллекции PSCyr, в котором исправлены четыре буквы: в исходной Academy латинские P, p и
русские Р, р нарисованы как греческие Ρ, ρ. Остальное — как в PSCyr. Работает в pdfLaTeX и LaTeX + dvips, кодировки T2A, T1, OT1.

В репозитории лежит всё нужное для работы: готовые файлы шрифта, базовая коллекция PSCyr (на случай, если её нет в системе) и
установщик для Linux и macOS. Собирать ничего не нужно.

```latex
\usepackage[T2A]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage[english,russian]{babel}
\usepackage[math]{pscyr2}
```

Образец — [test/test.pdf](test/test.pdf).

## Установка

Нужен TeX Live (Linux) или MacTeX (macOS) с поддержкой кириллицы.

```sh
git clone https://github.com/plphys/pscyr2.git
cd pscyr2
./install.sh
```

Установщик копирует файлы в общий каталог TeX (`TEXMFLOCAL`), обновляет список файлов (`mktexlsr`) и подключает шрифт
(`updmap-sys`). После этого шрифт виден всем пользователям и всем программам: pdflatex, latexmk, редакторам. Если каталоги TeX
принадлежат root, установщик спросит пароль `sudo`.

| | Linux (Debian, Ubuntu) | macOS (MacTeX) |
|---|---|---|
| Пакеты TeX | `sudo apt install texlive-latex-recommended texlive-lang-cyrillic texlive-fonts-extra` | полный MacTeX — ничего; BasicTeX — `sudo tlmgr install collection-langcyrillic cmexb` |
| Куда ставится системно | `/usr/local/share/texmf` | `/usr/local/texlive/texmf-local` |
| Куда ставится с `--user` | `~/texmf` | `~/Library/texmf` |

Точные каталоги на своей машине: `kpsewhich -var-value TEXMFLOCAL` и `kpsewhich -var-value TEXMFHOME`.

Варианты запуска:

| Команда | Что делает |
|---|---|
| `./install.sh` | системная установка |
| `./install.sh --user` | только текущему пользователю, без `sudo` |
| `./install.sh --uninstall` | удалить pscyr2 (с `--user` — из домашнего каталога) |
| `./install.sh --with-pscyr` | поставить и PSCyr из репозитория, даже если он уже есть |
| `./install.sh --no-pscyr` | PSCyr не ставить |

**PSCyr.** pscyr2 работает поверх PSCyr: из него берутся `pscyr.sty`, кодировка `t2a.enc` и шрифт формул Antiqua. Если TeX уже
находит `pscyr.sty` (например, стоит пакет `tex-pscyr`), установщик берёт установленный PSCyr; если нет — ставит версию 0.4d из
каталога [pscyr/](pscyr/). На macOS PSCyr в MacTeX не входит, поэтому там он ставится из репозитория.

**Про `--user`.** После первого запуска `updmap-user` TeX перестаёт следить за системным списком шрифтов этого пользователя:
после установки новых шрифтов системно (apt, tlmgr) нужно снова выполнить `updmap-user`. Поэтому системная установка надёжнее.
Если `updmap-user` уже когда-то запускался, `./install.sh` это заметит и обновит пользовательский список сам.

Где проверено:

| | Debian, TeX Live 2026 | macOS 27 (Apple Silicon), MacTeX 2026 |
|---|---|---|
| `./install.sh --user`, образец в pdfLaTeX, `--uninstall` | работает | работает |
| OTF через fontspec | LuaLaTeX | XeLaTeX |
| системная установка (`sudo`) | не проверялась | не проверялась |

### Проверка

```sh
kpsewhich pscyr2.sty acad2r.pfb pscyr2.map     # три пути
cd test && pdflatex test.tex && pdffonts test.pdf
```

В выводе `pdffonts` должны быть `AcademyPSCyr2-Regular`, `-Italic`, `-Bold` с типом `Type 1`. Если вместо них `Type 3` или
шрифт выглядит растровым — не подключён map-файл, см. ниже.

## Использование

- `\usepackage[math]{pscyr2}` — текст набирается Academy, формулы — Antiqua PSCyr (у самой Academy математических знаков нет).
  Без `[math]` формулы остаются в Computer Modern. Опции те же, что у `pscyr`.
- Пакет заменяет пару `\usepackage[math]{pscyr}` + `\renewcommand{\rmdefault}{fac}`; подключать `pscyr` отдельно не нужно.
- Начертания: прямое, курсив, полужирное, наклонное, капитель. Полужирного курсива у Academy нет — подставляется полужирное
  наклонное.
- Жирные формулы работают: `\boldmath`, `\mathversion{bold}`, `\bm`. Жирными становятся и буквы, и цифры, и `\mathrm`, и
  большие операторы. **`bm` подключать после `pscyr2`** — иначе жирные цифры возьмутся из Computer Modern.
- Остальные гарнитуры PSCyr доступны как обычно: `\textsf` — Textbook, `\texttt` — ER Kurier, команды `\aqfamily`,
  `\jnfamily` и другие из `pscyr.sty`. Исходная Academy — `\fontfamily{fac}\selectfont`, исправленная — `\acfamily`.
- Семейство NFSS — `fac2`, файлы шрифта — `fyc*.tfm`, `acad2{r,i,b}.pfb`.

### LuaLaTeX, XeLaTeX и другие программы

Для fontspec, matplotlib, Inkscape в каталоге [otf/](otf/) лежат те же три начертания в формате OpenType
(`Academy2-Regular.otf`, `-Italic.otf`, `-Bold.otf`, семейство «Academy PSCyr2») с кернингом и немецкими умлаутами. Буквы ß в
шрифте нет. Чтобы шрифт видели все программы, скопировать файлы в `~/.local/share/fonts` (Linux, затем `fc-cache`) или
`~/Library/Fonts` (macOS).

```latex
\usepackage{fontspec}
\setmainfont{Academy2}[Path=./otf/, Extension=.otf,
  UprightFont=*-Regular, ItalicFont=*-Italic, BoldFont=*-Bold,
  BoldItalicFont=*-Bold, BoldItalicFeatures={FakeSlant=0.2}]
```

## Откуда исходная версия

**PSCyr.** Основа — коллекция кириллических шрифтов Type 1 PSCyr версии 0.4d (0.4d-beta9), автор сборки — Александр Лебедев
(химический факультет МГУ), 2000–2005. Исходный адрес: `ftp://scon155.phys.msu.su/pub/russian/psfonts/0.4d-beta/` (сейчас
недоступен). Сюда файлы взяты из пакета Debian `tex-pscyr 0.4d~beta9-1` (упаковал Сергей Голован, 2005);
`dpkg -V` перед копированием подтвердил, что файлы пакета не менялись. Они лежат в [pscyr/texmf/](pscyr/texmf/), документация
автора — в [pscyr/doc/](pscyr/doc/) (`README.ru.txt` перекодирован из KOI8-R в UTF-8, остальное как есть).

Из пакета убраны только гарнитуры Arial, Courier New и Times New Roman (семейства `far`, `fcr`, `ftm`) и их строки в `pscyr.map`:
они сделаны из шрифтов Monotype, права на которые не позволяют их распространять. pscyr2 они не нужны; команды `\arfamily`,
`\crfamily`, `\tmfamily` из `pscyr.sty` с этой версией PSCyr не работают. Остальные файлы не изменены.

**Academy.** По описанию автора PSCyr, первые шрифты коллекции собрал Сергей Наумов в 1995 г.; гарнитуру Academy добавил
Константин Чумаченко в версии 0.3, происхождение её рисунка в документации названо неизвестным. Буквы P, Р, p, р в виде
греческих — особенность самого рисунка, она есть во всех начертаниях.

**Что изменено в pscyr2.** Только контуры четырёх букв в трёх файлах `acade1.pfb` (курсив), `acade2.pfb` (прямой), `acade3.pfb`
(полужирный); новые буквы собраны из букв того же начертания:

- P, Р — мягкий знак Ь, отражённый по вертикали (в курсиве — со сдвигом, сохраняющим наклон);
- p, р — буква d, повёрнутая на 180°, с хвостом, укороченным до глубины прежней p.

Ширины букв не тронуты, поэтому метрики и кернинг PSCyr используются прежние, под новыми именами:

| PSCyr | pscyr2 |
|---|---|
| `acade2.pfb`, `acade3.pfb`, `acade1.pfb` | `acad2r.pfb`, `acad2b.pfb`, `acad2i.pfb` |
| `AcademyPSCyr-Regular` (имя PostScript) | `AcademyPSCyr2-Regular` |
| `fac*.tfm`, `fac*.vf` | `fyc*.tfm`, `fyc*.vf` |
| семейство `fac`, `t2afac.fd` | семейство `fac2`, `t2afac2.fd` |
| `pscyr.map` | `pscyr2.map` |

Кроме того, `pscyr2.sty` при опции `[math]` доопределяет жирную версию формул: в `pscyr` жирными становились только буквы,
а цифры, `\mathrm` и большие операторы оставались светлыми.

Всё это делает скрипт [src/build_pscyr2.py](src/build_pscyr2.py) (автор изменений — В. В. Анненков, 2026). Версия в репозитории
собрана 2026-12-25 из скрипта от 2026-12-14 (с жирными формулами). Файлы OTF получены из pscyr2 скриптом
[src/pscyr2_to_otf.py](src/pscyr2_to_otf.py).

## Состав репозитория

| Каталог | Содержимое |
|---|---|
| `texmf/` | готовое дерево pscyr2: `pscyr2.sty`, `*.fd`, `tfm`, `vf`, `pfb`, `pscyr2.map` |
| `pscyr/texmf/` | PSCyr 0.4d без Arial, Courier New и Times New Roman |
| `pscyr/doc/` | документация и сведения об авторских правах PSCyr |
| `otf/` | OpenType-версия для LuaLaTeX и других программ |
| `src/` | скрипты сборки |
| `test/` | пробный документ и его PDF |
| `install.sh` | установщик |

## Пересборка

Нужна, только если меняется рисунок букв или `pscyr2.sty`. Требуются установленный PSCyr, `t1utils` (`t1disasm`, `t1asm`),
`vftovp`/`vptovf` из TeX Live и Python с `fonttools`.

```sh
python3 src/build_pscyr2.py --out texmf
P=texmf/fonts/type1/public/pscyr2; M=texmf/fonts/tfm/public/pscyr2    # OTF; нужен установленный PSCyr (t2a.enc)
python3 src/pscyr2_to_otf.py $P/acad2r.pfb $M/fycr6a.tfm  otf/Academy2-Regular.otf Regular
python3 src/pscyr2_to_otf.py $P/acad2i.pfb $M/fycri6a.tfm otf/Academy2-Italic.otf  Italic
python3 src/pscyr2_to_otf.py $P/acad2b.pfb $M/fycb6a.tfm  otf/Academy2-Bold.otf    Bold
```

## Если не работает

| Симптом | Причина и что сделать |
|---|---|
| `File 'pscyr2.sty' not found` | TeX не видит каталог установки: `sudo mktexlsr`; проверить `kpsewhich pscyr2.sty` |
| `File 'pscyr.sty' not found` | нет PSCyr: `./install.sh --with-pscyr` |
| Шрифт растровый, `pdffonts` показывает `Type 3`, или `Font fycr6a ... not found` в логе | не подключён map-файл: `sudo updmap-sys --enable Map=pscyr2.map --enable Map=pscyr.map`; если когда-то запускался `updmap-user` — ещё и `updmap-user` |
| `File 't2aenc.def' not found` | нет поддержки кириллицы: `texlive-lang-cyrillic` или `tlmgr install collection-langcyrillic` |
| `Font OMX/pscyrIIex/bx/n ... cmexb10 not found` | нет шрифта cmexb: `texlive-fonts-extra` или `tlmgr install cmexb` |
| Жирные цифры в формулах — из Computer Modern | `bm` подключён раньше `pscyr2`: поменять порядок |
| P и р по-прежнему «греческие» | в документе остался `\renewcommand{\rmdefault}{fac}` или `\usepackage{pscyr}` вместо `pscyr2` |

## Лицензия

PSCyr распространяется на условиях LaTeX Project Public License версии 1.2 или новее; pscyr2 как производная работа — на тех же
условиях. Подробности — в [LICENSE.md](LICENSE.md).

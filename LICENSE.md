# Лицензия

## PSCyr (каталог `pscyr/`)

Коллекция PSCyr 0.4d: Copyright 2000–2005 Alexander Lebedev <swan@mch.chem.msu.su>.

> This collection may be distributed and/or modified under the conditions of the LaTeX Project Public License,
> either version 1.2 or any later version.

Текст лицензии: <https://www.latex-project.org/lppl/>. Формулировка взята из файла `copyright` пакета Debian `tex-pscyr`
(копия — `pscyr/doc/copyright.debian`).

Отличие от исходного пакета: удалены гарнитуры Arial, Courier New и Times New Roman (семейства `far`, `fcr`, `ftm`: файлы
`pfb`, `afm`, `tfm`, `vf`, `fd`) и их строки в `pscyr.map`. Они построены из шрифтов Windows, права на которые принадлежат
Monotype. Остальные файлы не изменены. Полная коллекция — в пакете Debian `tex-pscyr`.

Оставшиеся гарнитуры тоже разного происхождения, см. `pscyr/doc/README.ru.txt`, раздел «История коллекции», и поле `Notice`
в файлах `pfb`.

## pscyr2 (каталоги `texmf/`, `otf/`, `src/`, `install.sh`)

Производная работа от PSCyr: шрифт Academy с изменёнными контурами букв P, Р, p, р и дополненный стилевой файл.
Автор изменений — В. В. Анненков, 2026. Распространяется на тех же условиях: LPPL версии 1.2 или новее.

Как требует LPPL, изменённые файлы переименованы и не заменяют исходные: `acade*.pfb` → `acad2*.pfb`, `fac*` → `fyc*`,
семейство `fac` → `fac2`, `pscyr.sty` → `pscyr2.sty`, имена PostScript `AcademyPSCyr-*` → `AcademyPSCyr2-*`. Перечень
изменений — в `README.md`, раздел «Откуда исходная версия».

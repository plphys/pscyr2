#!/usr/bin/env bash
# Установка шрифта pscyr2 (Academy PSCyr с обычными P, Р, p, р) в TeX Live / MacTeX. Linux и macOS.
#
#   ./install.sh               системно: в TEXMFLOCAL, updmap-sys (спросит пароль sudo, если нужен)
#   ./install.sh --user        только себе: в TEXMFHOME (~/texmf, на macOS ~/Library/texmf), updmap-user
#   ./install.sh --uninstall   удалить pscyr2 (с --user — из TEXMFHOME); PSCyr остаётся
#
#   --with-pscyr   поставить и базовый PSCyr из репозитория, даже если он уже есть в системе
#   --no-pscyr     PSCyr не ставить
# По умолчанию PSCyr ставится, только если TeX его не находит (pscyr2 без него не работает).
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
MODE=sys; ACTION=install; PSCYR=auto
for a in "$@"; do
  case "$a" in
    --user) MODE=user ;;
    --system) MODE=sys ;;
    --uninstall) ACTION=uninstall ;;
    --with-pscyr) PSCYR=yes ;;
    --no-pscyr) PSCYR=no ;;
    -h|--help) sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "неизвестный ключ: $a (см. --help)" >&2; exit 2 ;;
  esac
done

for t in kpsewhich mktexlsr updmap-sys updmap-user; do
  command -v "$t" >/dev/null || { echo "не найден $t: установите TeX Live (Linux) или MacTeX (macOS)" >&2; exit 1; }
done

if [ "$MODE" = sys ]; then
  DEST=$(kpsewhich -var-value TEXMFLOCAL); UPDMAP=updmap-sys
else
  DEST=$(kpsewhich -var-value TEXMFHOME); UPDMAP=updmap-user
fi
DEST=${DEST%%[:;]*}
[ -n "$DEST" ] || { echo "kpsewhich не вернул каталог установки" >&2; exit 1; }

# sudo нужен только в системном режиме и только если каталоги TeX не принадлежат пользователю
SUDO=()
if [ "$MODE" = sys ] && [ "$(id -u)" != 0 ]; then
  p=$DEST; while [ ! -e "$p" ]; do p=$(dirname "$p"); done
  cfg=$(kpsewhich -var-value TEXMFSYSCONFIG); var=$(kpsewhich -var-value TEXMFSYSVAR)
  if [ ! -w "$p" ] || [ ! -w "$cfg" ] || [ ! -w "$var" ]; then SUDO=(sudo env "PATH=$PATH"); fi
fi
run() { if [ ${#SUDO[@]} -gt 0 ]; then "${SUDO[@]}" "$@"; else "$@"; fi; }

copy_tree() {  # copy_tree ИСТОЧНИК: содержимое дерева TDS -> $DEST
  run mkdir -p "$DEST"
  (cd "$1" && tar cf - .) | run tar xf - -C "$DEST" --no-same-owner
}

# updmap печатает сотни строк: при успехе показать только предупреждения по существу, при ошибке — конец вывода.
# Предупреждение о переходе на пользовательские map-файлы штатное, вместо него установщик печатает своё пояснение.
quiet_updmap() {
  local log rc=0; log=$(mktemp "${TMPDIR:-/tmp}/pscyr2.XXXXXX")
  "$@" >"$log" 2>&1 || rc=$?
  if [ $rc != 0 ]; then
    tail -n 30 "$log" >&2; echo "updmap завершился с ошибкой ($rc)" >&2
  else
    grep -E 'WARNING|ERROR' "$log" | grep -vE "switching to updmap's per-user|please check warnings above" >&2 || true
  fi
  rm -f "$log"
  return $rc
}

# если пользователь когда-либо запускал updmap-user, его pdftex.map заслоняет системный — пересобрать
refresh_user_maps() {
  [ "$MODE" = sys ] || return 0
  local m; m=$(kpsewhich pdftex.map || true)
  case "$m" in
    "$HOME"/*) echo "У пользователя свои map-файлы ($m) — обновляю их: updmap-user"
               quiet_updmap updmap-user ;;
  esac
}

if [ "$ACTION" = uninstall ]; then
  run "$UPDMAP" --disable pscyr2.map >/dev/null 2>&1 || true
  for d in tex/latex/pscyr2 fonts/type1/public/pscyr2 fonts/tfm/public/pscyr2 fonts/vf/public/pscyr2 fonts/map/dvips/pscyr2; do
    run rm -rf "$DEST/$d"
  done
  [ "$MODE" = user ] || run mktexlsr "$DEST" >/dev/null
  quiet_updmap run "$UPDMAP"
  refresh_user_maps
  echo "pscyr2 удалён из $DEST"
  exit 0
fi

echo "Каталог установки: $DEST"
if [ "$PSCYR" = auto ]; then
  found=$(kpsewhich pscyr.sty || true)
  case "$found" in
    "") PSCYR=yes ;;
    "$DEST"/*) PSCYR=yes ;;   # ставили отсюда же — обновить
    *) PSCYR=no; echo "PSCyr уже установлен ($found) — беру его" ;;
  esac
fi
if [ "$PSCYR" = yes ]; then
  echo "Ставлю базовый PSCyr 0.4d"
  copy_tree "$HERE/pscyr/texmf"
fi
echo "Ставлю pscyr2"
copy_tree "$HERE/texmf"
[ "$MODE" = user ] || run mktexlsr "$DEST" >/dev/null

MAPS=(--enable Map=pscyr2.map)
[ "$PSCYR" = yes ] && MAPS+=(--enable Map=pscyr.map)
echo "Подключаю map-файлы: $UPDMAP ${MAPS[*]}"
quiet_updmap run "$UPDMAP" "${MAPS[@]}"
[ "$MODE" = sys ] || echo "  Теперь список шрифтов у вас свой: после установки новых шрифтов через apt или tlmgr выполните updmap-user"
refresh_user_maps

echo "Проверка:"
ok=1
for f in pscyr2.sty pscyr.sty t2afac2.fd fycr6a.tfm acad2r.pfb faqr6a.tfm t2a.enc pscyr2.map; do
  p=$(kpsewhich "$f" || true)
  if [ -n "$p" ]; then echo "  $f -> $p"; else echo "  $f НЕ НАЙДЕН"; ok=0; fi
done
m=$(kpsewhich pdftex.map || true)
if [ -n "$m" ] && grep -q '^fycr6a ' "$m"; then echo "  pdftex.map содержит pscyr2 ($m)"; else echo "  в pdftex.map нет pscyr2 ($m)"; ok=0; fi
[ $ok = 1 ] || { echo "Установка неполная, см. README.md, раздел «Если не работает»" >&2; exit 1; }
echo "Готово. Пробный документ: cd test && pdflatex test.tex"

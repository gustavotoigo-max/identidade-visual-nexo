#!/usr/bin/env bash
# Exporta os PNG e o favicon.ico a partir dos SVG (requer Google Chrome e ImageMagick).
set -euo pipefail
cd "$(dirname "$0")/.."
TMP=$(mktemp -d)
render() { # svg largura altura saida
  printf '<html><body style="margin:0;background:transparent"><img src="file://%s" style="width:%spx;height:%spx;display:block"></body></html>' "$PWD/$1" "$2" "$3" > "$TMP/r.html"
  google-chrome --headless --no-sandbox --disable-gpu --hide-scrollbars --allow-file-access-from-files \
    --default-background-color=00000000 --window-size="$2,$3" --screenshot="$4" "file://$TMP/r.html" >/dev/null 2>&1
}
dim() { sed -E 's/.*viewBox="0 0 ([0-9.]+) ([0-9.]+)".*/\1 \2/;q' "$1"; }
mkdir -p marca/png marca/favicon
for v in cor negativo mono-escuro mono-claro; do
  for s in 64 128 256 512 1024; do render "marca/svg/nexotool-simbolo-$v.svg" $s $s "marca/png/nexotool-simbolo-$v-$s.png"; done
  for kind in horizontal vertical logotipo; do
    read w h < <(dim "marca/svg/nexotool-$kind-$v.svg")
    for H in 128 512; do W=$(python3 -c "print(round($w*$H/$h))"); render "marca/svg/nexotool-$kind-$v.svg" $W $H "marca/png/nexotool-$kind-$v-${H}px.png"; done
  done
done
for f in marca/svg/produto-*.svg; do
  read w h < <(dim "$f"); W=$(python3 -c "print(round($w*128/$h))"); render "$f" $W 128 "marca/png/$(basename "${f%.svg}")-128px.png"
done
for s in 16 32 48 180 192 512; do render marca/favicon/favicon.svg $s $s "$TMP/f$s.png"; done
cp "$TMP/f180.png" marca/favicon/apple-touch-icon.png
cp "$TMP/f192.png" marca/favicon/icon-192.png
cp "$TMP/f512.png" marca/favicon/icon-512.png
convert "$TMP/f16.png" "$TMP/f32.png" "$TMP/f48.png" marca/favicon/favicon.ico
# Ícone de aplicativo Windows (.ico com 16–256) a partir do símbolo colorido
for s in 16 24 32 48 64 128 256; do render marca/svg/nexotool-simbolo-cor.svg $s $s "$TMP/a$s.png"; done
convert "$TMP"/a{16,24,32,48,64,128,256}.png marca/favicon/nexotool-app.ico
rm -rf "$TMP"
echo "PNG exportados."

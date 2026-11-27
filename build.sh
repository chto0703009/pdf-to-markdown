#!/bin/zsh
# Bygger "PDF till Markdown.app" och en DMG för Apple Silicon (arm64) och Intel (x86_64).
# Kräver python.org Python 3 (universal2) och Rosetta 2 för Intel-bygget.
set -euo pipefail
cd "$(dirname "$0")"

APP="PDF till Markdown"
# Version och upphovsperson hämtas från pdf2md.py
VERSION="${VERSION:-$(sed -n 's/^__version__ = "\(.*\)"/\1/p' pdf2md.py)}"
COPYRIGHT="$(sed -n 's/^AUTHOR = "\(.*\)"/© 2026 \1/p' pdf2md.py)"
PY=/Library/Frameworks/Python.framework/Versions/3.13/bin/python3.13

# Under Rosetta kan xcrun-shimsen (lipo m.fl.) inte laddas, så vi pekar
# PyInstaller på de riktiga verktygen och kör dem som arm64/native.
TOOLS="$PWD/.build/tools"
mkdir -p "$TOOLS"
for t in lipo codesign install_name_tool otool strip; do
  real=$(xcrun -f $t 2>/dev/null || echo /usr/bin/$t)
  printf '#!/bin/sh\nexec arch -%s "%s" "$@"\n' "$(uname -m)" "$real" > "$TOOLS/$t"
  chmod +x "$TOOLS/$t"
done

build_arch() {
  local arch=$1 label=$2 req=$3
  local venv=".build/venv-$arch"
  echo "==> Bygger för $arch"
  if [[ ! -x "$venv/bin/python" ]]; then
    arch -$arch "$PY" -m venv "$venv"
    arch -$arch "$venv/bin/pip" install -q --upgrade pip
    arch -$arch "$venv/bin/pip" install -q --only-binary=pymupdf -r "$req" pyinstaller
  fi
  rm -rf ".build/$arch"
  PATH="$TOOLS:$PATH" arch -$arch "$venv/bin/pyinstaller" --noconfirm --windowed \
    --name "$APP" \
    --osx-bundle-identifier se.pdf-to-markdown.app \
    --target-arch "$arch" \
    --icon "$PWD/icon/AppIcon.icns" \
    --add-data "$PWD/icon/icon.png:icon" \
    --collect-all pymupdf4llm --collect-all pymupdf \
    --distpath ".build/$arch/dist" --workpath ".build/$arch/work" \
    --specpath ".build/$arch" \
    pdf2md.py

  # Version och copyright i Info.plist (syns i Finder → Visa info)
  local plist=".build/$arch/dist/$APP.app/Contents/Info.plist"
  /usr/libexec/PlistBuddy -c "Set :CFBundleShortVersionString $VERSION" "$plist"
  /usr/libexec/PlistBuddy -c "Delete :NSHumanReadableCopyright" "$plist" 2>/dev/null || true
  /usr/libexec/PlistBuddy -c "Add :NSHumanReadableCopyright string $COPYRIGHT" "$plist"
  # Signera om (ad hoc) eftersom Info.plist ändrats
  "$TOOLS/codesign" --force --deep --sign - ".build/$arch/dist/$APP.app"

  # DMG med appen + genväg till Program-mappen
  local stage=".build/$arch/dmg"
  rm -rf "$stage"; mkdir -p "$stage" dist
  cp -R ".build/$arch/dist/$APP.app" "$stage/"
  ln -s /Applications "$stage/Program"
  local dmg="dist/PDF-till-Markdown-$VERSION-$label.dmg"
  rm -f "$dmg"
  hdiutil create -quiet -volname "$APP" -srcfolder "$stage" -ov -format UDZO "$dmg"
  echo "    -> $dmg"
}

# Intel: PyMuPDF 2.x saknar färdiga x86_64-paket, så Intel använder 1.28.2.
build_arch arm64 apple-silicon requirements.txt
build_arch x86_64 intel requirements-intel.txt

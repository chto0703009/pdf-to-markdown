#!/bin/zsh
# Builds "PDF to Markdown.app" and a DMG for Apple Silicon (arm64) and Intel (x86_64).
# Requires python.org Python 3 (universal2) and Rosetta 2 for the Intel build.
set -euo pipefail
cd "$(dirname "$0")"

# App name, version and author are read from pdf2md.py
APP="$(sed -n 's/^APP_NAME = "\(.*\)"/\1/p' pdf2md.py)"
VERSION="${VERSION:-$(sed -n 's/^__version__ = "\(.*\)"/\1/p' pdf2md.py)}"
COPYRIGHT="$(sed -n 's/^AUTHOR = "\(.*\)"/© 2026 \1/p' pdf2md.py)"
PY=/Library/Frameworks/Python.framework/Versions/3.13/bin/python3.13

# Under Rosetta the xcrun shims (lipo etc.) cannot load, so we point
# PyInstaller at the real tools and run them natively.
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
  local tkdnd_platform=osx-arm64
  [[ "$arch" != x86_64 ]] || tkdnd_platform=osx-x64
  echo "==> Building for $arch"
  if [[ ! -x "$venv/bin/python" ]]; then
    arch -$arch "$PY" -m venv "$venv"
    arch -$arch "$venv/bin/pip" install -q --upgrade pip
    arch -$arch "$venv/bin/pip" install -q pyinstaller
  fi
  arch -$arch "$venv/bin/pip" install -q --only-binary=pymupdf -r "$req"
  local tkdnd_dir
  tkdnd_dir=$(arch -$arch "$venv/bin/python" -c 'import pathlib, tkinterdnd2; print(pathlib.Path(tkinterdnd2.__file__).parent / "tkdnd")')
  local tkdnd_dest="tkinterdnd2/tkdnd/$tkdnd_platform"
  rm -rf ".build/$arch"
  PATH="$TOOLS:$PATH" arch -$arch "$venv/bin/pyinstaller" --noconfirm --windowed \
    --name "$APP" \
    --osx-bundle-identifier se.pdf-to-markdown.app \
    --target-arch "$arch" \
    --icon "$PWD/icon/AppIcon.icns" \
    --add-data "$PWD/icon/icon.png:icon" \
    --add-binary "$tkdnd_dir/$tkdnd_platform/*.dylib:$tkdnd_dest" \
    --add-data "$tkdnd_dir/$tkdnd_platform/*.tcl:$tkdnd_dest" \
    --collect-all pymupdf4llm --collect-all pymupdf \
    --distpath ".build/$arch/dist" --workpath ".build/$arch/work" \
    --specpath ".build/$arch" \
    pdf2md.py

  # Version and copyright in Info.plist (shown in Finder → Get Info)
  local plist=".build/$arch/dist/$APP.app/Contents/Info.plist"
  /usr/libexec/PlistBuddy -c "Set :CFBundleShortVersionString $VERSION" "$plist"
  /usr/libexec/PlistBuddy -c "Delete :NSHumanReadableCopyright" "$plist" 2>/dev/null || true
  /usr/libexec/PlistBuddy -c "Add :NSHumanReadableCopyright string $COPYRIGHT" "$plist"
  /usr/bin/plutil -insert CFBundleDocumentTypes -json \
    '[{"CFBundleTypeName":"PDF document","CFBundleTypeRole":"Viewer","LSHandlerRank":"Alternate","LSItemContentTypes":["com.adobe.pdf"]}]' "$plist"
  # Re-sign (ad hoc) since Info.plist changed
  "$TOOLS/codesign" --force --deep --sign - ".build/$arch/dist/$APP.app"

  # DMG with the app + a shortcut to the Applications folder
  local stage=".build/$arch/dmg"
  rm -rf "$stage"; mkdir -p "$stage" dist
  cp -R ".build/$arch/dist/$APP.app" "$stage/"
  ln -s /Applications "$stage/Applications"
  local dmg="dist/PDF-to-Markdown-$VERSION-$label.dmg"
  rm -f "$dmg"
  hdiutil create -quiet -volname "$APP" -srcfolder "$stage" -ov -format UDZO "$dmg"
  echo "    -> $dmg"
}

# Intel: PyMuPDF 2.x has no prebuilt x86_64 wheels, so Intel uses 1.28.2.
build_arch arm64 apple-silicon requirements.txt
build_arch x86_64 intel requirements-intel.txt

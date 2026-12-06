#!/usr/bin/env bash
# Project-local TeX Live. Requires curl, Perl, tar, xz, gpg and installed Noto fonts.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
repo=${GROUP89_TEX_MIRROR:-https://ctan.math.illinois.edu/systems/texlive/tlnet}
install_dir="$PWD/.texlive"
if [[ ! -d "$install_dir/texmf/bin" ]]; then
  mkdir -p "$install_dir/installer"
  curl -fsSL --retry 2 "$repo/install-tl-unx.tar.gz" -o "$install_dir/installer.tgz"
  tar -xzf "$install_dir/installer.tgz" --strip-components=1 -C "$install_dir/installer"
  "$install_dir/installer/install-tl" --no-interaction --no-doc-install --no-src-install \
    --scheme minimal --texdir "$install_dir/texmf" --texuserdir "$install_dir/user" \
    --repository "$repo"
fi
platform=$("$install_dir/installer/install-tl" --print-platform)
export PATH="$install_dir/texmf/bin/$platform:$PATH"
tlmgr --repository "$repo" install latex-bin xetex latexmk beamer fontspec amsmath booktabs bookmark latex-fonts
printf 'Enable TeX Live in this shell with:\nexport PATH="$PWD/.texlive/texmf/bin/%s:$PATH"\n' "$platform"

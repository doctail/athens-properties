# sourced by pod_run.sh and pod_bench.sh: installs bpy 5.3 (Python 3.13 via uv) in $OUT/venv once, sets PY.
# Needs: OUT, log(), die(). Skipped when PY is already set (local checks).
if [ -z "${PY:-}" ]; then
  if [ -x "$OUT/venv/bin/python" ] && "$OUT/venv/bin/python" -c "import bpy, cairosvg, OpenEXR" 2>/dev/null; then
    PY="$OUT/venv/bin/python"; log "installazione: venv gia' pronto"
  else
    log "installazione: inizio"
    command -v nvidia-smi >/dev/null || die "nvidia-smi non trovato: pod senza GPU NVIDIA?"
    nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader | sed 's/^/[build] gpu: /'
    if command -v apt-get >/dev/null && [ "$(id -u)" = 0 ]; then
      export DEBIAN_FRONTEND=noninteractive
      apt-get update -qq >/dev/null 2>&1
      apt-get install -y -qq ffmpeg libcairo2 libx11-6 libxrender1 libxfixes3 libxi6 libxkbcommon0 libxext6 libsm6 libice6 libgl1 \
        libegl1 libopengl0 libglvnd0 >/dev/null 2>&1 || log "apt-get: qualche pacchetto non installato (continuo)"
    fi
    command -v ffmpeg >/dev/null || die "ffmpeg mancante"
    mkdir -p "$OUT/bin"
    if [ ! -x "$OUT/bin/uv" ]; then
      curl -fsSL https://github.com/astral-sh/uv/releases/latest/download/uv-x86_64-unknown-linux-gnu.tar.gz \
        | tar -xz -C "$OUT/bin" --strip-components=1 2>/dev/null || python3 -m pip install -q uv --target "$OUT/bin/uvpkg"
      [ -x "$OUT/bin/uv" ] || ln -sf "$OUT/bin/uvpkg/bin/uv" "$OUT/bin/uv"
    fi
    UV="$OUT/bin/uv"; [ -x "$UV" ] || die "uv non installato"
    export UV_PYTHON_INSTALL_DIR="$OUT/pythons" UV_CACHE_DIR="$OUT/uvcache"
    [ -x "$OUT/venv/bin/python" ] || "$UV" venv -q --python 3.13 "$OUT/venv" || die "venv Python 3.13 non creato"
    "$UV" pip install -q --python "$OUT/venv/bin/python" "bpy==5.3.0" cairosvg pillow numpy OpenEXR || die "pip install bpy fallito"
    PY="$OUT/venv/bin/python"
  fi
  "$PY" -c "import bpy, cairosvg, OpenEXR; print('[build] bpy', bpy.app.version_string)" || die "import bpy/cairosvg/OpenEXR fallito (librerie di sistema?)"
else
  log "installazione: saltata (PY=$PY)"
fi

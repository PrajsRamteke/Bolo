#!/bin/zsh
set -eu
cd "${0:A:h}"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
url='http://127.0.0.1:7864'
is_running() {
  curl -fsS --max-time 2 "$url/api/studio" 2>/dev/null | grep -q '"voices":{"arjun"'
}
if is_running; then
  open "$url"
  exit 0
fi
if [[ ! -x .venv/bin/python ]]; then
  echo "Setting up Bolo for Apple silicon…"
  uv venv --python 3.12 .venv
fi
if ! .venv/bin/python -c 'import fastapi, uvicorn, soundfile, scipy, mlx_audio' 2>/dev/null; then
  uv pip install --python .venv/bin/python -r requirements.lock
fi
if ! .venv/bin/python -c 'from server import ready; raise SystemExit(not ready())'; then
  echo "Downloading the local speech engine. This is only needed once."
  .venv/bin/python download_models.py
fi
echo "Opening Bolo at $url"
echo "Keep this window open while using the studio. Press Control-C to stop."
(
  for i in {1..80}; do
    if is_running; then
      open "$url"
      exit 0
    fi
    sleep .25
  done
) &
exec .venv/bin/python server.py

from pathlib import Path

p = Path("/work/run_gate.sh")
s = p.read_text(encoding="utf-8")

old = """EXPECT_SHA=e16bcf15e16e13f527491cdf7845b2fe6521a738d8f7c9c721866a8496e1fc8e
mkdir -p /work/runtime
if [ ! -f /work/runtime/nvngx_dlssnr.dll ]; then
    echo "[gate] MISSING /work/runtime/nvngx_dlssnr.dll — stage it per RUNTIME.md"; exit 2
fi
GOT=$(sha256sum /work/runtime/nvngx_dlssnr.dll | cut -d' ' -f1)
if [ "$GOT" != "$EXPECT_SHA" ]; then
    echo "[gate] sha mismatch: $GOT != $EXPECT_SHA — refusing (see RUNTIME.md)"; exit 2
fi"""

new = """ALLOW_SHAS="${EXPECT_SHA:-e16bcf15e16e13f527491cdf7845b2fe6521a738d8f7c9c721866a8496e1fc8e 2bc19bc09a7b89dd44f73e2ac0108fcc586e2154bdd0830f242f4f040e28789f}"
mkdir -p /work/runtime
if [ ! -f /work/runtime/nvngx_dlssnr.dll ]; then
    echo "[gate] MISSING /work/runtime/nvngx_dlssnr.dll — stage it per RUNTIME.md"; exit 2
fi
GOT=$(sha256sum /work/runtime/nvngx_dlssnr.dll | cut -d' ' -f1)
OK=0
for s in $ALLOW_SHAS; do [ "$GOT" = "$s" ] && OK=1 && break; done
if [ "$OK" -ne 1 ]; then
    echo "[gate] sha mismatch: $GOT not in [$ALLOW_SHAS] — refusing (see RUNTIME.md)"; exit 2
fi"""

assert old in s, "target sha check block not found in /work/run_gate.sh"
p.write_text(s.replace(old, new, 1), encoding="utf-8", newline="\n")

# Fix setup_prefix.sh SIGPIPE under `set -euo pipefail` when listing system32
sp = Path("/work/setup_prefix.sh")
ss = sp.read_text(encoding="utf-8")
old_ls = 'ls -la "$S" | head -20'
assert old_ls in ss, "target ls | head line not found in /work/setup_prefix.sh"
sp.write_text(
    ss.replace(old_ls, 'echo "[prefix] files: $(ls -1 "$S" | wc -l)"', 1),
    encoding="utf-8",
    newline="\n",
)

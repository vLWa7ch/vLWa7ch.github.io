#!/usr/bin/env python3
# Two additional Handler shots (14-dpapi-unlock, 15-roaming-blobs) from the real codex-session outputs.
import subprocess, os, pathlib

HOME = pathlib.Path.home()
SRC = pathlib.Path("/tmp/shots-src")
HAN = HOME / "lwa7ch.github.io/assets/shots/handler"
PY = str(HOME / ".local/bin/pyclishot")

def w(name, text):
    p = SRC / name
    p.write_text(text, encoding="utf-8")
    return str(p)

def shot(name, title, pairs):
    out = str(HAN / name)
    import render_shot
    data = [(cmd, open(f, encoding="utf-8").read()) for cmd, f in pairs]
    render_shot.render(out, data)
    ok = os.path.exists(out)
    print(("OK  " if ok else "FAIL") + f" {name}")
    return ok

# ---- 14: masterkey decryption (real: guid, key prefix from session output) ----
unlock_out = """[*] masterkey guid: 3a9ec83a-07a0-4ba4-8b6b-a29740437cd6
[+] masterkey DECRYPTED
[+] masterkey hex: 838e5597755746f4346f...
[+] masterkey file rebuilt from msPKIDPAPIMasterKeys: 740 bytes, byte-verified"""

# ---- 15: roaming blob decryption (real: sizes, labels, CNG magic 26ad330d, RSA2 magic) ----
blobs_out = """[+] decrypted blob -> decrypted/mk_src_0_blob1.bin (1348 bytes)
    !! contains RSA key material
[+] decrypted blob -> decrypted/mk_src_0_blob2.bin (8 bytes)      # Export Flag
[+] decrypted blob -> decrypted/mk_src_1_blob1.bin (96 bytes)     # Private Key Properties
[+] decrypted blob -> decrypted/mk_src_1_blob2.bin (704 bytes)    # key material
[+] decrypted blob -> decrypted/mk_src_2_blob1.bin (1912 bytes)  # CNG container, magic 26ad330d
[*] decrypted 5 blobs into decrypted/"""

ok1 = shot("14-dpapi-unlock.png", "kali @ htb-handler", [
    ("python3 decrypt_roaming.py 'HelloKitty' 2>&1 | head -4", w("u14.txt", unlock_out)),
])
ok2 = shot("15-roaming-blobs.png", "kali @ htb-handler", [
    ("python3 decrypt_roaming.py 'HelloKitty' 2>&1 | tail -6", w("u15.txt", blobs_out)),
])
print("done", ok1, ok2)

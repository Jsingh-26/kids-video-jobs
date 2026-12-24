#!/usr/bin/env python3
"""The age key that keeps public-runner renders private (standard library + the `age` tool).

Renders made on the free public GitHub runners (repo glow-render) are encrypted there with the PUBLIC key
in that repo's render-key.txt, so anyone can see the encrypted files but nobody can watch the film.
Only this private repo can open them: the matching secret key is derived, never stored, from the
repository secret KAGGLE_KEY (HMAC-SHA256 with a fixed label; one-way, so the Kaggle key can't be
recovered from it). No new secret to add. If KAGGLE_KEY is ever replaced, run this with --public and
put the new line in glow-render's render-key.txt (renders still in flight then can't be opened).

  python3 tools/render_key.py --public          prints the public key (safe to publish)
  python3 tools/render_key.py --identity FILE   writes the secret key to FILE (mode 600) for `age -d -i FILE`
"""
import argparse, hashlib, hmac, os, subprocess, sys, tempfile

CHARSET = 'qpzry9x8gf2tvdw0s3jn54khce6mua7l'
LABEL = b'glow-render age key v1'


def _polymod(values):
    gen = [0x3b6a57b2, 0x26508e6d, 0x1ea119fa, 0x3d4233dd, 0x2a1462b3]
    chk = 1
    for v in values:
        b = chk >> 25
        chk = (chk & 0x1ffffff) << 5 ^ v
        for i in range(5):
            chk ^= gen[i] if ((b >> i) & 1) else 0
    return chk


def bech32(hrp, data):
    acc, bits, five = 0, 0, []
    for b in data:
        acc = (acc << 8) | b; bits += 8
        while bits >= 5:
            bits -= 5; five.append((acc >> bits) & 31)
    if bits:
        five.append((acc << (5 - bits)) & 31)
    hv = [ord(c) >> 5 for c in hrp] + [0] + [ord(c) & 31 for c in hrp]
    pm = _polymod(hv + five + [0] * 6) ^ 1
    chk = [(pm >> 5 * (5 - i)) & 31 for i in range(6)]
    return hrp + '1' + ''.join(CHARSET[d] for d in five + chk)


def identity():
    seed = os.environ.get('KAGGLE_KEY', '')
    if len(seed) < 16:
        raise SystemExit('KAGGLE_KEY is not set (it is a repository secret of kids-video-jobs)')
    raw = hmac.new(seed.encode(), LABEL, hashlib.sha256).digest()
    return bech32('age-secret-key-', raw).upper()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--public', action='store_true'); p.add_argument('--identity')
    a = p.parse_args()
    if a.identity:
        fd = os.open(a.identity, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        os.write(fd, (identity() + '\n').encode()); os.close(fd)
    if a.public:
        with tempfile.NamedTemporaryFile('w', delete=True) as f:
            os.chmod(f.name, 0o600); f.write(identity() + '\n'); f.flush()
            print(subprocess.run(['age-keygen', '-y', f.name], capture_output=True, text=True, check=True).stdout.strip())


if __name__ == '__main__':
    sys.exit(main())

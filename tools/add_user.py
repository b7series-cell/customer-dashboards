"""Encrypt one customer's data file for one login.

Usage:  python add_user.py <username> private/<slug>.json
Asks for the password (it is not shown and never saved). Writes
data/<id>.json, where <id> comes from the username, so the file names do
not say which customer they belong to. Run it again to change a password,
then delete the old file if the username changed.

How it protects the data: the password and username make an AES-256-GCM key
(PBKDF2-SHA256, 600,000 rounds, random salt). The page does the same in the
browser and can only read the file with the right username and password.
Needs:  pip install cryptography
"""
import base64, getpass, gzip, hashlib, json, os, pathlib, sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

ROUNDS = 600_000


def user_id(username):
    return hashlib.sha256(("dash-user:" + username.strip().lower()).encode()).hexdigest()[:24]


def encrypt(username, password, plain):
    salt, iv = os.urandom(16), os.urandom(12)
    secret = (username.strip().lower() + "\n" + password).encode()
    key = PBKDF2HMAC(hashes.SHA256(), 32, salt, ROUNDS).derive(secret)
    ct = AESGCM(key).encrypt(iv, gzip.compress(plain, 9, mtime=0), None)
    b64 = lambda b: base64.b64encode(b).decode()
    return {"v": 1, "kdf": "PBKDF2-SHA256", "rounds": ROUNDS, "salt": b64(salt), "iv": b64(iv), "data": b64(ct)}


def main(username, src, password=None):
    password = password or os.environ.get("DASH_PASSWORD") or getpass.getpass(f"Password for {username}: ")
    if not password:
        sys.exit("No password given.")
    plain = pathlib.Path(src).read_bytes()
    json.loads(plain)  # must be valid JSON
    out = pathlib.Path(__file__).resolve().parent.parent / "data" / f"{user_id(username)}.json"
    out.write_text(json.dumps(encrypt(username, password, plain)), encoding="utf-8")
    print("wrote", out)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])

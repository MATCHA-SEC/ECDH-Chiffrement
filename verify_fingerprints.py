
from Crypto.PublicKey import ECC
from Crypto.Hash import SHA256

def fingerprint(filename):
    with open(filename, "rt") as f:
        public_key = ECC.import_key(f.read())

    public_der = public_key.export_key(format="DER")
    return SHA256.new(public_der).hexdigest()

files = [
    "alice/alice_ecdh_public.pem",
    "alice/alice_ecdsa_public.pem",
    "alice/bob_ecdh_public.pem",
    "alice/bob_ecdsa_public.pem",
    "bob/alice_ecdh_public.pem",
    "bob/alice_ecdsa_public.pem",
    "bob/bob_ecdh_public.pem",
    "bob/bob_ecdsa_public.pem"
]

for filename in files:
    print(f"\n{filename}")
    print(fingerprint(filename))

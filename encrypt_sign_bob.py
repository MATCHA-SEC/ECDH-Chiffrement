
from Crypto.PublicKey import ECC
from Crypto.Hash import SHA256
from Crypto.Signature import DSS
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from Crypto.Random import get_random_bytes
import json
import base64

bob_signing_key = ECC.import_key(
    open("bob/bob_ecdsa_private.pem").read()
)

with open("bob/message.txt", "rb") as f:
    message = f.read()

message_hash = SHA256.new(message)

signer = DSS.new(bob_signing_key, 'fips-186-3')
signature = signer.sign(message_hash)

bob_private = ECC.import_key(
    open("bob/bob_ecdh_private.pem").read()
)
alice_public = ECC.import_key(
    open("bob/alice_ecdh_public.pem").read()
)

shared_point = alice_public.pointQ * bob_private.d
raw_secret = int(shared_point.x).to_bytes(32, "big")
aes_key = SHA256.new(raw_secret).digest()[:16]

iv = get_random_bytes(16)

cipher = AES.new(aes_key, AES.MODE_CBC, iv)
ciphertext = cipher.encrypt(pad(message, AES.block_size))

package = {
    "iv": base64.b64encode(iv).decode(),
    "ciphertext": base64.b64encode(ciphertext).decode(),
    "signature": base64.b64encode(signature).decode()
}

with open("bob/secure_package.json", "w") as f:
    json.dump(package, f, indent=4)

print("Bob's message signed and encrypted successfully!")
print("Package: bob/secure_package.json")
print("IV:", iv.hex())
print("Ciphertext:", ciphertext.hex())
print("Signature:", signature.hex())

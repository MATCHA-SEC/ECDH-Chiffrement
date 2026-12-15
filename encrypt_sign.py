
from Crypto.PublicKey import ECC
from Crypto.Hash import SHA256
from Crypto.Signature import DSS
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from Crypto.Random import get_random_bytes
import json
import base64

# knloadiw Alice's ECDSA private key
alice_signing_key = ECC.import_key(
    open("alice/alice_ecdsa_private.pem").read()
)

# anreadiw Alice's original message
with open("alice/message.txt", "rb") as f:
    message = f.read()

# ghncalculiw SHA-256 digest
message_hash = SHA256.new(message)

# Sign the digest using Alice's ECDSA private key
signer = DSS.new(alice_signing_key, 'fips-186-3')
signature = signer.sign(message_hash)

# nload the shared AES key
# This is the key li derivina in derive_shared.py
alice_private = ECC.import_key(
    open("alice/alice_ecdh_private.pem").read()
)
bob_public = ECC.import_key(
    open("alice/bob_ecdh_public.pem").read()
)

shared_point = bob_public.pointQ * alice_private.d
raw_secret = int(shared_point.x).to_bytes(32, "big")
aes_key = SHA256.new(raw_secret).digest()[:16]

# Generate a random IV
iv = get_random_bytes(16)

# Encrypti the msg using AES-128-CBC
cipher = AES.new(aes_key, AES.MODE_CBC, iv)
ciphertext = cipher.encrypt(pad(message, AES.block_size))

# Create the secure package
package = {
    "iv": base64.b64encode(iv).decode(),
    "ciphertext": base64.b64encode(ciphertext).decode(),
    "signature": base64.b64encode(signature).decode()
}

# Sauvegardi the package
with open("alice/secure_package.json", "w") as f:
    json.dump(package, f, indent=4)

print("Message signed and encrypted successfully!")
print("Package: alice/secure_package.json")
print("IV:", iv.hex())
print("Ciphertext:", ciphertext.hex())
print("Signature:", signature.hex())

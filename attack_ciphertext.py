
from Crypto.PublicKey import ECC
from Crypto.Hash import SHA256
from Crypto.Signature import DSS
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
import json
import base64

alice_private = ECC.import_key(
    open("alice/alice_ecdh_private.pem").read()
)
bob_ecdh_public = ECC.import_key(
    open("alice/bob_ecdh_public.pem").read()
)

shared_point = bob_ecdh_public.pointQ * alice_private.d
raw_secret = int(shared_point.x).to_bytes(32, "big")
aes_key = SHA256.new(raw_secret).digest()[:16]

with open("bob/secure_package.json", "r") as f:
    package = json.load(f)

ciphertext = bytearray(
    base64.b64decode(package["ciphertext"])
)

# ATTACK: ghazi nmodifyi 1 byte f the first ciphertext block
ciphertext[0] ^= 1

print("ATTACK: One ciphertext byte modified!")

# Decrypt modified ciphertext
try:
    iv = base64.b64decode(package["iv"])
    cipher = AES.new(aes_key, AES.MODE_CBC, iv)
    message = unpad(
        cipher.decrypt(bytes(ciphertext)),
        AES.block_size
    )

    # Load Bob's authentic ECDSA public key
    bob_signing_public = ECC.import_key(
        open("alice/bob_ecdsa_public.pem").read()
    )

    # Verify the original signature against modified plaintext
    message_hash = SHA256.new(message)
    verifier = DSS.new(bob_signing_public, "fips-186-3")

    try:
        verifier.verify(
            message_hash,
            base64.b64decode(package["signature"])
        )
        print("Signature: VALID")
    except ValueError:
        print("Signature: INVALID")
        print("ATTACK DETECTED! Modified message rejected.")

except ValueError:
    print("Decryption/padding failed!")
    print("ATTACK DETECTED! Package rejected.")

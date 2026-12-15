
from Crypto.PublicKey import ECC
from Crypto.Hash import SHA256
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
from Crypto.Signature import DSS
import json
import base64

# Load Alice's ECDH keys
alice_private = ECC.import_key(
    open("alice/alice_ecdh_private.pem").read()
)

alice_public = ECC.import_key(
    open("alice/alice_ecdh_public.pem").read()
)

# ATTACK: derive a WRONG secret using Alice's own public key
wrong_point = alice_public.pointQ * alice_private.d
wrong_raw_secret = int(wrong_point.x).to_bytes(32, "big")

# Derive the wrong AES-128 key
wrong_aes_key = SHA256.new(wrong_raw_secret).digest()[:16]

print("ATTACK: Using the wrong ECDH-derived AES key!")

# Load Bob's encrypted package
with open("bob/secure_package.json", "r") as f:
    package = json.load(f)

iv = base64.b64decode(package["iv"])
ciphertext = base64.b64decode(package["ciphertext"])

try:
    cipher = AES.new(wrong_aes_key, AES.MODE_CBC, iv)
    message = unpad(
        cipher.decrypt(ciphertext),
        AES.block_size
    )

    print("Decryption completed, checking signature...")

    
    bob_public = ECC.import_key(
        open("alice/bob_ecdsa_public.pem").read()
    )

    verifier = DSS.new(bob_public, "fips-186-3")

    try:
        verifier.verify(
            SHA256.new(message),
            base64.b64decode(package["signature"])
        )
        print("Signature: VALID")
    except ValueError:
        print("Signature: INVALID")
        print("ATTACK DETECTED! Wrong key produced an invalid message.")

except ValueError:
    print("Decryption/padding failed!")
    print("ATTACK DETECTED! Wrong AES key rejected.")


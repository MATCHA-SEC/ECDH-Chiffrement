
from Crypto.PublicKey import ECC
from Crypto.Hash import SHA256
from Crypto.Signature import DSS
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
import json
import base64

#Loadi Bob's ECDH private key and Alice's ECDH public key
bob_private = ECC.import_key(
    open("bob/bob_ecdh_private.pem").read()
)
alice_ecdh_public = ECC.import_key(
    open("bob/alice_ecdh_public.pem").read()
)

# ghadu nreconstructi the shared AES key
shared_point = alice_ecdh_public.pointQ * bob_private.d
raw_secret = int(shared_point.x).to_bytes(32, "big")
aes_key = SHA256.new(raw_secret).digest()[:16]

# nloadi Alice's ECDSA public key
alice_signing_public = ECC.import_key(
    open("bob/alice_ecdsa_public.pem").read()
)

# nreadi the received package
with open("bob/secure_package.json", "r") as f:
    package = json.load(f)

# decodi Base64 values
iv = base64.b64decode(package["iv"])
ciphertext = base64.b64decode(package["ciphertext"])
signature = base64.b64decode(package["signature"])

# deecrypti using AES-128-CBC
cipher = AES.new(aes_key, AES.MODE_CBC, iv)
padded_message = cipher.decrypt(ciphertext)
message = unpad(padded_message, AES.block_size)

# ghadi tcalculi SHA-256 of the decrypted message
message_hash = SHA256.new(message)

# ghazi nverifiw Alice's ECDSA signature
verifier = DSS.new(alice_signing_public, 'fips-186-3')

try:
    verifier.verify(message_hash, signature)

    print("Signature: VALID")
    print("Message:", message.decode())

    # Save only after successful verification
    with open("bob/received_message.txt", "wb") as f:
        f.write(message)

    print("Message successfully received and verified!")

except ValueError:
    print("Signature: INVALID")
    print("Message rejected!")

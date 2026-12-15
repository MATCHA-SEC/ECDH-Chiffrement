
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

bob_signing_public = ECC.import_key(
    open("alice/bob_ecdsa_public.pem").read()
)

with open("bob/secure_package.json", "r") as f:
    package = json.load(f)

iv = base64.b64decode(package["iv"])
ciphertext = base64.b64decode(package["ciphertext"])
signature = base64.b64decode(package["signature"])

cipher = AES.new(aes_key, AES.MODE_CBC, iv)
padded_message = cipher.decrypt(ciphertext)
message = unpad(padded_message, AES.block_size)

message_hash = SHA256.new(message)

verifier = DSS.new(bob_signing_public, 'fips-186-3')

try:
    verifier.verify(message_hash, signature)

    print("Signature: VALID")
    print("Message:", message.decode())

    with open("alice/received_message.txt", "wb") as f:
        f.write(message)

    print("Message successfully received and verified!")

except ValueError:
    print("Signature: INVALID")
    print("Message rejected!")

from Crypto.PublicKey import ECC
from Crypto.Hash import SHA256
from Crypto.Signature import DSS

with open("bob/message.txt", "rb") as f:
    message = f.read()


message_hash = SHA256.new(message)

alice_private = ECC.import_key(
    open("alice/alice_ecdsa_private.pem").read()
)

signer = DSS.new(alice_private, "fips-186-3")
fake_signature = signer.sign(message_hash)

print("ATTACK: Message signed with Alice's private key!")

bob_public = ECC.import_key(
    open("alice/bob_ecdsa_public.pem").read()
)

verifier = DSS.new(bob_public, "fips-186-3")

try:
    verifier.verify(SHA256.new(message), fake_signature)
    print("Signature: VALID")
except ValueError:
    print("Signature: INVALID")
    print("ATTACK DETECTED! Wrong signing key rejected.")

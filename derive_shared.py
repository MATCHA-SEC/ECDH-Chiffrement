
from Crypto.PublicKey import ECC
from Crypto.Hash import SHA256

# awalan Loadi Alice's private key and Bob's public key
alice_private = ECC.import_key(
    open("alice/alice_ecdh_private.pem").read()
)
bob_public = ECC.import_key(
    open("alice/bob_ecdh_public.pem").read()
)

# same for Bob's private key and Alice's public key
bob_private = ECC.import_key(
    open("bob/bob_ecdh_private.pem").read()
)
alice_public = ECC.import_key(
    open("bob/alice_ecdh_public.pem").read()
)

# Alice calcule le shared secret
secret_alice = bob_public.pointQ * alice_private.d

# Same for Bob
secret_bob = alice_public.pointQ * bob_private.d

# Convert the shared point's X coordinate into 32 bytes
raw_alice = int(secret_alice.x).to_bytes(32, "big")
raw_bob = int(secret_bob.x).to_bytes(32, "big")

# Applique SHA-256 et prends les 1ers 16 bytes
key_alice = SHA256.new(raw_alice).digest()[:16]
key_bob = SHA256.new(raw_bob).digest()[:16]

print("Alice's AES key:", key_alice.hex())
print("Bob's AES key:  ", key_bob.hex())

print("\nKeys identical:", key_alice == key_bob)

# Comparer SHA-256 fingerprints of the derived AES keys
print("Alice fingerprint:", SHA256.new(key_alice).hexdigest())
print("Bob fingerprint:  ", SHA256.new(key_bob).hexdigest())

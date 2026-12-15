
from Crypto.PublicKey import ECC
from Crypto.Hash import SHA256
import os

def generate_pair(name, purpose):
    private_key = ECC.generate(curve='P-256')
    public_key = private_key.public_key()

    # hna je sauvegarde la clé privée
    private_key.export_key(format='PEM')
    with open(f"{name}_{purpose}_private.pem", "wt") as f:
        f.write(private_key.export_key(format='PEM'))

    #hna je sauvegarde la clé publique
    with open(f"{name}_{purpose}_public.pem", "wt") as f:
        f.write(public_key.export_key(format='PEM'))

    # Calculer l empreinte dial public key
    public_der = public_key.export_key(format='DER')
    fingerprint = SHA256.new(public_der).hexdigest()

    print(f"{purpose.upper()} fingerprint: {fingerprint}")

os.makedirs("bob", exist_ok=True)
os.chdir("bob")

generate_pair("bob", "ecdh")
generate_pair("bob", "ecdsa")

print("\nBob's keys generated successfully!")

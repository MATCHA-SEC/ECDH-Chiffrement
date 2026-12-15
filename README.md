# Secure File Exchange Using ECC, ECDH, ECDSA and AES-128

## 1. Project Overview

This project implements a secure file exchange system between two participants, Alice and Bob, using Elliptic Curve Cryptography (ECC).

The objective is to demonstrate how two participants can establish a shared secret, derive a symmetric encryption key, exchange encrypted files, and verify their authenticity and integrity.

The implementation combines:

- **ECDH** – Establishes a shared secret between Alice and Bob.
- **ECDSA** – Digitally signs messages to provide authenticity and integrity verification.
- **SHA-256** – Hashes the shared secret and message contents.
- **AES-128-CBC** – Encrypts and decrypts files.
- **PKCS#7 Padding** – Ensures that plaintext length is compatible with AES block size.
- **Base64 and JSON** – Encode and package the encrypted data.

The project uses the **NIST P-256 elliptic curve**.

---

## 2. Project Objectives

The main objectives are to:

1. Generate separate ECDH and ECDSA key pairs for Alice and Bob.
2. Exchange public keys while keeping private keys secret.
3. Verify public key fingerprints before using exchanged keys.
4. Establish an identical shared secret using ECDH.
5. Derive an AES-128 encryption key from the shared secret using SHA-256.
6. Encrypt and digitally sign files.
7. Decrypt received files and verify their signatures.
8. Demonstrate secure bidirectional communication.
9. Simulate attacks and verify that invalid messages are rejected.

---

## 3. Technologies and Requirements

### Programming language
- Python 3.9 or later

### Main library
- PyCryptodome

### Cryptographic algorithms

| Component | Algorithm / Configuration |
|---|---|
| Elliptic curve | NIST P-256 |
| Key exchange | ECDH |
| Digital signature | ECDSA |
| Hash function | SHA-256 |
| Symmetric encryption | AES-128-CBC |
| AES key size | 128 bits (16 bytes) |
| AES block size | 128 bits (16 bytes) |
| Padding | PKCS#7 |
| Data encoding | Base64 |
| Package format | JSON |

---

## 4. Project Structure

```text
mini_projet_ecc/
│
├── alice/
│   ├── alice_ecdh_private.pem
│   ├── alice_ecdh_public.pem
│   ├── alice_ecdsa_private.pem
│   ├── alice_ecdsa_public.pem
│   ├── bob_ecdh_public.pem
│   ├── bob_ecdsa_public.pem
│   ├── message.txt
│   ├── received_message.txt
│   └── secure_package.json
│
├── bob/
│   ├── bob_ecdh_private.pem
│   ├── bob_ecdh_public.pem
│   ├── bob_ecdsa_private.pem
│   ├── bob_ecdsa_public.pem
│   ├── alice_ecdh_public.pem
│   ├── alice_ecdsa_public.pem
│   ├── message.txt
│   ├── received_message.txt
│   └── secure_package.json
│
├── generate_keys.py
├── verify_fingerprints.py
├── derive_shared.py
├── encrypt_sign.py
├── decrypt_verify.py
├── encrypt_sign_bob.py
├── decrypt_verify_alice.py
│
├── attack_ciphertext.py
├── attack_wrong_signature.py
├── attack_wrong_ecdh.py
│
├── screenshots/
├── report/
│
├── README.md
└── requirements.txt
```

**Note:** The structure above describes the expected organization. Some generated files may appear only after executing the corresponding scripts.

---

## 5. Installation

### 5.1. Create a virtual environment

From the project directory, execute:

```bash
python3 -m venv venv
```

### 5.2. Activate the virtual environment

On macOS or Linux:

```bash
source venv/bin/activate
```

On Windows:

```bash
venv\Scripts\activate
```

### 5.3. Install dependencies

Install PyCryptodome:

```bash
pip install pycryptodome
```

Alternatively, install all dependencies using:

```bash
pip install -r requirements.txt
```

The `requirements.txt` file should contain:

```text
pycryptodome
```

---

## 6. Execution Guide

**Important:** Run the commands from the root project directory unless otherwise specified.

### Step 1 – Generate cryptographic keys

```bash
python generate_keys.py
```

This script generates two independent key pairs for each participant:

- ECDH private and public keys.
- ECDSA private and public keys.

All keys use the NIST P-256 elliptic curve.

Private keys must remain confidential and must never be exchanged.

### Step 2 – Exchange public keys

Alice and Bob exchange only their public keys.

Alice receives:
- Bob's ECDH public key.
- Bob's ECDSA public key.

Bob receives:
- Alice's ECDH public key.
- Alice's ECDSA public key.

The public keys are stored in the corresponding participant directories.

### Step 3 – Verify public key fingerprints

```bash
python verify_fingerprints.py
```

This script calculates SHA-256 fingerprints of the public keys.

Alice and Bob compare the fingerprints through a trusted, independent communication channel.

The purpose is to detect public key substitution and reduce the risk of a Man-in-the-Middle (MITM) attack.

### Step 4 – Derive the shared AES key

```bash
python derive_shared.py
```

Alice and Bob independently calculate the same ECDH shared secret.

The shared secret is processed using SHA-256.

The first 16 bytes of the hash are used as the AES-128 key:

```python
aes_key = SHA256(shared_secret).digest()[:16]
```

The participants can compare SHA-256 fingerprints of their derived AES keys to confirm that both obtained the same key, without transmitting the AES key itself.

### Step 5 – Alice encrypts and signs a message

```bash
python encrypt_sign.py
```

Alice performs the following operations:

1. Reads the plaintext file.
2. Calculates its SHA-256 digest.
3. Signs the digest using her ECDSA private key.
4. Generates a fresh random 16-byte IV.
5. Applies PKCS#7 padding.
6. Encrypts the padded message using AES-128-CBC.
7. Packages the ciphertext, IV and digital signature into a JSON file.

The resulting package is stored as:

```text
alice/secure_package.json
```

### Step 6 – Bob decrypts and verifies Alice's message

```bash
python decrypt_verify.py
```

Bob:

1. Loads the received package.
2. Derives the AES key using his ECDH private key and Alice's ECDH public key.
3. Decrypts the ciphertext using AES-128-CBC.
4. Removes PKCS#7 padding.
5. Calculates the SHA-256 digest of the recovered message.
6. Verifies Alice's ECDSA signature using her public ECDSA key.
7. Saves the plaintext only if signature verification succeeds.

The received file is saved as:

```text
bob/received_message.txt
```

### Step 7 – Bob encrypts and signs a message

```bash
python encrypt_sign_bob.py
```

Bob repeats the same encryption and signing process, this time using:

- His ECDSA private key to sign the message.
- The shared AES-128 key to encrypt the message.
- A newly generated random IV.

The resulting package is stored as:

```text
bob/secure_package.json
```

### Step 8 – Alice decrypts and verifies Bob's message

```bash
python decrypt_verify_alice.py
```

Alice:

1. Loads Bob's encrypted package.
2. Derives the shared AES key using her ECDH private key and Bob's ECDH public key.
3. Decrypts the ciphertext.
4. Removes the padding.
5. Calculates the message digest.
6. Verifies Bob's ECDSA signature using his public ECDSA key.
7. Saves the plaintext only if verification succeeds.

The received file is saved as:

```text
alice/received_message.txt
```

---

## 7. Security Attack Simulations

Three attack scenarios are implemented to evaluate the security mechanisms.

### 7.1. Ciphertext Modification Attack

Execute:

```bash
python attack_ciphertext.py
```

The script modifies one byte of the encrypted message.

After decryption, the recovered message no longer matches the original signed content.

ECDSA verification fails, and the modified message is rejected.

**Expected result:**

```text
ATTACK: One ciphertext byte modified!
Signature: INVALID
ATTACK DETECTED! Modified message rejected.
```

### 7.2. Wrong Signature Attack

Execute:

```bash
python attack_wrong_signature.py
```

This scenario simulates a message signed using Alice's ECDSA private key when Bob's signature is expected.

The receiver attempts to verify the signature using Bob's public ECDSA key.

Verification fails because the signature does not correspond to the expected signing identity.

**Expected result:**

```text
ATTACK: Message signed with Alice's private key!
Signature: INVALID
ATTACK DETECTED! Wrong signing key rejected.
```

### 7.3. Wrong ECDH Key Attack

Execute:

```bash
python attack_wrong_ecdh.py
```

This scenario intentionally derives an incorrect AES key by using the wrong ECDH public key.

The resulting key differs from the legitimate shared AES key.

Decryption may fail during PKCS#7 padding removal.

**Expected result:**

```text
ATTACK: Using the wrong ECDH-derived AES key!
Decryption/padding failed!
ATTACK DETECTED! Wrong AES key rejected.
```

**Security note:** Padding failure is not a reliable authentication mechanism. A wrong key can occasionally produce apparently valid padding. Signature verification is still required to authenticate the recovered message.

---

## 8. Security Considerations

### Confidentiality

AES-128-CBC protects the confidentiality of exchanged files when the AES key remains secret.

### Integrity and Authenticity

ECDSA signatures allow the receiver to verify that the message was signed using the expected participant's private key and has not been modified.

### Man-in-the-Middle Protection

Public key fingerprints must be compared through a trusted independent channel before using exchanged public keys.

### IV Management

A new random 16-byte IV must be generated for every encryption operation.

The IV is not secret and is transmitted alongside the ciphertext. Reusing an IV with the same CBC key can reveal relationships between messages, especially when their initial plaintext blocks are identical.

### Private Key Protection

Private ECDH and ECDSA keys must never be transmitted to the other participant.

### AES-CBC Limitation

AES-CBC provides encryption but does not inherently authenticate ciphertext.

This project uses ECDSA signatures for message integrity and authenticity. In production systems, an authenticated encryption mode such as AES-GCM is generally preferable.

---

## 9. Project Limitations

This project demonstrates the cryptographic exchange process using separate Alice and Bob directories on the same development environment.

It simulates two participants but does not implement an actual network communication service.

Public key exchange and fingerprint comparison are performed manually.

The implementation is educational and is not intended to replace a complete production-grade secure communication protocol.

---

## 10. Expected Results

The project should demonstrate:

- Successful generation of ECDH and ECDSA key pairs.
- Successful public key fingerprint verification.
- Identical shared secret derivation by Alice and Bob.
- Identical derived AES-128 keys.
- Successful Alice-to-Bob encrypted file exchange.
- Successful Bob-to-Alice encrypted file exchange.
- Successful ECDSA signature verification.
- Detection of modified ciphertext.
- Rejection of an invalid signature.
- Failure to decrypt correctly with an incorrect ECDH-derived key.

---

## 11. Conclusion

This project demonstrates how asymmetric cryptography and symmetric encryption can work together to secure file exchange.

ECDH establishes a shared secret without transmitting the secret itself. SHA-256 derives a fixed-length encryption key, AES-128-CBC protects file confidentiality, and ECDSA provides signature verification.

The attack simulations demonstrate the importance of verifying public keys, protecting private keys, and checking message authenticity before accepting received data.

Together, these mechanisms illustrate fundamental principles of secure communication using modern cryptographic techniques.

---

## 12. Authors and Academic Information

**Institution:** Faculté des Sciences Aïn Chock - Université Hassan II, Casablanca  
**Module:** Cryptographie et sécurité des données  
**Project:** Secure File Exchange Using ECC, ECDH, ECDSA and AES-128  
**Academic Year:** 2026/2027  
**Student:** HADRIA Souad  
**Supervisor:** AZBEG Kebira

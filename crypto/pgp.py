import gnupg

gpg = gnupg.GPG()

def import_key(public_key: str):
    return gpg.import_keys(public_key)

def decrypt_message(encrypted_text: str):
    decrypted = gpg.decrypt(encrypted_text)
    if decrypted.ok:
        return str(decrypted)
    return None

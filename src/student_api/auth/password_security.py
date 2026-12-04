from pwdlib import PasswordHash
from pwdlib.exceptions import HashVerificationError, UnknownHashError
from pwdlib.hashers import argon2, bcrypt

from student_api.schemas.auth import Verify_Update_Password

password_hash = PasswordHash([argon2.Argon2Hasher(), bcrypt.BcryptHasher()])


def hash_pw(password_string: str) -> str:

    password_hash_value = password_hash.hash(password_string)
    return password_hash_value


def verify_pw(hashed_pw: str, password_string: str) -> bool:
    try:
        verified = password_hash.verify(password_string, hashed_pw)
        return verified
    except (UnknownHashError, HashVerificationError):
        return False


def verify_update_pw(password_string: str, hashed_pw: str) -> Verify_Update_Password:

    verified, new_hash = password_hash.verify_and_update(password_string, hashed_pw)
    if verified is False:
        raise HashVerificationError
    if new_hash is None:
        return Verify_Update_Password(verified=verified, new_hash=None)
    return Verify_Update_Password(verified=verified, new_hash=new_hash)

import pytest
from pwdlib import PasswordHash
from pwdlib.exceptions import HashVerificationError
from pwdlib.hashers.bcrypt import BcryptHasher

from student_api.auth.password_security import hash_pw, verify_pw, verify_update_pw


def test_different_hash_same_password():
    test_string = "SampelTestPassword"
    hash_a = hash_pw(test_string)
    hash_b = hash_pw(test_string)

    assert hash_b != hash_a


def test_verification_works():
    test_string = "SampelTestPassword"
    hashed = hash_pw(test_string)
    verified = verify_pw(hashed, test_string)
    assert verified is True


def test_wrong_password_fails():
    test_string = "SampelTestPassword"
    hashed = hash_pw(test_string)
    verified = verify_pw(hashed, "Wrong_PW")
    assert verified is False


def test_incorrect_hash_returns_false():

    test_string = "SampelTestPassword"
    malformed_hash = "this-is-not-a-valid-password-hash"
    assert verify_pw(malformed_hash, test_string) is False


def test_verify_update():
    old_hasher = PasswordHash(
        [
            BcryptHasher(4),
        ]
    )

    test_string = "SampelTestPassword"
    old_hash = old_hasher.hash(test_string)
    verification_object = verify_update_pw(test_string, old_hash)

    assert verification_object.verified is True
    assert verification_object.new_hash is not None
    assert verification_object.new_hash.startswith("$argon2")

    # 1. Access attributes on the returned Pydantic model instead of unpacking
    reverified_object = verify_update_pw(test_string, verification_object.new_hash)

    assert reverified_object.verified is True
    assert reverified_object.new_hash is None

    # 2. Expect HashVerificationError instead of a return object
    with pytest.raises(HashVerificationError):
        verify_update_pw("wrongpassword", verification_object.new_hash)

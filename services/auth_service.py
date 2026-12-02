from hashlib import sha256
from secrets import token_urlsafe
from pwdlib import PasswordHash
from pwdlib.exceptions import HashVerificationError, UnknownHashError
from database.connection import _get_connection, insert_query, read_query, update_query


EXPIRE_MINUTES = 30

password_hasher = PasswordHash.recommended()

def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return password_hasher.verify(password, password_hash)
    except (HashVerificationError, UnknownHashError):
        return False


def create_token(user_id: int, old_token: str | None = None) -> str | None:
    token = token_urlsafe(32)
    token_hash = sha256(token.encode()).hexdigest()

    with _get_connection() as conn:
        user = read_query('''SELECT user_id FROM users WHERE user_id = ? AND is_blocked = FALSE FOR UPDATE;''',
                          (user_id, ),
                          connection=conn)

        if not user:
            return None

        update_query('''DELETE FROM user_sessions WHERE user_id = ? AND expires_at <= UTC_TIMESTAMP();''',
                     (user_id,),
                     connection=conn)

        if old_token:
            old_token_hash = sha256(old_token.encode()).hexdigest()
            update_query('DELETE FROM user_sessions WHERE token_hash = ?;', (old_token_hash,), connection=conn)

        insert_query('''INSERT INTO user_sessions (token_hash, user_id, expires_at) VALUES (?, ?, DATE_ADD(UTC_TIMESTAMP(), INTERVAL ? MINUTE));''',
                     (token_hash, user_id, EXPIRE_MINUTES),
                     connection=conn)
        conn.commit()

    return token


def get_user_id_from_token(token: str) -> int | None:
    token_hash = sha256(token.encode()).hexdigest()
    result = read_query('''SELECT user_id FROM user_sessions WHERE token_hash = ? AND expires_at > UTC_TIMESTAMP()''',
                        (token_hash,)
                        )

    if not result:
        return None

    return result[0][0]


def delete_token(token: str) -> None:
    token_hash = sha256(token.encode()).hexdigest()
    update_query('DELETE FROM user_sessions WHERE token_hash = ?;', (token_hash,))

from mariadb import IntegrityError
from database.connection import _get_connection, insert_query, read_query
from models.user import LoginData, User, UserCreate, UserProfile
from services.auth_service import hash_password, verify_password


def get_user_by_id(user_id: int) -> User | None:
    result = read_query('''SELECT u.user_id, u.first_name, u.last_name, u.email, u.username,
               u.password_hash, u.role_id, u.warehouse_id, u.is_blocked,
               u.created_at, r.role_name
        FROM users u
        JOIN roles r ON u.role_id = r.role_id
        WHERE u.user_id = ?;''',
                        (user_id,)
                        )

    if not result:
        return None

    return User.from_query_result(*result[0])


def get_user_by_username(username: str) -> User | None:
    result = read_query('''SELECT u.user_id, u.first_name, u.last_name, u.email, u.username,
               u.password_hash, u.role_id, u.warehouse_id, u.is_blocked,
               u.created_at, r.role_name
        FROM users u
        JOIN roles r ON u.role_id = r.role_id
        WHERE u.username = ?;''',
                        (username,)
                        )

    if not result:
        return None

    return User.from_query_result(*result[0])


def register(new_user: UserCreate) -> int | None:
    password_hash = hash_password(new_user.password)

    try:
        user_id = insert_query('''INSERT INTO users (first_name, last_name, email, username, password_hash, role_id)
                                  VALUES (?, ?, ?, ?, ?, (SELECT role_id FROM roles WHERE role_name = 'user'));''',
                               (new_user.first_name, new_user.last_name, new_user.email, new_user.username, password_hash)
                               )
    except IntegrityError as error:
        if error.errno == 1062:
            return None
        raise

    return user_id


def login(data: LoginData) -> User | None:
    user = get_user_by_username(data.username)

    if user is None or user.is_blocked:
        return None

    if not verify_password(data.password, user.password_hash):
        return None

    return user


def admin_set_blocked(current_user: User, user_id: int, is_blocked: bool) -> tuple[bool, str | None]:
    if not current_user.is_admin():
        return False, 'Admin access required'

    with _get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''SELECT r.role_name
            FROM users u
            JOIN roles r ON u.role_id = r.role_id
            WHERE u.user_id = ?
            FOR UPDATE;''',
                       (user_id,)
                       )
        result = cursor.fetchone()

        if result is None:
            return False, 'User not found'

        if result[0] != 'user':
            return False, 'Only regular users can be activated or deactivated'

        cursor.execute('UPDATE users SET is_blocked = ? WHERE user_id = ?;', (is_blocked, user_id))

        if is_blocked:
            cursor.execute('DELETE FROM user_sessions WHERE user_id = ?;', (user_id,))

        conn.commit()

    return True, None


def admin_search_users(current_user: User, search: str, limit: int, offset: int) -> list[UserProfile] | None:
    if not current_user.is_admin():
        return None

    searching_data = f'%{search}%'
    results = read_query('''SELECT u.user_id, u.username, r.role_name, u.is_blocked
        FROM users u
        JOIN roles r ON u.role_id = r.role_id
        WHERE r.role_name = 'user' AND u.username LIKE ?
        ORDER BY u.user_id
        LIMIT ? OFFSET ?;''',
                         (searching_data, limit, offset)
                         )

    users = []
    for user_id, username, role_name, is_blocked in results:
        user = UserProfile(
            user_id=user_id,
            username=username,
            role_name=role_name,
            is_blocked=is_blocked
        )
        users.append(user)

    return users
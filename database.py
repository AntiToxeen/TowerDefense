import s_taper
from s_taper.consts import *

scheme = {
    "id": INT + KEY,
    "hp": INT,
    "dmg": INT
}

users = s_taper.Taper("users", "db_TD.db").create_table(scheme)


def read_user(user_id: int):
    return users.read("id", user_id)


def write_user(user_list: list):
    return users.write(user_list)


def check_user(user_id: int):
    user = read_user(user_id)
    if user:
        return True
    else:
        return False


def delete_user(user_id: int):
    users.delete_row("id", user_id)

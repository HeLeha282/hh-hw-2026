import pytest
import re

from app.switchboard import Switchboard
from app.users import ForeignUser, LocalUser


def test_register_call_creates_local_and_foreign_users() -> None:
    switchboard = Switchboard()

    active_call = switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,John Smith,+15551234567"
    )

    assert isinstance(active_call.caller, LocalUser)
    assert isinstance(active_call.receiver, ForeignUser)
    assert active_call.caller.id == 1
    assert active_call.receiver.id == 2


def test_register_call_counts_active_calls() -> None:
    switchboard = Switchboard()

    switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,Petr Petrov,+78880000000"
    )
    switchboard.register_call(
        "3,John Smith,+15551234567,4,Jane Doe,+33123456789"
    )

    assert switchboard.get_active_calls_count() == 2


def test_register_call_counts_calls_between_local_and_foreign_users() -> None:
    switchboard = Switchboard()

    switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,John Smith,+15551234567"
    )
    switchboard.register_call(
        "3,Petr Petrov,+78880000000,4,Maria Petrova,+79991112233"
    )
    switchboard.register_call(
        "5,Jane Doe,+33123456789,6,Alex Doe,+442012345678"
    )

    assert switchboard.get_active_calls_count() == 3
    assert switchboard.get_cross_border_calls_count() == 1

def test_with_incorrect_len_phone_number() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match="Некорректный номер телефона. Длина номера телефона должна быть от 8 до 15"):
        switchboard.register_call(
            "1,Ivan Ivanov,+79922222222222290000000,2,John Smith,+15551234567"
        )
    with pytest.raises(ValueError, match="Некорректный номер телефона. Длина номера телефона должна быть от 8 до 15"):
        switchboard.register_call(
            "1,Ivan Ivanov,+7,2,John Smith,+15551234567"
        )


def test_register_call_with_incorrect_id() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match="Id должен быть больше нуля"):
        switchboard.register_call(
            "-13,Ivan Ivanov,+799222222,2,John Smith,+15551234567"
        )
    with pytest.raises(ValueError, match="Id должен быть больше нуля"):
        switchboard.register_call(
            "0,Ivan Ivanov,+799222222,2,John Smith,+15551234567"
        )

#
def test_register_call_with_incorrect_input_data() -> None:
    switchboard = Switchboard()
    with pytest.raises(ValueError, match=re.escape(
            'Неверный формат входных данных. Входные данные должны быть в следующем формате: '
            '"caller_id,caller_name,caller_phone,receiver_id,receiver_name,receiver_phone"'
            ', а вы передали их в виде "1,Ivan Ivanov,2,John Smith,+15551234567"')):
        switchboard.register_call(
            "1,Ivan Ivanov,2,John Smith,+15551234567"
        )

    with pytest.raises(ValueError, match=re.escape(
            'Неверный формат входных данных. Входные данные должны быть в следующем формате: '
            '"caller_id,caller_name,caller_phone,receiver_id,receiver_name,receiver_phone"'
            ', а вы передали их в виде ",Ivan Ivanov,+799222222,2,John Smith,+15551234567"')):
        switchboard.register_call(
            ",Ivan Ivanov,+799222222,2,John Smith,+15551234567"
        )

    with pytest.raises(ValueError, match=re.escape(
            'Неверный формат входных данных. Входные данные должны быть в следующем формате: '
            '"caller_id,caller_name,caller_phone,receiver_id,receiver_name,receiver_phone"'
            ', а вы передали их в виде "g,Ivan Ivanov,2,John Smith,+15551234567"')):
        switchboard.register_call(
            "g,Ivan Ivanov,2,John Smith,+15551234567"
        )


def test_register_call_with_empty_input_data() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match=re.escape(
            'Неверный формат входных данных. Входные данные должны быть в следующем формате: '
            '"caller_id,caller_name,caller_phone,receiver_id,receiver_name,receiver_phone"'
            ', а вы передали их в виде ""')):
        switchboard.register_call(
            ""
        )


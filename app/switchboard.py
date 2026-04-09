from __future__ import annotations

from dataclasses import dataclass

from app.users import LocalUser, ForeignUser
from app.users import User


LOCAL_PHONE_PREFIX = "+7"


@dataclass(slots=True)
class ActiveCall:
    caller: User
    receiver: User

    @property
    def is_cross_border(self) -> bool:
        return type(self.caller) is not type(self.receiver)


class Switchboard:
    MIN_PHONE_NUMBER_LENGTH = 9
    MAX_PHONE_NUMBER_LENGTH = 16

    def __init__(self) -> None:
        self._active_calls: list[ActiveCall] = []
        self.cross_border_calls_count = 0

    @staticmethod
    def is_valid_phone_number(raw_phone_number: str) -> bool:
        if not raw_phone_number or not raw_phone_number.startswith('+'):
            return False

        length = len(raw_phone_number)
        if not (Switchboard.MIN_PHONE_NUMBER_LENGTH <= length <= Switchboard.MAX_PHONE_NUMBER_LENGTH):
            return False

        if not raw_phone_number[1:].isdigit():
            return False

        return True

    @staticmethod
    def _parse_raw_call_to_users(raw_call) -> tuple[User, User]:
        input_data = raw_call.split(',')
        try:
            caller_id = int(input_data[0])
            receiver_id = int(input_data[3])

            if caller_id <= 0 or receiver_id <= 0:
                exc = ValueError("Id должен быть больше нуля")
                exc._is_my_error = True
                raise exc

            caller_number = input_data[2]
            receiver_number = input_data[5]

            if not(Switchboard.is_valid_phone_number(caller_number) and Switchboard.is_valid_phone_number(receiver_number)):
                exc = ValueError("Некорректный номер телефона. Длина номера телефона должна быть от 8 до 15")
                exc._is_my_error = True
                raise exc

            # Предполагаю, что у пользователей может не быть имени, поэтому эту проверку не делаю
            caller_user = LocalUser(int(input_data[0]), input_data[1].strip(), caller_number) \
                if caller_number[:2] == LOCAL_PHONE_PREFIX \
                else ForeignUser(int(input_data[0]), input_data[1].strip(), caller_number)

            receiver_user = LocalUser(int(input_data[3]), input_data[4].strip(), receiver_number) \
                if receiver_number[:2] == LOCAL_PHONE_PREFIX \
                else ForeignUser(int(input_data[3]), input_data[4].strip(), receiver_number)

        except Exception as e:
            if getattr(e, "_is_my_error", False):#если я кинул это исключение, то оно уже хорошо отформатировано
                raise e
            # если это не кинутое мной исключение, то форматируем его сообщение в удобный формат
            raise ValueError('Неверный формат входных данных. Входные данные должны быть в следующем формате: '
                             '"caller_id,caller_name,caller_phone,receiver_id,receiver_name,receiver_phone", '
                             f'а вы передали их в виде "{raw_call}"')

        return caller_user, receiver_user

    def register_call(self, raw_call: str) -> ActiveCall:
        caller_user, receiver_user = Switchboard._parse_raw_call_to_users(raw_call)

        active_call = ActiveCall(caller_user, receiver_user)

        if active_call.is_cross_border:
            self.cross_border_calls_count += 1

        self._active_calls.append(active_call)

        return active_call

    def get_active_calls_count(self) -> int:
        return len(self._active_calls)

    def get_cross_border_calls_count(self) -> int:
        return self.cross_border_calls_count

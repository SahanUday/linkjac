import os;
import re;
import time;
import from common.contract { Host, Secret }
import from token_header.words { token_words }
import from token_header.api_mark { marked_for_api }
import from auth.contract {
    Auth,
    AuthHost,
    AuthSettings,
    Session,
    SignIn,
    SignInField,
    SignInAction,
    DeviceSignIn,
    Rejected,
}

obj LinkAuth(Auth, AuthSettings) {
    has path: str = "",
        rounds: int = 600000,
        superuser_name: Secret = Secret(variable="LD_SUPERUSER_NAME"),
        superuser_password: Secret = Secret(variable="LD_SUPERUSER_PASSWORD");

    has ledger: Ledger | None postinit;

    def postinit;

    def open(host: dyn AuthHost);

    def caller(headers: dict[str, str]) -> str | None;

    def asks(headers: dict[str, str]) -> SignIn;

    def answer(action: str, given: dict[str, str], client: str) -> Session;

    def leave(headers: dict[str, str]);

    def device(client: str) -> DeviceSignIn;

    def device_answer(headers: dict[str, str], code: str, allow: bool);

    def device_session(secret: str) -> Session | None;

    def checked(user: str) -> bool;

    def mails -> bool;

    def mail_check(headers: dict[str, str], address: str);

    def check(token: str, client: str);

    def forgot(name: str, client: str);

    def reset(token: str, password: str, client: str) -> Session;
    def checked_user(username: str, password: str) -> User;
    def add_user(given: dict[str, str]) -> Session;
    def create_token(given: dict[str, str]) -> Session;
    def delete_token(given: dict[str, str]) -> Session;
}

def credential(headers: dict[str, str]) -> str;
def is_username(username: str) -> bool;

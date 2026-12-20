import json
import secrets
from urllib.request import Request, urlopen

BASE_URL = "http://127.0.0.1:10000"


def post_json(path, data):
    request = Request(
        BASE_URL + path,
        data=json.dumps(data).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urlopen(request, timeout=10) as response:
        return json.load(response)


credentials = {
    "email": f"dast-{secrets.token_hex(8)}@example.com",
    "password": secrets.token_urlsafe(24),
}

post_json("/auth/register", credentials)
login = post_json("/auth/login", credentials)

print(login["access_token"])
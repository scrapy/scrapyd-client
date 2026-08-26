import netrc

import pytest
from requests.auth import HTTPBasicAuth

from scrapyd_client.utils import get_auth, get_verify

try:
    netrc.netrc()
    exists = True
except FileNotFoundError:
    exists = False


@pytest.mark.skipif(exists, reason="a .netrc file exists")
@pytest.mark.parametrize(
    ("url", "username", "password", "expected"),
    [
        ("http://localhost:6800", None, None, None),
        (
            "http://localhost:6800",
            "user",
            "pass",
            HTTPBasicAuth("user", "pass"),
        ),
    ],
)
def test_get_auth(url, username, password, expected):
    assert get_auth(url, username, password) == expected


def test_get_auth_netrc(mocker):
    n = mocker.patch("scrapyd_client.utils.netrc")  # mock netrc
    n.netrc.return_value.authenticators.return_value = ("user", "", "pass")
    assert get_auth("http://localhost:6800", None, None) == HTTPBasicAuth("user", "pass")


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (None, True),
        (True, True),
        (False, False),
        ("true", True),
        ("True", True),
        ("1", True),
        ("yes", True),
        ("on", True),
        ("false", False),
        ("False", False),
        ("0", False),
        ("no", False),
        ("off", False),
        ("  false  ", False),
    ],
)
def test_get_verify(value, expected):
    assert get_verify(value) is expected


def test_get_verify_invalid():
    with pytest.raises(ValueError, match="Not a boolean: nonsense"):
        get_verify("nonsense")

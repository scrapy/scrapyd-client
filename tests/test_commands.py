import json

import pytest


@pytest.mark.parametrize(
    ("args", "endpoint", "params", "response"),
    [
        (["daemonstatus"], "daemonstatus", {}, {"running": 2}),
        (["jobs", "-p", "foo"], "listjobs", {"project": "foo"}, {"pending": [{"id": "42"}]}),
        (["versions", "-p", "foo"], "listversions", {"project": "foo"}, {"versions": ["1", "2"]}),
        (["versions", "-p", "foo"], "listversions", {"project": "foo"}, {"versions": []}),
    ],
)
def test_read_commands(mocker, script_runner, conf_default_target, args, endpoint, params, response):
    get = mocker.patch("scrapyd_client.pyclient.requests.get", autospec=True)
    get.return_value.json.return_value = {"status": "ok", **response}
    result = script_runner.run(["scrapyd-client", *args])

    assert result.success, result.stderr
    get.assert_called_once()
    assert get.call_args.args[0].endswith(f"/{endpoint}.json")
    assert get.call_args.kwargs["params"] == params
    if endpoint == "listversions":
        assert result.stdout.splitlines() == response["versions"]
    else:
        assert json.loads(result.stdout) == get.return_value.json.return_value


@pytest.mark.parametrize(
    ("command", "args", "data"),
    [
        ("cancel", ["42"], {"job": "42"}),
        ("delversion", ["1"], {"version": "1"}),
        ("delproject", [], {}),
    ],
)
def test_write_commands(mocker, script_runner, conf_named_targets, command, args, data):
    post = mocker.patch("scrapyd_client.pyclient.requests.post", autospec=True)
    post.return_value.json.return_value = {"status": "ok", "node_name": "node"}
    result = script_runner.run(["scrapyd-client", command, "-t", "target2", "-p", "foo", *args])

    assert result.success, result.stderr
    post.assert_called_once()
    assert post.call_args.args[0].startswith("http://localhost:6802/")
    assert post.call_args.args[0].endswith(f"/{command}.json")
    assert post.call_args.kwargs["data"] == {"project": "foo", **data}
    assert json.loads(result.stdout) == post.return_value.json.return_value


def test_delproject_requires_project(mocker, script_runner, conf_default_target):
    post = mocker.patch("scrapyd_client.pyclient.requests.post", autospec=True)
    result = script_runner.run(["scrapyd-client", "delproject"])

    assert not result.success
    assert "--project" in result.stderr
    post.assert_not_called()

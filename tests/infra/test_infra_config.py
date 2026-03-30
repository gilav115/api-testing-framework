from api_testing_framework import AuthConfig, ClientConfig, RequestDefaults


def test_infra_config_merges_defaults_for_headers_query_params_and_cookies() -> None:
    config = ClientConfig(
        base_url="https://api.example.test",
        defaults=RequestDefaults(
            headers={"x-suite": "smoke"},
            query_params={"locale": "en"},
            cookies={"region": "eu"},
        ),
        auth=AuthConfig.bearer("demo-token"),
    )

    assert config.merged_headers({"x-suite": "acceptance"}) == {
        "x-suite": "acceptance",
        "Authorization": "Bearer demo-token",
    }
    assert config.merged_query_params({"page": 2}) == {"locale": "en", "page": 2}
    assert config.merged_cookies({"session": "abc"}) == {"region": "eu", "session": "abc"}

"""A page is read as UTF-8 when its header names no charset."""
import io

import pytest
import requests
from urllib3 import HTTPResponse

from pytidal.harvest._page import get_page


@pytest.mark.parametrize("content_type, encoding", [
    ("text/html", "utf-8"), ("text/html; charset=ISO-8859-1", "latin-1")])
def test_the_charset_of_a_page(monkeypatch, content_type, encoding):
    def send(self, request, **kwargs):
        raw = HTTPResponse(body=io.BytesIO("Beyoncé".encode(encoding)), status=200,
                           headers={"content-type": content_type}, preload_content=False)
        return self.build_response(request, raw)

    monkeypatch.setattr(requests.adapters.HTTPAdapter, "send", send)
    assert get_page(requests.Session(), "https://tidal.example/album/1") == "Beyoncé"

import os
import unittest
from unittest.mock import patch

import requests
from streamlit.testing.v1 import AppTest

from fetch_data import main
from steam_api import SteamError, steam_response


class SteamTests(unittest.TestCase):
    @patch("steam_api.requests.get")
    def test_request_failure_hides_query_string(self, get):
        get.side_effect = requests.Timeout("url?key=private-value")
        with self.assertRaises(SteamError) as error:
            steam_response("https://example.invalid", {})
        self.assertNotIn("private-value", str(error.exception))

    @patch.dict(os.environ, STEAM_API_KEY="")
    @patch("steam_api.requests.get")
    def test_cli_requires_key(self, get):
        with self.assertRaisesRegex(SystemExit, "STEAM_API_KEY"):
            main()
        get.assert_not_called()

    @patch.dict(os.environ, STEAM_API_KEY="dummy")
    @patch("steam_api.requests.get")
    def test_private_library(self, get):
        get.return_value.json.return_value = {"response": {}}
        app = AppTest.from_file("app.py").run(timeout=15)
        app.text_input[0].set_value("76561198000000001")
        app.button[0].click().run(timeout=15)
        self.assertFalse(app.exception)
        self.assertIn("私密", app.warning[0].value)

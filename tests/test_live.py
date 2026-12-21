import sys
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ftgateway import ProjectError, build_led_blink, build_motor_run
from ftgateway.live import target
from ftgateway.cli import build_parser


class LiveTests(unittest.TestCase):
    def test_single_statement_chain(self):
        for factory, count in [(build_motor_run, 2), (build_led_blink, 4)]:
            root = ET.fromstring(factory("Test").get_text("/Test.blockly"))
            ids = [x.get("id") for x in root.iter() if x.get("id")]
            self.assertEqual(len(ids), len(set(ids)))
            body = root.find(".//{*}statement[@name='DO']")
            self.assertEqual(len(body), 1)
            block = body[0]
            for name in ["motor_set_speed", "util_wait_for"] * (count // 2):
                self.assertEqual(block.get("type"), name)
                block = block.find("{*}next/{*}block")
            self.assertIsNone(block)

    def test_only_one_local_target(self):
        url = "ws://127.0.0.1:9334/devtools/page/abc"
        page = dict(type="page", title="ROBO Pro Coding",
                    url="file:///app.asar/client/www/ide", webSocketDebuggerUrl=url)
        self.assertEqual(target([page], 9334), url)
        for pages in [[], [page, page], [dict(page, url="https://example.org")],
                      [dict(page, webSocketDebuggerUrl="ws://example.org")]]:
            with self.assertRaises(ProjectError):
                target(pages, 9334)

    def test_mcp_defaults_read_only(self):
        self.assertFalse(build_parser().parse_args(["mcp"]).allow_edit)

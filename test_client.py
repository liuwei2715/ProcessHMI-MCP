import json
import unittest
import client as c


class AdapterTests(unittest.TestCase):
    def advertised(self, tools):
        adapter = c.Adapter()
        adapter.request(b'{"method":"tools/list","id":1}')
        reply = json.dumps(dict(id=1, result=dict(tools=tools))).encode()
        return {t["name"] for t in json.loads(adapter.response(reply))["result"]["tools"]}

    def test_read_only(self):
        self.assertEqual(self.advertised([dict(name="hmi_read")]), {"hmi_read"})

    def test_capabilities(self):
        write = dict(name="hmi_write")
        expected = {"hmi_write", c.LAYOUT, c.WIDGET}
        self.assertEqual(self.advertised([write]), expected)
        write["inputSchema"] = {"properties": {"containedTypeValue": {}}}
        self.assertEqual(self.advertised([write]), expected | {c.CREATE})

    def test_models(self):
        self.assertEqual(len(c.MODELS), 17)
        from pathlib import Path
        patch = Path(__file__).with_name("dynamic-widget.patch").read_text(encoding="utf-8")
        for model in c.MODELS:
            self.assertIn(f'"{model}"', patch)
            args = dict(hmiName="HMI", screenName="Demo", itemName="Part",
                        widgetType=model, left=0, top=0, width=80, height=80)
            result = c.create_widget(args)
            self.assertEqual(result["name"], "hmi_write")
            self.assertIs(result["arguments"]["dryRun"], True)
            self.assertEqual(result["arguments"]["operations"][0]["containedTypeValue"], model)
            for invalid in [dict(width=0), dict(widgetType="unknown"), dict(dryRun="false")]:
                with self.assertRaises(ValueError):
                    c.create_widget({**args, **invalid})


if __name__ == "__main__":
    unittest.main()

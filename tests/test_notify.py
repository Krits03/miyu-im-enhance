#!/usr/bin/env python3
"""miyu-im-enhance 的本地单元测试（只用标准库）。"""
import importlib.machinery
import importlib.util
import os
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(ROOT, "miyu-im-enhance", "bin", "miyu-im-enhance")
loader = importlib.machinery.SourceFileLoader("miyu_im_enhance", BIN)
spec = importlib.util.spec_from_loader("miyu_im_enhance", loader)
mod = importlib.util.module_from_spec(spec)
loader.exec_module(mod)


def notice(**kwargs):
    base = {"post_type": "notice", "self_id": 100, "group_id": 555, "time": 1}
    base.update(kwargs)
    return base


class ClassifyNoticeTest(unittest.TestCase):
    def test_all_supported_events(self):
        cases = [
            (dict(notice_type="group_increase", sub_type="approve", user_id=7), "join", "进群"),
            (dict(notice_type="group_decrease", sub_type="leave", user_id=7), "leave", "退群"),
            (dict(notice_type="group_decrease", sub_type="kick", user_id=7, operator_id=8), "kick", "被移出了群聊"),
            (dict(notice_type="group_ban", sub_type="ban", user_id=7, operator_id=8, duration=600), "ban", "禁言"),
            (dict(notice_type="group_ban", sub_type="lift_ban", user_id=7, operator_id=8), "unban", "解除禁言"),
            (dict(notice_type="group_ban", sub_type="ban", user_id=7, operator_id=8, duration=0), "unban", "解除禁言"),
            (dict(notice_type="group_recall", user_id=7, operator_id=8, message_id=4242), "recall", "撤回消息"),
            (dict(notice_type="group_admin", sub_type="set", user_id=7, operator_id=8), "admin", "被设为管理员"),
            (dict(notice_type="group_admin", sub_type="unset", user_id=7, operator_id=8), "admin", "被取消管理员"),
            (dict(notice_type="group_card", user_id=7, card_new="新名片"), "card", "群名片变更"),
            (dict(notice_type="notify", sub_type="poke", user_id=7, target_id=8), "poke", "拍一拍"),
            (dict(notice_type="group_essence", sub_type="add", user_id=7, operator_id=8, message_id=42), "essence", "设为精华消息"),
            (dict(notice_type="essence", sub_type="delete", user_id=7, operator_id=8, message_id=42), "essence", "取消精华消息"),
        ]
        for extra, key, kind in cases:
            with self.subTest(key=key, kind=kind):
                info = mod.classify_notice(notice(**extra), 100)
                self.assertIsNotNone(info)
                self.assertEqual(info["key"], key)
                self.assertEqual(info["kind"], kind)
                self.assertIn(key, mod.EVENTS)

    def test_fields(self):
        info = mod.classify_notice(
            notice(notice_type="group_ban", sub_type="ban", user_id=7, operator_id=8, duration=600), 100)
        self.assertEqual(info["user"], "7")
        self.assertEqual(info["operator"], "8")
        self.assertEqual(info["duration"], 600)

        info = mod.classify_notice(
            notice(notice_type="group_card", user_id=7, card_new="新\n名片"), 100)
        self.assertEqual(info["card"], "新 名片")

        info = mod.classify_notice(
            notice(notice_type="notify", sub_type="poke", user_id=7, target_id=100), 100)
        self.assertEqual(info["target"], "100")

        info = mod.classify_notice(
            notice(notice_type="group_recall", user_id=7, operator_id=8, message_id=4242), 100)
        self.assertEqual(info["user"], "8")
        self.assertEqual(info["operator"], "8")
        self.assertEqual(info["message"], "4242")

    def test_ignored_events(self):
        ignored = [
            dict(notice_type="group_ban", sub_type="ban", user_id=0, operator_id=8, duration=600),  # 全员禁言
            dict(notice_type="group_ban", sub_type="ban", user_id=100, operator_id=8, duration=600),  # 机器人自己
            dict(notice_type="group_increase", sub_type="approve", user_id=100),  # 机器人自己进群
            dict(notice_type="group_decrease", sub_type="kick_me", user_id=100),
            dict(notice_type="friend_add", user_id=7),
            dict(notice_type="group_msg_emotional_state", user_id=7),
            dict(post_type="request", request_type="friend", user_id=7),
        ]
        for extra in ignored:
            with self.subTest(extra=extra):
                self.assertIsNone(mod.classify_notice(notice(**extra), 100))
        self.assertIsNone(mod.classify_notice({"post_type": "notice", "notice_type": "group_increase", "user_id": 7}, 100))
        self.assertIsNone(mod.classify_notice({"post_type": "message", "notice_type": "group_increase", "group_id": 555, "user_id": 7}, 100))


class ConfigTest(unittest.TestCase):
    def setUp(self):
        mod.config.clear()

    def test_enabled_events(self):
        self.assertEqual(mod.enabled_events(), set())
        mod.config["miyu-im-enhance.events"] = ["join", "ban", "typo"]
        self.assertEqual(mod.enabled_events(), {"join", "ban"})
        mod.config["miyu-im-enhance.events"] = "leave, kick"
        self.assertEqual(mod.enabled_events(), {"leave", "kick"})
        mod.config["miyu-im-enhance.events"] = 123
        self.assertEqual(mod.enabled_events(), set())

    def test_render(self):
        text = mod.render("{kind}: {name}({user}) by {operator} {duration} {card} {target} {message} {group}", {
            "kind": "禁言", "name": "小明", "user": "7", "operator": "管理员(8)",
            "duration": 600, "card": "（无）", "target": "（无）", "message": "（无）", "group": "555",
        })
        self.assertEqual(text, "禁言: 小明(7) by 管理员(8) 600 （无） （无） （无） 555")


class NotifyTest(unittest.TestCase):
    names = {"7": "小明", "8": "管理员"}

    def setUp(self):
        mod.config.clear()

    def fake_action(self, action_map):
        def call_action(bot, platform, action, params):
            if action == "get_stranger_info":
                return ({"status": "ok", "data": {"nickname": self.names.get(str(params["user_id"]), "路人")}}, None)
            return action_map.get(action, ({"status": "ok"}, None))
        return call_action

    def run_notify(self, event, action_map):
        sent = []
        real = self.fake_action(action_map)
        def wrapped(bot, platform, action, params):
            if action == "send_group_msg":
                sent.append(params)
            return real(bot, platform, action, params)
        with mock.patch.object(mod, "chat_action", side_effect=wrapped):
            with mock.patch.object(mod, "log"):
                mod.notify({"platform": "qq", "bot": 100, "event": event})
        return sent

    def base_actions(self, members=None):
        return {
            "get_group_member_list": ({"status": "ok", "data": members or [
                {"user_id": 100, "role": "owner"},
                {"user_id": 101, "role": "admin"},
            ]}, None),
            "get_group_admin_settings": ({"status": "ok", "data": {"group_question": "暗号"}}, None),
        }

    def test_join_request_default(self):
        sent = self.run_notify({
            "post_type": "request", "request_type": "group", "sub_type": "add",
            "group_id": 555, "user_id": 7, "comment": "我是小明",
        }, self.base_actions())
        self.assertEqual(len(sent), 1)
        msg = sent[0]["message"]
        self.assertEqual([seg["type"] for seg in msg], ["at", "at", "text"])
        self.assertEqual(msg[0]["data"]["qq"], "100")
        self.assertEqual(msg[1]["data"]["qq"], "101")
        self.assertIn("小明(7)", msg[2]["data"]["text"])
        self.assertIn("问题：暗号", msg[2]["data"]["text"])
        self.assertIn("答案：我是小明", msg[2]["data"]["text"])

    def test_extra_events_off_by_default(self):
        sent = self.run_notify(notice(notice_type="group_increase", sub_type="approve", user_id=7),
                               self.base_actions())
        self.assertEqual(sent, [])

    def test_join_event_enabled_no_at_by_default(self):
        mod.config["miyu-im-enhance.events"] = ["join"]
        sent = self.run_notify(notice(notice_type="group_increase", sub_type="approve", user_id=7),
                               self.base_actions())
        self.assertEqual(len(sent), 1)
        msg = sent[0]["message"]
        self.assertEqual([seg["type"] for seg in msg], ["text"])
        self.assertEqual(msg[0]["data"]["text"], "【群动态】小明(7) 加入了群聊")

    def test_event_custom_text_and_at_admins(self):
        mod.config["miyu-im-enhance.events"] = ["ban"]
        mod.config["miyu-im-enhance.event_text"] = "{kind}|{name}|{operator}|{duration}\\n{group}"
        mod.config["miyu-im-enhance.event_at_admins"] = True
        sent = self.run_notify(
            notice(notice_type="group_ban", sub_type="ban", user_id=7, operator_id=8, duration=600),
            self.base_actions())
        self.assertEqual(len(sent), 1)
        msg = sent[0]["message"]
        self.assertEqual([seg["type"] for seg in msg], ["at", "at", "text"])
        self.assertIn("禁言|小明|管理员(8)|600\n555", msg[2]["data"]["text"])

    def test_ban_and_card_default_text(self):
        mod.config["miyu-im-enhance.events"] = ["ban", "card"]
        sent = self.run_notify(
            notice(notice_type="group_ban", sub_type="ban", user_id=7, operator_id=8, duration=60),
            self.base_actions())
        self.assertEqual(sent[0]["message"][0]["data"]["text"],
                         "【群动态】小明(7) 被 管理员(8) 禁言 60 秒")
        sent = self.run_notify(
            notice(notice_type="group_card", user_id=7, card_new="小红"),
            self.base_actions())
        self.assertEqual(sent[0]["message"][0]["data"]["text"],
                         "【群动态】小红(7) 的群名片改为 小红")


class ReactTest(unittest.TestCase):
    def setUp(self):
        mod.config.clear()

    def run_react(self, params, action_map=None):
        calls = []
        actions = action_map or {}

        def call_action(bot, platform, action, params):
            calls.append((bot, platform, action, params))
            return actions.get(action, ({"status": "ok"}, None))

        with mock.patch.object(mod, "chat_action", side_effect=call_action):
            with mock.patch.object(mod, "log"):
                mod.react(params)
        return calls

    def inbound(self, **kwargs):
        base = {"platform": "qq", "bot": 100, "venue": "qq:group:555", "msg": "4242",
                "sender": {"id": "qq:7", "name": "小明"}, "text": "hi",
                "mentions_me": False, "quotes_me": False, "media": []}
        base.update(kwargs)
        return base

    def test_disabled_when_empty(self):
        self.assertEqual(self.run_react(self.inbound(mentions_me=True)), [])

    def test_disabled_when_not_addressed(self):
        mod.config["miyu-im-enhance.reaction_emoji"] = "289"
        self.assertEqual(self.run_react(self.inbound()), [])

    def test_mention_triggers_reaction(self):
        mod.config["miyu-im-enhance.reaction_emoji"] = "289"
        calls = self.run_react(self.inbound(mentions_me=True))
        self.assertEqual(len(calls), 1)
        bot, platform, action, params = calls[0]
        self.assertEqual((bot, platform, action), (100, "qq", "set_msg_emoji_like"))
        self.assertEqual(params, {"message_id": "4242", "emoji_id": "289", "set": True})

    def test_quote_triggers_reaction(self):
        mod.config["miyu-im-enhance.reaction_emoji"] = "128077"
        calls = self.run_react(self.inbound(quotes_me=True))
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0][3]["emoji_id"], "128077")

    def test_whitespace_around_emoji(self):
        mod.config["miyu-im-enhance.reaction_emoji"] = " 201 "
        calls = self.run_react(self.inbound(mentions_me=True))
        self.assertEqual(calls[0][3]["emoji_id"], "201")

    def test_missing_msg_skipped(self):
        mod.config["miyu-im-enhance.reaction_emoji"] = "289"
        self.assertEqual(self.run_react(self.inbound(mentions_me=True, msg=None)), [])


class ProtocolSmokeTest(unittest.TestCase):
    def test_serve_handshake_and_fast_hook_ack(self):
        import json
        import subprocess
        import sys

        proc = subprocess.Popen(
            [sys.executable, BIN, "serve"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, bufsize=1,
        )
        try:
            def read_line(timeout=5):
                # 用 select 避免卡死
                import select
                ready, _, _ = select.select([proc.stdout], [], [], timeout)
                self.assertTrue(ready, "no reply from serve")
                return json.loads(proc.stdout.readline())

            hello = read_line()
            self.assertEqual(hello["method"], "hello")
            self.assertEqual(hello["params"]["head"]["version"], mod.VERSION)
            proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": hello["id"], "result": {"config": {}}}) + "\n")
            proc.stdin.flush()

            saw_methods = False
            for _ in range(2):
                msg = read_line()
                if msg.get("method") == "package.methods":
                    self.assertEqual(msg["params"]["methods"], [
                        {"name": "chat.hook.event"}, {"name": "chat.hook.inbound"},
                    ])
                    saw_methods = True
                if "id" in msg:
                    proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": msg["id"], "result": {}}) + "\n")
                    proc.stdin.flush()
            self.assertTrue(saw_methods)

            proc.stdin.write(json.dumps({
                "jsonrpc": "2.0", "id": "m1", "method": "method.call",
                "params": {"method": "chat.hook.event", "params": {"platform": "qq", "bot": 100, "event": {"post_type": "notice"}}},
            }) + "\n")
            proc.stdin.flush()
            ack = read_line()
            self.assertEqual(ack, {"jsonrpc": "2.0", "id": "m1", "result": {}})

            proc.stdin.write(json.dumps({
                "jsonrpc": "2.0", "id": "m2", "method": "method.call",
                "params": {"method": "chat.hook.inbound", "params": {
                    "platform": "qq", "bot": 100, "msg": "4242", "mentions_me": True,
                }},
            }) + "\n")
            proc.stdin.flush()
            ack2 = read_line()
            self.assertEqual(ack2, {"jsonrpc": "2.0", "id": "m2", "result": {"route": "pass"}})
        finally:
            proc.terminate()
            proc.wait(timeout=5)
            proc.stdin.close()
            proc.stdout.close()
            proc.stderr.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)

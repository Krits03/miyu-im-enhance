# miyu-im-enhance

An enhancement plugin for [Connect Messaging (im)](https://github.com/miyu-agent/miyu/blob/main/docs/en/guide/heads/im.md).

## What it does

When someone asks to join a QQ group, post a notice in the group and mention the owner and admins. The default notice has three lines: nickname(QQ number), the group's join question, and the applicant's answer.

- Hooks `chat.hook.event`; read-only on events, only sends a group message
- Looks up the group member list with `chat.action` to find the owner and admins, then posts the notice with `send_group_msg`
- Join approval (the `im` group admin plugin) keeps working as before

## Install

```sh
miyu pkg install miyu-im-enhance
```

Requires the `im` package.

## Settings

| Key | Default | Meaning |
|---|---|---|
| `miyu-im-enhance.text` | empty means the default three lines: `{name}({user})` / `问题：{question}` / `答案：{answer}` | Text posted in the group. Placeholders: `{name}` nickname, `{user}` QQ number, `{question}` the group's join question, `{answer}` what the applicant wrote; write `\n` for a line break |
| `miyu-im-enhance.at_admins` | on | Mention the group owner and admins before the notice |

## License

MIT

# miyu-im-enhance

An enhancement plugin for [Connect Messaging (im)](https://github.com/miyu-agent/miyu/blob/main/docs/en/guide/heads/im.md).

## What it does

When someone asks to join a QQ group, post a notice in the group and mention the owner and admins.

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
| `miyu-im-enhance.text` | `有新入群申请：{user}，附言：{comment}` | Text posted in the group. `{user}` is the applicant's QQ number, `{comment}` what they wrote |
| `miyu-im-enhance.at_admins` | on | Mention the group owner and admins before the notice |

## License

MIT

# miyu-im-enhance

An enhancement plugin for [Connect Messaging (im)](https://github.com/miyu-agent/miyu/blob/main/docs/en/guide/heads/im.md).

## What it does

When someone asks to join a QQ group, post a notice in the group and mention the owner and admins. The default notice: `【入群申请】` / `nickname(QQ number)` / `问题：…` / `答案：…` / `请管理员审核`.

You can also enable notices for other group events (all off by default to avoid noise):

| `events` value | Event | Default text |
|---|---|---|
| `join` | Someone joined | `{name}({user}) 加入了群聊` |
| `leave` | Someone left | `{name}({user}) 退出了群聊` |
| `kick` | Someone was removed | `{name}({user}) 被 {operator} 移出了群聊` |
| `ban` | Someone was muted | `{name}({user}) 被 {operator} 禁言 {duration} 秒` |
| `unban` | Someone was unmuted | `{name}({user}) 被 {operator} 解除禁言` |
| `recall` | A message was recalled | `{operator} 撤回了一条消息` |
| `admin` | Admin role changed | `{name}({user}) 被设为管理员` / `被取消管理员` |
| `card` | Group card changed | `{name}({user}) 的群名片改为 {card}` |
| `poke` | Someone poked in the group | `{name}({user}) 拍了拍 {target}` |
| `essence` | Essence message changed | `{operator} 设为精华消息` / `取消精华消息` |

- Hooks `chat.hook.event`; read-only on events, only sends a group message
- Uses `chat.action` to look up admins, nicknames and the join question, then posts with `send_group_msg`
- Skips the bot itself, group-wide mutes (`user_id = 0`) and non-group events; join approval (the `im` group admin plugin) keeps working as before

## Install

```sh
miyu pkg install miyu-im-enhance
```

Requires the `im` package.

## Settings

| Key | Default | Meaning |
|---|---|---|
| `miyu-im-enhance.text` | empty means the default join request notice | Text posted in the group. Placeholders: `{name}` nickname, `{user}` QQ number, `{question}` the group's join question, `{answer}` what the applicant wrote, `{group}` group number; write `\n` for a line break |
| `miyu-im-enhance.at_admins` | on | Mention the group owner and admins before join request notices |
| `miyu-im-enhance.events` | empty (no extra events) | List of extra group events to post, see the table above |
| `miyu-im-enhance.event_text` | empty uses a built-in sentence per event | Text for group event notices. Placeholders: `{kind}` event name, `{name}` member nickname, `{user}` QQ number, `{operator}` operator, `{duration}` mute seconds, `{card}` new card, `{target}` poked member, `{message}` message id, `{group}` group number; write `\n` for a line break |
| `miyu-im-enhance.event_at_admins` | off | Mention the owner and admins before group event notices |

## License

MIT

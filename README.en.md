# Connect Messaging Enhance (miyu-im-enhance)

An enhancement plugin for [Connect Messaging (im)](https://github.com/miyu-agent/miyu/blob/main/docs/en/guide/heads/im.md). Requires Miyu `2026.12.1` or newer.

## What it does

- **Join request notices**: When someone asks to join a QQ group, post a notice in the group and mention the owner and admins. Default notice: `【入群申请】` / `nickname(QQ number)` / `问题：…` / `答案：…` / `请管理员审核`.
- **Emoji reactions**: When someone @-mentions or quotes the bot in a group, add an emoji reaction to that message (the emoji count under the message). Disabled when the setting is empty.
- **Group event notices**: Optionally post notices for joins, leaves, mutes and other group events (all off by default to avoid noise).

Hooks `chat.hook.event` and `chat.hook.inbound`; read-only on events, only calls `chat.action`. Join approval (the `im` group admin plugin) keeps working as before. Skips the bot itself, group-wide mutes (`user_id = 0`) and non-group events.

### Emoji reactions

Set `miyu-im-enhance.reaction_emoji` to one QQ emoji ID to enable. IDs come from the [QQ bot emoji object table](https://bot.q.qq.com/wiki/develop/api-v2/openapi/emoji/model.html):

- System emoji (`EmojiType=1`): numeric IDs, e.g. `289` eyes, `201` thumbs up, `76` like, `319` heart hands, `182` laughing with tears, `14` smile
- Unicode emoji (`EmojiType=2`): decimal code points, e.g. `128077` 👍, `128079` 👏, `128293` 🔥, `127881` 🎉

Leave empty to disable. The setting uses `applies = "now"`, so changes take effect immediately.

### Group event notices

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

## Install

```sh
miyu pkg install miyu-im-enhance
```

Requires the `im` package.

## Settings

| Key | Default | Meaning |
|---|---|---|
| `miyu-im-enhance.reaction_emoji` | empty (off) | Emoji ID to react with when @-mentioned or quoted; see the ID list above |
| `miyu-im-enhance.text` | empty means the default join request notice | Text posted in the group. Placeholders: `{name}` nickname, `{user}` QQ number, `{question}` the group's join question, `{answer}` what the applicant wrote, `{group}` group number; write `\n` for a line break |
| `miyu-im-enhance.at_admins` | on | Mention the group owner and admins before join request notices |
| `miyu-im-enhance.events` | empty (no extra events) | List of extra group events to post, see the table above |
| `miyu-im-enhance.event_text` | empty uses a built-in sentence per event | Text for group event notices. Placeholders: `{kind}` event name, `{name}` member nickname, `{user}` QQ number, `{operator}` operator, `{duration}` mute seconds, `{card}` new card, `{target}` poked member, `{message}` message id, `{group}` group number; write `\n` for a line break |
| `miyu-im-enhance.event_at_admins` | off | Mention the owner and admins before group event notices |

## License

MIT

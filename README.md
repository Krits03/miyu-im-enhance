# 接入通讯平台-增强（miyu-im-enhance）

[接入通讯平台（im）](https://github.com/miyu-agent/miyu/blob/main/docs/zh/guide/heads/im.md) 的增强插件，需要 Miyu `2026.12.1` 及以上。

## 功能

- **入群申请提示**：有人申请加入 QQ 群时，在群里发一条提示并 @ 群主和管理员。默认文案：`【入群申请】` / `昵称(QQ号)` / `问题：…` / `答案：…` / `请管理员审核`
- **表情回应**：群里有人 @ 机器人或引用机器人消息时，给那条消息贴一个表情回应（效果就是消息下方的表情计数）；留空配置则关闭
- **群事件提示**：按需开启进群、退群、禁言等群通知（默认全部关闭，避免刷屏）

挂在 `chat.hook.event` 和 `chat.hook.inbound` 上，只读事件、只调 `chat.action` 做事；`im` 的入群审批照常工作，不受影响。机器人自己、全员禁言（0 号）以及非群事件不播报。

### 表情回应

在 `miyu-im-enhance.reaction_emoji` 填一个 QQ 表情编号即可开启。编号取自 [QQ 机器人表情对象表](https://bot.q.qq.com/wiki/develop/api-v2/openapi/emoji/model.html)：

- 系统表情（`EmojiType=1`）：数字编号，如 `289` 睁眼、`201` 点赞、`76` 赞、`319` 比心、`182` 笑哭、`14` 微笑
- Unicode emoji（`EmojiType=2`）：码点的十进制，如 `128077` 👍、`128079` 👏、`128293` 🔥、`127881` 🎉

留空则不贴表情；该设置用 `applies = "now"`，改完立即生效。

### 群事件提示

按需开启其他群事件播报（默认全部关闭，避免刷屏）：

| `events` 值 | 事件 | 默认文案 |
|---|---|---|
| `join` | 有人进群 | `{name}({user}) 加入了群聊` |
| `leave` | 有人退群 | `{name}({user}) 退出了群聊` |
| `kick` | 有人被移出群聊 | `{name}({user}) 被 {operator} 移出了群聊` |
| `ban` | 有人被禁言 | `{name}({user}) 被 {operator} 禁言 {duration} 秒` |
| `unban` | 有人被解除禁言 | `{name}({user}) 被 {operator} 解除禁言` |
| `recall` | 有人撤回消息 | `{operator} 撤回了一条消息` |
| `admin` | 管理员变更 | `{name}({user}) 被设为管理员` / `被取消管理员` |
| `card` | 群名片变更 | `{name}({user}) 的群名片改为 {card}` |
| `poke` | 群里拍一拍 | `{name}({user}) 拍了拍 {target}` |
| `essence` | 精华消息 | `{operator} 设为精华消息` / `取消精华消息` |

## 安装

```sh
miyu pkg install miyu-im-enhance
```

需要先安装 `im` 软件包。

## 设置

| 项 | 默认 | 说明 |
|---|---|---|
| `miyu-im-enhance.reaction_emoji` | 空（关闭） | 被 @ 或引用时贴到那条消息上的表情编号；见上文的编号说明 |
| `miyu-im-enhance.text` | 留空用默认入群申请文案 | 发到群里的文字。可用 `{name}` 昵称、`{user}` QQ 号、`{question}` 入群问题、`{answer}` 申请人的答案、`{group}` 群号；换行写 `\n` |
| `miyu-im-enhance.at_admins` | 开 | 在入群申请提示前面 @ 群主和管理员 |
| `miyu-im-enhance.events` | 空（不播报额外事件） | 要额外播报的群事件列表，取值见上表 |
| `miyu-im-enhance.event_text` | 留空用每种事件自带文案 | 群事件提示文字。可用 `{kind}` 事件名、`{name}` 当事人昵称、`{user}` QQ 号、`{operator}` 操作者、`{duration}` 禁言秒数、`{card}` 新群名片、`{target}` 被拍的人、`{message}` 消息编号、`{group}` 群号；换行写 `\n` |
| `miyu-im-enhance.event_at_admins` | 关 | 群事件提示前面也 @ 群主和管理员 |

## 许可证

MIT

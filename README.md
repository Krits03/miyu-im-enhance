# miyu-im-enhance

[接入通讯平台（im）](https://github.com/miyu-agent/miyu/blob/main/docs/zh/guide/heads/im.md) 的增强插件。

## 功能

有人申请加入 QQ 群时，在群里发一条提示，并 @ 群主和管理员。提示默认三行：昵称(QQ号)、入群问题、申请人的答案。

- 挂在 `chat.hook.event` 上，只读事件，只往群里发消息
- 用 `chat.action` 查群成员列表，找出群主和管理员，再用 `send_group_msg` 发提示
- 入群审批（`im` 的群管理插件）照常工作，不受影响

## 安装

```sh
miyu pkg install miyu-im-enhance
```

需要先安装 `im` 软件包。

## 设置

| 项 | 默认 | 说明 |
|---|---|---|
| `miyu-im-enhance.text` | 留空用默认三行：`{name}({user})` / `问题：{question}` / `答案：{answer}` | 发到群里的文字。可用 `{name}` 昵称、`{user}` QQ 号、`{question}` 入群问题、`{answer}` 申请人的答案；换行写 `\n` |
| `miyu-im-enhance.at_admins` | 开 | 在提示前面 @ 群主和管理员 |

## 许可证

MIT

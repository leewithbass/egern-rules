# Egern Rules

面向 Egern 的 20 个原生 YAML 分流规则集，基于 [MetaCubeX/meta-rules-dat](https://github.com/MetaCubeX/meta-rules-dat) 的 `meta` 分支，使用与 MRS 对应的纯文本列表，不额外引入域名正则、关键词或广告拦截。

## 使用

主配置（仅规则、策略组，不包含任何节点、订阅密码或服务器信息）：

```
https://raw.githubusercontent.com/leewithbass/egern-rules/main/Profile.yaml
```

在 Egern 中导入为新配置（先备份现有配置），添加或导入自己的节点至 **🚀 节点选择**，然后逐组选择合适的线路，再开启连接。各服务支持独立选择节点、DIRECT、REJECT；苹果及国内服务首选直连，私有网络固定直连。已配置代理组的用户也可单独添加下方规则订阅，无需替换整个配置。

规则匹配顺序为 Profile.yaml 中的顺序。IP 集均使用 `no_resolve: true`；保留 IPv4 和 IPv6 网段，配置默认关闭 IPv6。未迁移 Clash DNS、TUN 或嗅探设置。

## 规则订阅

在 Egern 的规则工具中新建 Rule Set，选择对应策略。以下链接直接返回 Egern 原生 YAML。

| 规则集 | 订阅 |
|---|---|
| private | [YAML](https://raw.githubusercontent.com/leewithbass/egern-rules/main/rules/private.yaml) |
| private-ip | [YAML](https://raw.githubusercontent.com/leewithbass/egern-rules/main/rules/private-ip.yaml) |
| category-ai-chat-!cn | [YAML](https://raw.githubusercontent.com/leewithbass/egern-rules/main/rules/category-ai-chat-!cn.yaml) |
| openai | [YAML](https://raw.githubusercontent.com/leewithbass/egern-rules/main/rules/openai.yaml) |
| anthropic | [YAML](https://raw.githubusercontent.com/leewithbass/egern-rules/main/rules/anthropic.yaml) |
| youtube | [YAML](https://raw.githubusercontent.com/leewithbass/egern-rules/main/rules/youtube.yaml) |
| google | [YAML](https://raw.githubusercontent.com/leewithbass/egern-rules/main/rules/google.yaml) |
| google-ip | [YAML](https://raw.githubusercontent.com/leewithbass/egern-rules/main/rules/google-ip.yaml) |
| telegram | [YAML](https://raw.githubusercontent.com/leewithbass/egern-rules/main/rules/telegram.yaml) |
| telegram-ip | [YAML](https://raw.githubusercontent.com/leewithbass/egern-rules/main/rules/telegram-ip.yaml) |
| github | [YAML](https://raw.githubusercontent.com/leewithbass/egern-rules/main/rules/github.yaml) |
| gitlab | [YAML](https://raw.githubusercontent.com/leewithbass/egern-rules/main/rules/gitlab.yaml) |
| atlassian | [YAML](https://raw.githubusercontent.com/leewithbass/egern-rules/main/rules/atlassian.yaml) |
| microsoft | [YAML](https://raw.githubusercontent.com/leewithbass/egern-rules/main/rules/microsoft.yaml) |
| onedrive | [YAML](https://raw.githubusercontent.com/leewithbass/egern-rules/main/rules/onedrive.yaml) |
| apple | [YAML](https://raw.githubusercontent.com/leewithbass/egern-rules/main/rules/apple.yaml) |
| icloud | [YAML](https://raw.githubusercontent.com/leewithbass/egern-rules/main/rules/icloud.yaml) |
| geolocation-!cn | [YAML](https://raw.githubusercontent.com/leewithbass/egern-rules/main/rules/geolocation-!cn.yaml) |
| cn | [YAML](https://raw.githubusercontent.com/leewithbass/egern-rules/main/rules/cn.yaml) |
| cn-ip | [YAML](https://raw.githubusercontent.com/leewithbass/egern-rules/main/rules/cn-ip.yaml) |

## 自动更新

GitHub Actions 每天 03:17 UTC（北京时间 11:17）同步上游指定提交并重新生成全部 20 个规则集，也支持手动运行；所有规则集下载和验证成功后才提交。无变化不提交。GitHub 定时任务可能延迟。Egern 中每 86400 秒刷新规则集。主配置不自动覆盖本地代理节点和用户选择。

`manifest.json` 记录上游提交、规则数及 SHA-256，便于核对版本。规则来源及修改说明：MetaCubeX/meta-rules-dat（GPL-3.0），本仓库仅将对应文本列表转换为 Egern YAML，IP 集增加不主动解析选项，策略名称与顺序定义于 Profile.yaml。上游数据和本转换脚本按 GPL-3.0 分发，参见 LICENSE 及上游作者与致谢列表。

文档：[Egern Rules](https://egernapp.com/docs/configuration/rules/) · [Egern Policy Groups](https://egernapp.com/docs/configuration/policy_groups/)

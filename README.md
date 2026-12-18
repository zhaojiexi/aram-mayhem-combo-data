# ARAM: Mayhem 双海克斯组合数据

来源为 [ARAMKit](https://aramkit.cn/zh-CN)。本仓库发布按英雄统计的全分段双海克斯组合、胜率和样本场次。收录范围以 ARAMKit 当期公布的组合为准。

`latest.json` 标注游戏版本、数据日期、上游批次、数据文件名和 SHA-256。客户端先检查清单，再下载并校验对应数据文件。数据包中 `heroes` 的键为英雄 ID，每行依次为两张海克斯的 ID、胜率（0 至 1）和样本场次。

每次同步先读取 [ARAMKit 版本清单](https://data.aramkit.cn/data/versions.json)。已有相同批次时仅检查本地数据包校验值。新批次从对应的 `resourcePath/zh-CN/resources/champions.json` 读取英雄 ID，再按低并发从同一批次的英雄详情提取 `augmentCombinations`，校验完成后发布。旧批次的英雄名单来源与授权见[历史说明](https://github.com/zhaojiexi/aram-mayhem-combo-data/blob/69d18e7005491de3a3ed11ee2ee78fd94ed35304/README.md)。

GitHub Actions 每天检查一次，也可以在 Actions 页手动运行。统计使用遵循 [ARAMKit 使用条款](https://aramkit.cn/zh-CN/terms)。

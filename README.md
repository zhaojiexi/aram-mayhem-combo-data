# ARAM: Mayhem 双海克斯组合数据

来源为 [ARAMKit](https://aramkit.cn/zh-CN)。本仓库发布按英雄统计的全分段双海克斯组合、胜率和样本场次。收录范围以 ARAMKit 当期公布的组合为准。

`latest.json` 标注游戏版本、数据日期、上游批次、数据文件名和 SHA-256。客户端先检查清单，再下载并校验对应数据文件。数据包中 `heroes` 的键为英雄 ID，每行依次为两张海克斯的 ID、胜率（0 至 1）和样本场次。

每次同步先读取 ARAMKit 版本清单。已有相同批次时仅检查本地数据包校验值。每个新批次按低并发从英雄详情提取 `augmentCombinations`，完整校验后再发布。英雄 ID 参考 [AramHex 公开数据](https://github.com/czgreat/aramhex-data)，CC BY-NC 4.0。

GitHub Actions 每天检查一次，也可以在 Actions 页手动运行。统计使用遵循 [ARAMKit 使用条款](https://aramkit.cn/zh-CN/terms)。

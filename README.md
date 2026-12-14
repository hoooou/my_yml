# Clash / v2rayN 节点优选与检测说明

每 6 小时（北京时间 05:00、11:00、17:00、23:00）用免费 GitHub Actions 获取公开订阅，去重后在云端检测，生成适用于 FlClash、Clash Meta / Mihomo 的完整配置。目标是入口可达、响应快、稳定且上下行良好；出口 IP 变化本身不作为淘汰理由。

[最新检测摘要](#节点检测报告) · [最新阶段统计JSON](最新检测.json) · [当前订阅统计JSON](连通性报告.json) · [GitHub Actions](https://github.com/hoooou/my_yml/actions)

## 使用与分组

在客户端添加远程配置。下面每个文件都给了三个地址，内容完全相同，按自己所在网络挑一个能拉通的即可。

**优选配置**（日常用这个，节点全、按地区分组）：

```text
# 国内优先：jsDelivr Gcore 节点
https://gcore.jsdelivr.net/gh/hoooou/my_yml@main/%E4%BC%98%E9%80%89%E9%85%8D%E7%BD%AE.yaml

# 备用：jsDelivr 默认节点
https://cdn.jsdelivr.net/gh/hoooou/my_yml@main/%E4%BC%98%E9%80%89%E9%85%8D%E7%BD%AE.yaml

# 原始地址：GitHub raw，国内常需代理
https://raw.githubusercontent.com/hoooou/my_yml/main/%E4%BC%98%E9%80%89%E9%85%8D%E7%BD%AE.yaml
```

**链式配置**（规则照旧，前置机再跳美国落地）：

```text
# 国内优先：jsDelivr Gcore 节点
https://gcore.jsdelivr.net/gh/hoooou/my_yml@main/%E9%93%BE%E5%BC%8F%E9%85%8D%E7%BD%AE.yaml

# 备用：jsDelivr 默认节点
https://cdn.jsdelivr.net/gh/hoooou/my_yml@main/%E9%93%BE%E5%BC%8F%E9%85%8D%E7%BD%AE.yaml

# 原始地址：GitHub raw，国内常需代理
https://raw.githubusercontent.com/hoooou/my_yml/main/%E9%93%BE%E5%BC%8F%E9%85%8D%E7%BD%AE.yaml
```

**v2rayN 节点订阅**（只给 v2rayN 用，节点逐个列出、可单独测速）：

```text
https://gcore.jsdelivr.net/gh/hoooou/my_yml@main/v2rayN.txt
https://cdn.jsdelivr.net/gh/hoooou/my_yml@main/v2rayN.txt
https://raw.githubusercontent.com/hoooou/my_yml/main/v2rayN.txt
```

`前置配置.yaml` 和 `后置配置.yaml` 是同一批前置/落地节点的单独版本，想只用前置或只用落地时可以直接加，地址如下。`链式配置.yaml` 不使用它们，节点已经内联，客户端不需要再拉第二个文件：

```text
https://gcore.jsdelivr.net/gh/hoooou/my_yml@main/%E5%89%8D%E7%BD%AE%E9%85%8D%E7%BD%AE.yaml
https://gcore.jsdelivr.net/gh/hoooou/my_yml@main/%E5%90%8E%E7%BD%AE%E9%85%8D%E7%BD%AE.yaml
```

还有一条 GitHub Pages 镜像，每次发布自动部署，缓存只有 10 分钟，拉到的就是最新一版；但它走 Fastly，国内不一定通，适合放在备用位置：

```text
https://hoooou.github.io/my_yml/%E4%BC%98%E9%80%89%E9%85%8D%E7%BD%AE.yaml
https://hoooou.github.io/my_yml/%E9%93%BE%E5%BC%8F%E9%85%8D%E7%BD%AE.yaml
https://hoooou.github.io/my_yml/v2rayN.txt
```

jsDelivr 对 `@main` 的缓存是 12 小时，所以发布后流水线会自动调 `purge.jsdelivr.net` 清一次缓存；如果刚发布、某个节点还返回旧内容，等几分钟或换另一个节点。Fastly 节点实测不跟随清缓存，已不再使用。

建议 24 小时刷新一次，手动任务跑完可立即刷新。FlClash 需用规则模式并确保流量进入 VPN/TUN；Clash Verge 的应用设置或订阅脚本可能覆盖配置，排查时以核心实际加载的配置为准。

### v2rayN 原生节点订阅

```text
https://gcore.jsdelivr.net/gh/hoooou/my_yml@main/v2rayN.txt
https://cdn.jsdelivr.net/gh/hoooou/my_yml@main/v2rayN.txt
https://raw.githubusercontent.com/hoooou/my_yml/main/v2rayN.txt
```

适用于已核对的 v2rayN 7.24.4：订阅分组里添加该地址、关闭订阅转换，更新后每个节点独立显示，可单独选择、编辑和测速。使用官方支持的 `v2rayn://` 原生格式（ConfigVersion=4），保留 HTTP、Trojan、VLESS 等节点的实际地址、端口、认证、TLS/SNI、WS、XHTTP 与 HTTP 伪装传输；不冒充 SOCKS、不包成 Custom。不能完整转换的协议或字段只从 v2rayN 订阅中略过（Clash 配置照常保留），名称与原因记在报告的 `v2rayn_skipped`。每轮与 Clash 订阅用同一批合格节点发布；原生订阅只带节点参数，不带 Clash 的分组、进程规则或内网 DNS。

### 链式配置（前置 → 美国落地）

```text
https://gcore.jsdelivr.net/gh/hoooou/my_yml@main/%E9%93%BE%E5%BC%8F%E9%85%8D%E7%BD%AE.yaml
https://cdn.jsdelivr.net/gh/hoooou/my_yml@main/%E9%93%BE%E5%BC%8F%E9%85%8D%E7%BD%AE.yaml
https://raw.githubusercontent.com/hoooou/my_yml/main/%E9%93%BE%E5%BC%8F%E9%85%8D%E7%BD%AE.yaml
```

与 `优选配置.yaml` 同源、独立发布，不影响原配置。区别只有一处：落地节点通过 `dialer-proxy` 挂到 `🌉 前置` 组。前置从同一轮池子里筛，不按地区：国内 TCP 能过的都进前置轨道，再由实测门槛决定去留。前置和落地节点都直接写在配置里，不用 proxy-provider——客户端拉不到 provider 时链式会整组空掉。客户端不需要再拉任何 provider，打开就是全部节点。（曾经有一组自有订阅节点 `🛫 yieti`，因原域名弃用已移除；`scripts/chain_configs.py` 的 `EXT_SUB_URL` 留空即不生成，填新订阅地址即可恢复。）

| 前置条件 | 说明 |
|---|---|
| 国内 TCP 可达 | `xxapi` 探测点从国内发起，单次 TCP 成功 |
| 上行预检 | 前置自己的上传预检通过 |
| TLS 无异常 | 前置自己的 TLS 探测无异常 |
| 回国 / 出国 | 国内与海外目标都能连通 |

排序：已有的 5MB 下载速度（没有则用 1MB）→ 国内 TCP 延迟。没有前置或没有落地时不生成链式配置，`chain_enabled` 记 false、上一版保持不变；原订阅不受影响。

落地侧（`后置配置.yaml`）：预检、上行预检、1MB、5MB、必过站点、应用 TLS、100MB 单目标一轮全部通过（5MB 低于 4MiB/s 的节点不提交，直接排除；出口在日本、韩国、土耳其的节点例外，不要求 100MB，5MB 完整通过即可，因为这三个地区的免费节点几乎都达不到 100MB 门槛），稳定性有记录时也要通过；只收 TCP 类型（hysteria2／tuic／wireguard 不收，前置转发不了 UDP），并排除 Cloudflare。名字按出口国家重新编号（`美国01|…`），地区组按前缀筛；美国拆成三组——`🇺🇸 美国节点` 收全部美国节点，`🏢 美国机房` 与 `🏠 美国住宅` 按名字第四段的 `机房`／`住宅` 标记细分，未知和移动网络只进美国节点组。

已知限制：链式必然增加延迟；前置只测自己这一段（回国、出国、TLS），不单独跑下载测速；`v2rayN.txt` 不挂链。

| 分组 | 条件与用途 |
|---|---|
| 🚀 全局选择 | 手动选择任一已发布节点（含免测节点）；默认综合优选 |
| ⭐ 综合优选 | 入口、逐站可达、应用 SSL 及 1MB 通过，持续稳定性 ≥90%；综合组取本轮 ≥99%（不足时取最高成功率档）且结束已恢复的节点，多轮历史不稳者不进 |
| 🚄 中速下载 | 合格池内完整通过 5MB 快测的节点，含台湾／新加坡地区池 |
| ⚡ 高速下载 | 综合合格池内 Cloudflare 100MB 完整通过，按该次速度排序 |
| 🏠 非机房 IP | 综合合格池内明确 hosting=false、没有出口矛盾；按独立出口 IP 去重 |
| 🌏 台湾／新加坡 | trace 确认 TW/SG；入口、必过网站/API、SSL、1MB 和稳定性仍须通过 |

香港整体最多 30 个，非香港不限数量。中速／高速组保留所有满足条件的已入选节点，不另取前 30，组间可重叠、数量不能相加；空组显示 REJECT，不用失败节点补足。

免测订阅（“小草莓”）功能已停用：workflow 不再传入 `UNTESTED_SUBSCRIPTION_URL`，发布结果里不含免测节点；`scripts/untested_subscription.py` 保留但不会被触发，需要时在 workflow 的发布步骤里把这个 Secret 加回环境变量即可。

全局组用 select、默认综合优选；其他组 url-test，每 120 秒测一轮、3 秒超时、切换容差 100ms、不 lazy。只有单轮探测失败（节点真的不通）才立刻切走；当前节点只是变慢、没有慢出 100ms 就不换。

节点名称：`美国01|120ms|85Mbps|机房|纯净度99.2%`。延迟取实际请求中位数；带宽优先 100MB 实测，再用通过的 5MB 或 1MB。第四段按出口 IP 类型显示 `机房`／`住宅`／`移动网络`／`未知`：`机房` 是 hosting=true，`住宅` 要求 hosting=false 且运营商类型 isp，`移动网络` 是 is_mobile，其余一律 `未知`——未知不等于住宅，住宅也不保证快速或稳定。

## 当前筛选流程

八个免费 Actions 分片并行，探测阶段每片 100 并发、网站阶段收口到 16；同一节点按阶段顺序检测，不同节点处于不同阶段。网站、下载与持续稳定性跑在不同机器上，避免同一台测速机抢带宽。每天重新参测，不永久拉黑某协议或某地区。

| 顺序 | 环节 | 当前要求及失败影响 |
|---|---|---|
| 0 | 来源获取／去重／解析 | 读取 `聚合配置.yaml` 与 `节点来源.yaml`，按完整连接配置去重，不合并不同凭据或传输参数；剔除不支持的协议和含非法控制字符的节点 |
| 1 | 双 HTTPS 204 各三轮 | Google `connectivitycheck.gstatic.com/generate_204` 与 Cloudflare `cp.cloudflare.com/generate_204` 交替，各三次无正文 204、严格 TLS；两者全过才进入国内 TCP，节点名延迟仍取 Google |
| 2 | 国内入口 TCPing | 小小 API，一入口一次、共享入口去重；每片 30 请求/秒。明确连接失败淘汰，接口异常保持未验证；正式流程不凭云端 204 放行 |
| 3 | 3MB 上行预检 | `speed.cloudflare.com/__up?bytes=3000000`，随机合成 3,000,000 字节、6 秒预算、严格证书校验。速度不达标继续后面阶段，TLS 异常仍淘汰 |
| 4 | Cloudflare 1MB 快测 | `__down?bytes=1000000`，6 秒内完整接收，所有入选节点必过；下载很便宜，先按每片 100 并发跑掉，不过的不再跑网站和 TLS |
| 补充 | FAST API／Netflix CDN | 1MB 通过后取最多三个不同 CDN 主机，各下载 1MB、各 6 秒；普通失败只报告，明确证书错误淘汰 |
| 5 | Cloudflare 5MB 快测 | `__down?bytes=5000000`，10 秒内完整接收，每片最多 4 并发；不过的不再跑网站、TLS 和 100MB；通过但低于 4MiB/s 的不提交 100MB |
| 6 | 海外网页／API／trace | 26 个海外站点（含 ChatGPT API）各三轮，两个 trace 单轮；每节点最多 5 请求并发。必过目标见下文；任何网站／API／trace 出现 TLS 异常（含非必过）均淘汰 |
| 7 | 应用 SSL | chatgpt.com、android.chat.openai.com、auth.openai.com、cdn.oaistatic.com 各至少两次成功独立 TLS；单次 5 秒、TLS ≥1.2，信任链、域名、有效期必须正常 |
| 8 | Cloudflare 100MB | `__down?bytes=100000000`，20 秒内完整接收，带 Referer；5MB 通过、网站和应用 SSL 都过的节点才跑，通过才进高速组 |
| 9 | 最终上行及负载 | 复用 3MB 预检，再对 Cloudflare 上传 5MB 两轮、各 10 秒、间隔 20 秒；速度失败也完成两轮，TLS 异常仍淘汰 |
| 10 | 上传后 SSL | 四个应用域名再次各两轮严格 TLS |
| 并行 | 持续稳定性 | 国内 TCP 通过即独立观察，3MB 预检不阻挡；每轮随机等待 3～10 秒、不重叠，每片 16 个节点并发。主流程一结束就停止采样，不再补收尾轮；证据要求每节点至少 10 分钟窗口，最后一次采样不得早于主流程结束前 25 分钟 |
| 11 | 合并／分组／校验 | 核对同轮、分片与节点覆盖、各项原始证据；缺片、漏测、对照异常拒绝更新订阅，Mihomo 校验通过才发布 |

204、网站响应、trace、上下行与证书证据分别判断，不能相互替代。上行 6 秒含建连与响应，3MB 对应约 4Mbps 端到端下限；客户端完整提交且预期 HTTP 响应正常，不是逐字节服务器收据。下载要求 HTTP200、正确目标／类型／声明长度、无压缩无跳转及完整字节数；半截下载不算通过。小文件速度含握手和首字节等待，不是持续峰值带宽。

稳定性成功率 ≥90%，排名考虑成功率、最长连续失败、每站成功请求 P95／P99、四分位距和上下行表现；失败通过成功率单独处罚，不混入延迟分位数，少于 100 个成功样本不展示 P99。明确证书校验错误始终淘汰，不因偶尔恢复抹去。

### 网站、API 及访问限制

逐站必过（三轮至少两次认可可达，余下一次只能是普通连接失败）：Google、YouTube、ChatGPT、Gemini、GitHub、Wikipedia、Reddit、X、Instagram、Telegram、Discord、Facebook、ChatGPT API。Claude 首页不测，只要求 `claude.ai/cdn-cgi/trace`；ChatGPT trace 为 `chatgpt.com/cdn-cgi/trace`，首次普通连接失败允许复测一次且必须成功。

其他页面：Amazon、Bing、Cursor、Disney+、Hugging Face、Netflix、Perplexity、Spotify、Stack Overflow、Steam、TikTok、Twitch、WhatsApp，参与覆盖／质量和证书检查，单站失败不是独立淘汰条件。抖音和普通国产网页不参加逐节点测试；国产应用走 DIRECT。检测与分流共用 `site_catalog.py` 清单。

正常网页要求正确 HTTPS 主机、200、HTML 及站点特征；首响应预算 3 秒、正文采样总预算 5 秒，一般正文上限 16KiB，Amazon 64KiB，Reddit 401/403 读到 512KiB 以定位可见登录提示。使用桌面 Chrome 兼容请求头，不固定 Bot UA；普通跳转最多两次且限制到入口域名及 www／非 www。明确的 Cloudflare 人机验证在已测网页上认可可达（需预期主机与 `cf-mitigated: challenge` 等确认信号），Reddit 明确要求登录也认可可达；普通 403、`server=cloudflare` 或脚本里出现 captcha 都不足以放行。人机验证和登录提示不算正常页面速度。

ChatGPT API：`api.openai.com/compliance/cookie_requirements`，要求预期地址、HTTP200、JSON 且 `cookie_consent_required` 为布尔值、无实际 error；这个接口不是会话检测，缺少地区错误也不能直接算通过。

### FAST 补测

用公开浏览器 token 调 `api.fast.com/netflix/speedtest/v2`，urlCount=3，接口预算 5 秒、正文 ≤64KiB、禁止自动跳转；只接受 443 端口的 `*.nflxvideo.net` 与合法 `/speedtest` 基址。三个目标都完整下载 1MB 才记通过，记录地区、耗时、字节与 Mbps；普通失败不改变门槛，明确证书错误仍淘汰。

## 分流、内网 DNS 与 IP 标签

私有内网域名优先 DIRECT，`nameserver-policy` 指向内网 DNS 并排除 fake-ip（域名与 DNS 地址只写在 `scripts/routing.py`）。开启 `direct-nameserver-follow-policy`，防止直连解析改用公共 DNS；使用精确域名后缀，不依赖模糊关键词。

匹配顺序：内网／局域网直连 → 广告规则 → 个人进程例外 → 应用进程 → 应用域名兜底 → 明确海外服务 → 国内服务 → 个人域名例外及维护规则集 → 中国 IP 直连 → 未匹配走全局。

| 路由 | 应用 |
|---|---|
| 指定直连 | 微信、微博、美团／大众点评、拼多多、京东、高德地图、企业微信、向日葵、腾讯会议 |
| 补充直连 | QQ／TIM、支付宝、淘宝、哔哩哔哩、抖音、网易云音乐、小红书 |
| 指定代理 | X／Twitter、Google Play、YouTube、Threads |
| 补充代理 | Telegram、Discord、Instagram、ChatGPT、Claude、Gemini、Cursor |

`find-process-mode: strict` 按需识别：Android 用完整包名，macOS／Windows 用实际可执行名称。浏览器、Python、Node、Git 和通用 Helper 不整进程固定路由；未识别时回退域名规则。进程名称采用人工审核快照，不整体导入厂商前缀或被注释条目。

住宅／纯净度优先来自 ipapi.is，密钥放在 Actions Secret `IPAPI_IS_KEY`。按独立出口去重查询，每轮预算 900 个 IP。没配密钥、密钥被拒（401／403／429）或个别 IP 查不出来时，自动改用免费的 ip-api.com 批量查询兜底：不需要密钥，一次最多 100 个 IP、15 次／分钟，返回 hosting／proxy／mobile 三个布尔值——hosting=true 判机房，mobile=true 判移动网络，三个都为 false 判住宅候选。兜底源没有滥用比例，所以这些节点显示“纯净度未知”，不补造数字。查到的结果按出口 IP 缓存在仓库里的 `IP归属缓存.json`，7 天内同一个 IP 不再重复查询，省下接口额度。纯净度 = 100 ×（1 − company.abuser_score 的有效网段比例），不是账号安全概率；无 hosting 证据不推断住宅。

## 来源与维护入口

`聚合配置.yaml` 是原订阅／规则输入，`节点来源.yaml` 是新增公开清单；每天只读取外部 `proxies`，不导入来源的脚本、规则或客户端设置。最近两次成功发布里仍有定义、本轮来源缺失的节点可作待测候选，但所有测量重新执行。

| 新增来源 | 配置路径 |
|---|---|
| [BestClash](https://github.com/PuddinCat/BestClash) | main/proxies.yaml（暂停用） |
| [Au1rxx](https://github.com/Au1rxx/free-vpn-subscriptions) | main/output/clash.yaml |
| [anaer/Sub](https://github.com/anaer/Sub) | main/clash.yaml |
| [AutoMergePublicNodes](https://github.com/chengaopan/AutoMergePublicNodes) | master/list.yml |
| [V2RayAggregator](https://github.com/mahdibland/V2RayAggregator) | master/Eternity.yml |
| [zhuhaiuk](https://github.com/zhuhaiuk/free-nodes) | main/clash_config.yaml |

编辑 sources 时 id 唯一、固定 HTTPS 地址，`enabled=false` 可停用；每轮记录抓取时间、状态、下载数量、独有新增、重复与跳过。

| 入口／代码 | 用途 |
|---|---|
| full | 每 6 小时或手动：八片前置、八片网站／下载与上行、八片独立观察，最后合并发布 |
| repair | 按已有原始证据重建规则／分组，不重测、不伪造新时间 |
| web／medium／stability／uplink-recheck | 已发布池专项复测，保留其他项原测量 |
| publish-retry | 复用指定运行的完整存档恢复发布，不重新测速 |
| 续跑（`source_run_id`） | 跳过准备、预检、探测、观察，复用该运行的 bundle／分片／观察结果，只重跑上行与发布 |
| 其他诊断 | 补充服务小样本、Claude、网站、上传、已发布节点、Hysteria2 等，不改变订阅 |
| `availability.py` / `mobile_pilot.py` | 阶段编排、必过与地区池、网页／API／trace 分类 |
| `site_catalog.py` / `app_catalog.py` | 共享服务域名与审核后的进程清单 |
| `detection_report.py` / `latest_report.py` | 报告渲染与 README 自动区更新 |

正式节点请求只在 GitHub Actions 进行，内核独立端口，不开 TUN、不改本机代理。提交使用 github-actions[bot] 或仓库所有者的 noreply 地址。

## 如何看报告

自动报告区只保留最新一次全量／专项检测：来源与解析数量、各阶段实测／通过／失败／未验证／跳过及主要原因、网站拦截数、入选表现和测量时间；未执行阶段明确显示原因，不把跳过当失败。

`最新检测.json` 是阶段／网站／来源元数据摘要；`连通性报告.json` 只保留当前订阅统计与入选节点索引，不含逐请求记录。每轮原始逐节点／逐请求记录在 Actions 的 `full-test-report` 附件，保留 7 天，过期需重新检测。任务缺片、对照异常或配置校验失败不发布新节点；本轮零候选时订阅保持原值，README 与最新检测 JSON 仍更新并说明。

发布基于当前 main，保留期间新增的代码和手工说明，只替换自动报告区；较旧测量不能覆盖新结果。

## 进程规则参考

进程规则来自已认证 GitHub 代码搜索加人工核对，只适配明确指定的进程名称，不自动跟随外部路由选择；镜像或相互借用的清单不算独立实测，日期也不保证对应当前应用版本。

<!-- latest-detection:start -->
## 节点检测报告

**当前订阅：119 个节点。** 全量检测；报告更新 12-15 02:45:13（北京时间）。

本轮获取并去重 **10793** 个节点，可解析 **10788** 个。未入选节点不写入订阅。

⭐ 综合优选 **110** · 🚄 中速下载 **119** · ⚡ 高速下载 **13** · 🏠 非机房 IP **18** · 🌏 台湾／新加坡 **0**

分组会重叠，不能将数量相加；全局组手动选择、默认综合优选，其他优选组自动选择，免测组手动选择。

分组每5分钟自动检测HTTPS 200（claude.ai/cdn-cgi/trace）延迟，5秒超时；全局为select，默认综合优选；其他优选组为url-test，切换容差50ms，免测组无自动测速。客户端支持时可手动固定节点，不可用后可能自动切换。

### 测量时间

| 数据 | 完成时间（北京时间） |
|---|---|
| 全量检测批次完成（是否执行各项见阶段表） | 12-15 02:44:45 |
| 上行与负载后SSL | 12-15 02:43:10 |
| 持续并行稳定性 | 12-15 02:44:01 |

### 入选节点

| 节点 | P95 / P99 / 波动 ms | 下行 Mbps / 样本 | 上行 Mbps | 上传中204 | SSL | 成功轮数 / 成功率 |
|---|---:|---:|---:|---:|---|---|
| 美国01 | 198 / — / 58 | 197.8 / 100MB | 40.9 | 4/4 | 通过 | 2/2 / 100.0% |
| 美国02 | 266 / — / 36 | 488.4 / 100MB | 63.6 | 2/2 | 通过 | 3/3 / 100.0% |
| 美国03 | 315 / — / 56 | 401.9 / 100MB | 72.6 | 2/2 | 通过 | 2/2 / 100.0% |
| 美国04 | 390 / — / 94 | 234.1 / 100MB | 26.8 | 4/4 | 通过 | 3/3 / 100.0% |
| 美国05 | 405 / — / 32 | 262.6 / 100MB | 43.4 | 3/3 | 通过 | 3/3 / 100.0% |
| 美国06 | 510 / — / 112 | 299.3 / 100MB | 44.5 | 2/2 | 通过 | 2/2 / 100.0% |
| 美国07 | 522 / — / 29 | 4.3 / 5MB | — | 7/10 | 通过 | 2/2 / 100.0% |
| MX01 | 574 / — / 16 | 32.2 / 5MB | 26.7 | 4/4 | 通过 | 3/3 / 100.0% |
| MX02 | 578 / — / 9 | 29.8 / 5MB | 33.0 | 4/4 | 通过 | 2/2 / 100.0% |
| MX03 | 581 / — / 15 | 32.5 / 5MB | 25.3 | 4/4 | 通过 | 2/2 / 100.0% |

仅展示排名靠前的最多10个节点，实际经测入选119个；上传速度未达标不等于普通节点淘汰。
近7天观察：跨日且覆盖昼夜的节点0个，证据待积累3300个；晚间有观测0个。首次执行不能声称已验证多天稳定。

相比上一轮：观察节点-589，稳定性通过-3，结束仍未恢复-585，跨时段证据充分+0。


P95／P99取Google／YouTube各自成功请求统计中较慢的一站，波动为较大的四分位距；失败由成功率和连续失败次数单独计入排名。成功样本较少时P99接近最大值，仅作参考；每站样本数见JSON。下行用100MB实测速度，上行取两轮5MB较低速度；名称延迟仍用中位数。

### 每个环节的检测记录

| 检查阶段 | 实测 | 通过 | 未通过 | 未验证 | 未测／跳过 | 主要失败或跳过原因 |
|---|---:|---:|---:|---:|---:|---|
| 订阅来源获取 | 12 | 12 | 0 | 0 | 0 | 全部通过 |
| 去重后配置解析／字符检查 | 10793 | 10788 | 5 | 0 | 0 | 5：内核不支持或非法控制字符；不写入订阅 |
| 双204各三轮（均必过） | 10788 | 1381 | 9407 | 0 | 0 | 8691：Google204：连接、TLS 或读取失败；Cloudflare204：连接、TLS 或读取失败；368：Cloudflare204：Cloudflare 验证拦截；未取得预期检测内容 |
| Google204三轮 | 10788 | 1805 | 8983 | 0 | 0 | 8983：连接、TLS 或读取失败 |
| Cloudflare204三轮 | 10788 | 1438 | 9350 | 0 | 0 | 8931：连接、TLS 或读取失败；381：Cloudflare 验证拦截；未取得预期检测内容 |
| 国内入口TCP | 10321 | 3300 | 6048 | 973 | 467 | 6048：该服务探测点 TCP 连接失败；967：接口错误，不作为节点不通 |
| 网站TLS异常硬筛选 | 1053 | 1005 | 48 | 0 | 9735 | 9735：网站未测，未检查网站TLS；13：网站TLS异常：Amazon、Bing、ChatGPT、ChatGPTAPI、ChatGPTTrace、ClaudeTrace、Cursor、Discord、DisneyPlus、Facebook、Gemini、GitHub、Google、HuggingFace、Instagram、Netflix、Perplexity、Reddit、Spotify、StackOverflow、Steam、TikTok、Twitch、WhatsApp、Wikipedia、X、YouTube |
| 3MB上行预检 | 1381 | 1146 | 235 | 0 | 9407 | 9407：国内TCP未通过，未提交上行预检；235：上传未完整完成、响应异常、证书失败或超出预算 |
| 26站（含ChatGPT API）＋必过trace | 1053 | 450 | 603 | 0 | 9735 | 9735：1MB或5MB下载未通过，未进行网站检测；603：必过网页/API或trace未全部通过；各站原因见下表 |
| 应用SSL | 448 | 443 | 5 | 0 | 10340 | 10340：必过网站未通过，未提交应用TLS检查；5：已检测但未满足通过条件，详见原始证据 |
| 1MB下载 | 1381 | 1176 | 205 | 0 | 9407 | 9407：未进入下载阶段；205：未完整下载、响应文件不符或超出总时限 |
| FAST API | 1176 | 1107 | 66 | 3 | 9612 | 9612：1MB未通过，未请求FAST API；65：接口连接、TLS或读取失败 |
| FAST CDN 1（1MB） | 1107 | 1049 | 58 | 0 | 9681 | 9681：FAST未返回该有效目标或前置1MB未通过；43：Netflix CDN连接、TLS或读取失败 |
| FAST CDN 2（1MB） | 1107 | 1051 | 56 | 0 | 9681 | 9681：FAST未返回该有效目标或前置1MB未通过；41：Netflix CDN连接、TLS或读取失败 |
| FAST CDN 3（1MB） | 1107 | 1038 | 69 | 0 | 9681 | 9681：FAST未返回该有效目标或前置1MB未通过；43：Netflix CDN连接、TLS或读取失败 |
| 5MB下载（中速组） | 1176 | 1053 | 123 | 0 | 9612 | 9612：1 MB快测未通过，未提交5 MB测试；123：未完整下载、响应文件不符或超出总时限 |
| Cloudflare 100MB | 167 | 159 | 8 | 0 | 10621 | 10621：5MB未通过或低于4MiB/s，未提交100MB；8：未完整下载、响应文件不符或超出总时限 |
| 100MB下载（高速组） | 167 | 159 | 8 | 0 | 10621 | 10345：1 MB 或 5 MB 快测未通过，未提交 100 MB 测试；276：5MB 速度低于 4.0 MiB/s，未提交 100MB |
| 两轮上行及上传中204 | 126 | 112 | 14 | 0 | 10662 | 10662：未进入合格候选池，未进行两轮上行检测；11：上传未完整完成、响应异常、证书失败或超出预算 |
| 上行观测完整性（非速度门槛） | 126 | 125 | 1 | 0 | 10662 | 10662：观测缺失或TLS异常；普通测速失败不等于淘汰；1：观测缺失或TLS异常；普通测速失败不等于淘汰 |
| 应用资源诊断（仅观察） | 443 | 443 | 0 | 0 | 10345 | 10345：前置网站或应用SSL未通过 |
| 5MB上行第1轮 | 126 | 117 | 9 | 0 | 10662 | 10662：未进入合格池，未执行该轮5MB上传；9：上传未完整完成、响应异常、证书失败或超出预算 |
| 5MB上行第2轮 | 126 | 117 | 9 | 0 | 10662 | 10662：未进入合格池，未执行该轮5MB上传；9：上传未完整完成、响应异常、证书失败或超出预算 |
| 上传后SSL | 126 | 126 | 0 | 0 | 10662 | 10662：未进行两轮上行，未进行上传后SSL检查 |
| 持续并行稳定性 | 3300 | 252 | 3048 | 0 | 7488 | 7488：国内TCP未通过，未开始观察；3048：持续观察成功率低于90% |
| 出口地区确认 | 1053 | 1052 | 0 | 1 | 9735 | 9735：出口IP／地区未确认或未进入网站阶段；1：出口IP／地区未确认或未进入网站阶段 |
| IP类型查询 | 1052 | 1052 | 0 | 0 | 9736 | 9736：出口未确认，不查询IP类型 |
| 住宅／纯净度查询 | 1030 | 1030 | 0 | 0 | 9758 | 9758：未入选候选池，不查询住宅／纯净度 |
| 最终配置校验 | 1 | 1 | 0 | 0 | 0 | 全部通过 |

未验证与真实失败分开；未测不计失败。TCP不适用于UDP，未提交的TCP探测列为跳过。FAST、5MB与100MB用于补测或分组，普通失败不等于综合池淘汰。稳定性独立并行，阶段计数不能相加。详细原因计数保存在最新检测JSON，逐次原始请求在本次Actions附件。

3MB及两轮5MB上行的“未通过”表示速度或负载表现未达原测速标准，不直接淘汰普通节点；最终需观测完整、TLS合格且持续稳定性达标。应用资源诊断的“通过”只表示检查已执行，实际资源结果另行汇总。


稳定性在国内TCP通过后独立并行检测，至少观察10分钟；3MB上行速度不阻挡观察。持续检测行不是最后一道串行统计。

各阶段仅检测满足前置条件的候选；同一节点可能在多项中失败，不能把失败数相加。逐网站及逐节点失败明细保存在JSON。

持续稳定性：**3300**个候选，每节点**2～3**轮；通过**252**个，成功率低于90% **3048**个，明确证书错误 **0**个。原因可能重叠。
### 各网站拦截与异常数量

统计范围 **10788** 个节点；仅实测节点进入各站分母。带★为逐站必过目标，其余目标仍参与整体覆盖率和证书校验。

| 网站 | 实测 | 通过 | CF人机验证 | 登录提示（通过） | 其他拦截／跳转 | 连接／TLS异常 | HTTP错误 | 慢／内容异常 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Amazon | 1053 | 72 | 0 | 0 | 0 | 59 | 0 | 953 |
| ★ Instagram | 1053 | 744 | 0 | 0 | 276 | 58 | 0 | 4 |
| Netflix | 1053 | 844 | 0 | 0 | 0 | 205 | 0 | 32 |
| ★ Gemini | 1053 | 873 | 0 | 0 | 125 | 94 | 0 | 16 |
| Cursor | 1053 | 907 | 0 | 0 | 0 | 132 | 0 | 56 |
| TikTok | 1053 | 917 | 0 | 0 | 10 | 76 | 0 | 85 |
| HuggingFace | 1053 | 920 | 0 | 0 | 90 | 58 | 0 | 9 |
| ★ Google | 1053 | 930 | 0 | 0 | 66 | 92 | 0 | 16 |
| ★ ChatGPT | 1053 | 952 | 0 | 0 | 61 | 61 | 0 | 10 |
| StackOverflow | 1053 | 952 | 1001 | 0 | 65 | 55 | 0 | 0 |
| ★ ChatGPTAPI | 1053 | 954 | 0 | 0 | 63 | 59 | 0 | 1 |
| Steam | 1053 | 974 | 0 | 0 | 31 | 62 | 0 | 11 |
| ★ Discord | 1053 | 983 | 0 | 0 | 37 | 56 | 0 | 5 |
| ★ Wikipedia | 1053 | 1005 | 0 | 0 | 13 | 52 | 0 | 6 |
| ★ YouTube | 1053 | 1006 | 0 | 0 | 0 | 72 | 0 | 10 |
| ★ X | 1053 | 1010 | 0 | 0 | 0 | 52 | 0 | 10 |
| DisneyPlus | 1053 | 1011 | 0 | 0 | 3 | 59 | 0 | 4 |
| ★ Reddit | 1053 | 1011 | 0 | 375 | 1 | 62 | 0 | 2 |
| Bing | 1053 | 1012 | 0 | 0 | 0 | 63 | 0 | 5 |
| Twitch | 1053 | 1014 | 0 | 0 | 0 | 53 | 0 | 5 |
| WhatsApp | 1053 | 1015 | 0 | 0 | 0 | 57 | 0 | 7 |
| ★ GitHub | 1053 | 1017 | 0 | 0 | 0 | 65 | 0 | 4 |
| Perplexity | 1053 | 1017 | 444 | 0 | 0 | 57 | 0 | 4 |
| ★ Telegram | 1053 | 1017 | 0 | 0 | 0 | 64 | 4 | 16 |
| ★ Facebook | 1053 | 1018 | 0 | 0 | 0 | 51 | 0 | 4 |
| Spotify | 1053 | 1018 | 0 | 0 | 0 | 50 | 0 | 2 |
| ChatGPTTrace | 1053 | 1023 | 0 | 0 | 0 | 49 | 0 | 0 |
| ★ ClaudeTrace | 1053 | 1025 | 0 | 0 | 0 | 41 | 0 | 0 |

数量按涉及节点计算，同一节点三轮中重复失败只计一个。通过包含已确认的Cloudflare人机验证及Reddit明确登录提示；没有这两类证据的普通403、429或跳转列入其他拦截／跳转，不能当作线路断开。异常原因列可能重叠，不相加。未测节点不算失败；完整数量见JSON的website_access_summary。

新版逐站通过允许一次普通连接失败且另外两次认可可达；已恢复的超时仍保留在异常计数。TLS、超时和恢复通过数量在JSON分别记录，任何TLS异常都不放行。

### 补充服务检测

FAST在1MB下载通过后检测；独立于网站覆盖率和下载分组，普通接口异常不淘汰节点，明确证书校验错误仍淘汰。

| 检测 | 实测 | 通过 | 限制 | CF验证 | 接口不可用／未知 | 连接／下载失败 | 证书错误 |
|---|---:|---:|---:|---:|---:|---:|---:|
| FAST测速API | 1176 | 1107 | 1 | 0 | 3 | 65 | 0 |
| Netflix CDN（按节点） | 1107 | 973 | 0 | 0 | 0 | 134 | 0 |

CDN文件实测3321次：通过3138次，失败183次（其中证书错误0次）。

API通过表示取得预期响应；FAST请求3个不同CDN主机，依次各下载1MB、各限6秒；3个都通过才记为FAST通过，不足3个记为未知。均不代表登录、对话、视频播放或内容解锁成功。FAST API失败时CDN下载未测；JSON分别记录每个目标的状态、速度和成功样本速度范围／中位数。证书错误列可能与其他原因重叠。


YouTube资源诊断：检查443个节点，发现并请求876个资源，响应通过872次；未发现资源记未测。普通资源失败暂不作为新增淘汰条件，TLS异常仍淘汰；未验证真实视频播放或登录后ChatGPT对话。


### 稳定性分布

| 成功率区间 | 节点数 |
|---|---:|
| 100% | 252 |
| 99%～100% | 0 |
| 95%～99% | 0 |
| 90%～95% | 0 |
| <90% | 3048 |

持续轮次为多个新连接、应用TLS和连接池请求的联合结果；请求数合计45774，连接池请求失败6630。
末尾尚未恢复3018个节点；最长连续失败3轮。失败不混入成功响应P95，样本少于100不展示P99。

[本轮Actions及原始测量附件](https://github.com/hoooou/my_yml/actions/runs/49359503133)。原始附件保留7天。
<!-- latest-detection:end -->
# 实验四报告：古诗词采集（Scrapy版）

- 班级：数据科学与大数据技术 1241
- 姓名：王岩
- 学号：112404260120
- 实验总学时：4课时（每阶段1课时）
- 第1课时实验日期：2026-12-08
- 第2课时实验日期：2026-12-08
- 第3课时实验日期：2026-12-08
- 第4课时实验日期：2026-12-08
- Python、Scrapy、MySQL实际版本：Python 3.12.3、Scrapy 2.19.0、MySQL 8.4.11
- GitHub原作业仓库链接：https://github.com/shuaigew66/bigdata-collection-labs-112404260120

## 第一阶段：建立工程、分析列表（第1课时，单元1—3）

### 1. 环境与工程

- 启动方式：打开 Docker Desktop，在课程环境目录运行 `start-course.bat`，从 JupyterLab 的 Launcher 新建 Terminal。本阶段直接请求 HTML，没有启动 visual 浏览器。
- Terminal中实际工作目录：`/home/pwuser/workspace/lab04/shici`
- `scrapy.cfg` 的位置：外层工程目录 `/home/pwuser/workspace/lab04/shici/scrapy.cfg`
- 工程名与爬虫名：工程 `shici`，爬虫 `tangshi`
- `scrapy list` 的结果：`tangshi`

建工程用的是 `scrapy startproject shici`、`mkdir -p data logs`、`scrapy genspider tangshi www.bspider.top`。`pwd` 确认在 `/home/pwuser/workspace/lab04/shici`，`ls` 能看到 `scrapy.cfg`、内层 `shici`、`data`、`logs` 四项。版本是 Python 3.12.3、Scrapy 2.19.0，没有自行升级依赖。

**截图：** 版本、工程目录和爬虫名称。

![工程目录、Python 与 Scrapy 版本、爬虫名称](images/01_环境与工程.png)

### 2. 网页分析与列表解析

| 目标 | HTML位置或属性 | 实际使用的XPath | 为什么这样写 |
|---|---|---|---|
| 一首诗的节点 | `div.typecont` 容器内的 `span` | `//div[@class='typecont']/span` | 先锁定列表容器再取子节点，一个 `span` 正好是一首诗，不会把页面其他链接算进来 |
| 名称 | `span` 内 `a` 标签的文字 | `./a/text()` | 诗名写在 `a` 里，`text()` 取该节点的文字 |
| 作者 | `span` 的直接文本，写在括号内 | `./text()` | 作者在 `a` 结束之后、`span` 的直接文本节点里，不在 `a` 内 |
| 详情链接 | `a` 的 `href` 属性，相对路径 | `./a/@href` | `@href` 读取属性值；值是 `/gushiwen/ts/...` 的相对地址，后面要补域名 |

- 列表页实际地址、状态或跳转：请求 `http://www.bspider.top/gushiwen/ts`，站点 301 跳转到末尾带 `/` 的 `http://www.bspider.top/gushiwen/ts/`，Scrapy 默认跟随重定向，解析正常。
- 本轮找到的节点数：10（`response.xpath("//div[@class='typecont']/span")[:10]` 取前10个）
- 为什么作者不能用 `a/text()` 提取：列表节点结构是 `<span><a href="...">行宫</a>(元稹)</span>`，`a` 标签里只有诗名，作者是 `span` 的直接文本 `(元稹)`。用 `a/text()` 只能拿到“行宫”，作者会是 `None`，所以作者要用 `./text()`，再去掉两侧括号。
- 为什么字段提取用 `row.xpath()` 而不是从整张页面重新取第一条：`row` 是当前这一首诗的节点，在它内部取值，每轮循环得到的是第 i 首的名称和作者。若每次都从整张 `response` 取，会永远返回列表第一条“行宫”，10 条结果全部重复。

运行时打印“列表节点数：10”和 10 组名称作者，依次是行宫/元稹、登鹳雀楼/王之涣、新嫁娘词/王建、相思/王维、杂诗/王维、鹿柴/王维、竹里馆/王维、山中送别/王维、问刘十九/白居易、哥舒歌/西鄙人。

**截图：** 一个真实HTML节点、关键XPath和10组名称作者输出。

![列表节点 HTML 结构](images/02_列表HTML节点.png)

![10 组名称与作者输出](images/03_十组输出.png)

## 第二阶段：列表数据与CSV（第2课时，单元4—6）

### 1. Item与输出

- Item中声明的字段：`name`、`author`、`content`、`url`
- 本阶段实际赋值的字段：`name`、`author`（`content` 留给第三阶段，`url` 按教材声明但不填值、不导出）
- `yield item` 所在位置：`parse()` 的 `for row in rows` 循环体末尾，每解析完一首就交出一条
- 解释 `print()` 和 `yield` 的区别：`print()` 只是把内容打到终端，Scrapy 的导出器和管道收不到；`yield` 才是把 Item 交给 Scrapy 引擎，后续才会写进 CSV/JSON 或进数据库。`yield` 写在循环里是“每首交一条”，`return` 会在第一首就结束整个函数。

**截图：** Item定义和输出代码。

![items.py 四个字段](images/04a_Item字段.png)

![Item 创建与 yield 位置](images/04b_yield.png)

### 2. CSV保存与回读

- 实际运行命令：`scrapy crawl tangshi -O data/tangshi_list.csv -s FEED_EXPORT_FIELDS=name,author -s TELNETCONSOLE_ENABLED=False -s LOG_FILE=logs/phase2.log`
- CSV路径：`/home/pwuser/workspace/lab04/shici/data/tangshi_list.csv`
- 编码与表头顺序：utf-8-sig（带 BOM，Excel 打开中文不乱码），表头为 `name,author`，与 `FEED_EXPORT_FIELDS` 一致
- CSV回读记录数（不含表头）：10
- 缺失数量与不同名称数量：`{'name': 0, 'author': 0}`，不同名称 10 个
- `phase2.log` 的 `item_scraped_count`：10

| 样本 | 诗名 | 作者 | 与网页是否一致 | 差异与处理 |
|---|---|---|---|---|
| 第一条 | 行宫 | 元稹 | 一致 | 无 |
| 中间一条 | 鹿柴 | 王维 | 一致 | 无 |
| 最后一条 | 哥舒歌 | 西鄙人 | 一致 | 无 |

`FEED_EXPORT_ENCODING=utf-8-sig` 只在本次命令行覆盖，`settings.py` 里仍是 `utf-8`，避免后面 JSON 带 BOM 读不出来。

**截图：** 实际表头、pandas回读结果及统计。

![CSV 表头与 10 行数据](images/05a_CSV.png)

![pandas 回读与缺失统计](images/05b_回读.png)

## 第三阶段：详情请求与正文（第3课时，单元7—9）

### 1. 请求与数据传递

- 一条真实相对链接：`/gushiwen/ts/shiwenv_45c396367f59`
- 补全后的实际请求地址：`http://www.bspider.top/gushiwen/ts/shiwenv_45c396367f59`
- Request中meta的键名和保存的对象：键名 `kk`，值是当前这首诗已经填好 `name`、`author` 的 `ShiciItem` 对象
- callback指定的方法：`self.parse_detail`
- 接收Item的位置：`parse_detail()` 第一行 `item = response.meta["kk"]`
- 为什么callback后面不加括号：`callback` 需要的是函数对象本身，Scrapy 拿到响应后才去调用。写成 `self.parse_detail()` 会在发请求时就执行函数，拿返回值当回调，直接报错。
- 为什么不能用一个全局变量保存“当前诗名”：10 个详情请求是并发调度的，完成顺序与列表顺序不一致，用全局变量会被后发的请求覆盖，正文会配错诗名。每条请求用 `meta` 自带自己的 Item，就不会串。
- 本阶段在哪里输出完整Item，列表回调中原有的 `yield item` 怎样处理：完整 Item 只在 `parse_detail()` 末尾 `yield item` 输出一次；`parse()` 里原来的 `yield item` 已删除，改为 `yield scrapy.Request(...)`，否则会同时输出10条只有名称作者、10条带正文的共20条记录。

**截图：** 发出Request、传递meta、接收meta及输出Item的代码。

![Request 与 meta 传递、parse_detail 取回 Item](images/06_Request与meta.png)

### 2. 正文与JSON核对

- 正文XPath：`string(//div[@class='contson'])`
- 使用 `string(...)` 的原因：`contson` 里诗句之间是 `<br>` 分隔，`text()` 只取第一个文本节点，只能得到 `<br>` 前的半首；`string()` 取该节点及其后代节点的全部文字，`<br>` 前后的句子都能拿到。
- 正文清洗去掉哪些字符，保留哪些内容：去掉 `\n` 和空格，去掉的是排版空白；保留诗句标点、`<br>` 前后的完整诗句，以及网站给的异文注释，例如“山中送别”正文里的“(明年一作：年年)”。
- JSON路径：`/home/pwuser/workspace/lab04/shici/data/tangshi_detail.json`
- 实际记录数、缺失数、不同名称数量：10 条；`{'name': 0, 'author': 0, 'content': 0}`；不同名称 10 个

| 诗名 | 作者是否正确 | 正文是否完整 | `<br>`前后诗句是否都保留 | 差异与处理 |
|---|---|---|---|---|
| 行宫 | 正确（元稹） | 完整，24字 | 是，“寥落古行宫，宫花寂寞红。”与“白头宫女在，闲坐说玄宗。”都在 | 无 |
| 山中送别 | 正确（王维） | 完整，33字 | 是，含异文注释“(明年一作：年年)” | 无 |
| 登鹳雀楼 | 正确（王之涣） | 完整，24字 | 是，“白日依山尽，黄河入海流。”与“欲穷千里目，更上一层楼。”都在 | 无 |

JSON 输出顺序与列表顺序不同（哥舒歌在前、行宫在后），这是并发请求完成顺序造成的，属正常现象；名称与正文一一对应，没有串行。

**截图：** 正文HTML、解析代码、统计和3首诗的网页与结果对照。

![详情页 contson 节点结构](images/07a_正文HTML.png)

![10 条正文 JSON 输出](images/07b_JSON正文.png)

## 第四阶段：MySQL入库与验证（第4课时，单元10—13）

### 1. 连接与建表

| 参数 | 实际值（密码打码） | 含义 |
|---|---|---|
| host | mysql | 课程Docker网络中的MySQL服务名 |
| port | 3306 | 容器网络中的MySQL端口 |
| user | student | 教学账号 |
| password | ****** | 教学账号密码（报告中打码） |
| database | smartpark_lab | 已有教学数据库 |

- 为什么host使用服务名而不是localhost：Docker 网络里 `localhost` 指工作区容器自己，MySQL 跑在另一个容器（服务名 `mysql`）里，写 `localhost` 会连到本机 3306 而失败。用服务名由 Docker 内置 DNS 解析到数据库容器。
- 建表执行结果；已有表是否保留：`CREATE TABLE IF NOT EXISTS` 执行成功，表 `tangshi` 结构为 `id`/`name`/`author`/`content`，字符集 utf8mb4。库里原有 `houseinfo`、`quote` 两张表没有动，`tangshi` 是本次新建。
- 表中id的作用：自增主键，唯一标识每条记录，INSERT 时不用自己填；核对“最后10条”时按 `id DESC` 取，正好是本轮写入的记录。

**截图：** 配置（密码打码）、建表及本轮入库前条数。

![MySQL 配置（密码已打码）](images/08a_数据库配置.png)

![建表与本轮入库前条数](images/08b_入库前计数.png)

### 2. 管道与字段对应

- 连接在哪个方法建立：`open_spider()`，爬虫启动时建一次连接和游标，不为每首诗重连
- 单条数据在哪个方法处理：`process_item()`，每收到一条完整 Item 执行一次 INSERT
- 管道类怎样在settings.py中启用：`ITEM_PIPELINES = {"shici.pipelines.MySQLPipeline": 300}`，300 是执行顺序，数字越小越先执行
- `commit()` 和 `return item` 分别有什么作用：`commit()` 把本条 INSERT 提交到数据库，不提交则连接关闭时数据丢失；`return item` 把 Item 交回 Scrapy，后续的 JSON 导出还能拿到这条数据

| SQL列名（按顺序） | 对应Item键 | 对应values中第几个值 |
|---|---|---|
| name | `item["name"]` | 第1个 |
| author | `item["author"]` | 第2个 |
| content | `item["content"]` | 第3个 |

SQL 用 `%s` 占位符参数化，诗词文字作为参数传给 `execute(sql, values)`，没有手拼字符串，引号和标点不会破坏 SQL。

**截图：** 管道代码、参数化SQL及启用配置。

![MySQLPipeline 三个方法](images/10a_管道代码.png)

![ITEM_PIPELINES 启用配置](images/10b_启用配置.png)

### 3. 本轮入库核对

- 本轮实际运行命令：`scrapy crawl tangshi -O data/tangshi_mysql.json -s FEED_EXPORT_FIELDS=name,author,content -s TELNETCONSOLE_ENABLED=False -s LOG_FILE=logs/phase4.log`
- 入库前条数：0
- 入库后条数：10
- 本轮新增条数：10
- 本轮JSON路径和条数：`data/tangshi_mysql.json`，10 条
- 最后10条数据库记录与JSON是否逐字段一致：一致，`sorted(db_rows) == sorted(json_rows)` 通过，名称、作者、正文三个字段全部相同
- 是否出现ERROR或弃用警告，分别怎样处理：`phase4.log` 无 ERROR；Scrapy 2.19 对管道方法的 `spider` 参数会提示 `ScrapyDeprecationWarning`，属版本提示，不影响本轮结果，未做改动
- 若误运行多次、站点变化或未达到10条，如实说明：无。本轮只运行一次爬虫，入库前后计数在同一轮内记录

**截图：** 前后计数与逐字段比较结果。

![入库前后计数与逐字段核对](images/09_入库核对.png)

## 四个代码理解题

1. 找到获取所有诗词节点和提取名称、作者的代码，解释 `response.xpath()` 与 `row.xpath()` 的区别。

答：`response.xpath("//div[@class='typecont']/span")` 是在整张列表页里定位，取到 10 个 `span` 节点；`row.xpath("./a/text()")` 是在当前这一首诗的节点内部定位，`./` 表示从 `row` 往下找。前者用于“找到所有诗”，后者用于“在第 i 首诗里取字段”，所以 10 次循环拿到的是 10 首不同的诗，而不是重复第一条。

2. 找到详情Request和回调函数的代码，说明Item怎样从列表页传给详情页，以及完整Item在哪里输出。

答：列表回调里先建好 Item 并填入 `name`、`author`，再用 `yield scrapy.Request(url, meta={"kk": item}, callback=self.parse_detail)` 发起详情请求，Item 放在 `meta` 的 `kk` 键里随请求走；详情响应回来后 `parse_detail()` 用 `response.meta["kk"]` 取回同一个 Item，补上 `content`，在函数末尾 `yield item` 输出。每个请求带自己的 Item，所以并发完成顺序错乱也不会串诗。

3. 找到正文XPath和清洗代码，解释为什么使用 `string(...)`，怎样验证没有漏掉后半首诗。

答：正文 XPath 是 `string(//div[@class='contson'])`。容器里诗句用 `<br>` 分隔，`text()` 只能取到第一个文本节点，也就是 `<br>` 前半首；`string()` 取节点及后代的全部文字，前后两句都在。验证方式是把 JSON 里的正文和网页对照，例如“行宫”应得到“寥落古行宫，宫花寂寞红。白头宫女在，闲坐说玄宗。”共 24 字，“登鹳雀楼”24 字、“山中送别”33 字，`<br>` 后的句子都在，没有只剩半首。

4. 找到INSERT和提交代码，说明三个字段怎样对应SQL占位符；解释为什么重复运行仍可能重复入库，以及 `-O` 是否会清空数据库。

答：`values = (item["name"], item["author"], item["content"])` 与 SQL 的 `INSERT INTO tangshi(name,author,content) VALUES(%s,%s,%s)` 按位置一一对应：第1个 `%s` 是 name，第2个是 author，第3个是 content；`self.db_cur.execute(sql, values)` 把值作为参数传入，`self.db_conn.commit()` 提交。Scrapy 的请求去重只在单次运行内有效，MySQL 没有唯一约束，第二次运行会再插 10 条，表里出现重复诗词。`-O` 只覆盖导出的 `tangshi_mysql.json`，不会清空数据库表。

## 问题处理与AI使用

| 实际问题或报错 | 定位证据 | 修改位置与原因 | 重新验证结果 |
|---|---|---|---|
| 第四阶段首次运行时爬虫退出码为0，但没有采到任何数据 | `phase4.log` 里 `downloader/response_status_count/530: 1`，`item_scraped_count` 缺失，`data/tangshi_mysql.json` 只有 `[]`，数据库中 `tangshi` 表 0 行 | 用 `curl` 从宿主机和工作区容器分别请求，均返回 HTTP 530（Cloudflare 隧道错误 1033），属站点后端临时故障，爬虫代码与配置未改；等站点恢复后重新执行同一命令 | 站点恢复后重跑，`item_scraped_count: 10`，入库前 0 条、入库后 10 条，JSON 10 条，逐字段核对一致 |

- 是否使用AI；用于哪些位置：使用了AI辅助解释 XPath 取值方式（`text()` 与 `string()` 的区别）、核对 Pipeline 中三个字段与 SQL 占位符的顺序、排查 HTTP 530 与输出 20 条的问题。
- 对AI建议怎样进行网页、代码或数据核对：所有 XPath 都在自己的浏览器开发者工具里对照真实 HTML 确认后才写入；每个阶段的条数、缺失数、名称去重数都用 pandas 回读核对；第四阶段用入库前后计数和 `sorted(db_rows) == sorted(json_rows)` 逐字段比对，没有仅凭“命令没报错”判定成功。

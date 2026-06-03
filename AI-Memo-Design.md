# AI Memo 设计方案

## 一、产品概述

AI Memo 是一个以微信小程序为入口的智能备忘录。用户通过聊天窗口与 AI 对话，AI 在隐私策略允许的范围内自动从对话中提取有价值的信息（待办、日程、偏好、联系人等），存入本地 Markdown 知识库。当用户后续提问时，AI 从知识库中检索并回答。

核心灵感来自 llm-wiki 的核心理念：**对话即原料，Wiki 即记忆，AI 即管家。**

---

## 二、设计目标与量化指标

### 2.1 用户体验目标

| 目标 | 指标 | 测量方式 |
|------|------|---------|
| 记住快 | 单条信息从发送到确认存储 ≤ 8 秒 | 端到端计时（不含网络延迟） |
| 回答快 | 简单查询从发送到回复 ≤ 4 秒 | 端到端计时 |
| 记得准 | 意图分类准确率 ≥ 90% | 50 条标注测试集 |
| 不漏敏 | 高敏信息拦截率 = 100% | 服务端正则 hard gate 零漏过 |
| 不重复 | 同一实体重复页面率 < 5% | Phase 3 lint 统计 |
| 可纠错 | 用户发现 AI 记错后，修正所需消息数 ≤ 1 条 | 用户测试 |
| 冷启动引导 | 首次使用用户在 30 秒内发送第一条有效消息 | 用户测试 |

### 2.2 系统质量目标

| 目标 | 指标 |
|------|------|
| 可用性 | 单用户 wiki ≤ 200 页时，系统正常运行无需维护 |
| 上下文预算 | 单次 Claude API 调用的输入 token ≤ 8000（含 system prompt + index + 对话历史） |
| 工具效率 | 单次用户消息平均 tool-use 轮数 ≤ 2 轮 |
| 文件安全 | 写入操作原子化（先写临时文件，成功后再 rename） |
| 数据可恢复 | `data/wiki/` 纳入 Git，每小时自动 commit |

### 2.3 设计原则与优先级

当多个目标冲突时，按以下优先级裁决：

1. **安全 > 便利**：高敏信息宁可漏拒（false positive）不可漏存（false negative）
2. **准确 > 速度**：AI 不确定时追问确认，不猜测
3. **可观测 > 黑盒**：所有 AI 决策（存/不存/为什么）记录到 log
4. **简单 > 完备**：MVP 只做 5 种类型 + 5 个工具，Phase 2 才扩展

---

## 三、记忆边界与隐私策略

AI Memo 的定位是个人备忘助手，而不是密码库、证件库或医疗/财务档案。系统允许记录普通个人备忘信息，但禁止记录高敏信息；敏感信息策略的优先级高于用户的显式"记住"指令。

### 3.1 可以记忆的信息

当信息服务于备忘、查询或提醒，且不属于高敏内容时，可以写入 Markdown Wiki：

- 偏好、习惯、禁忌：例如不吃香菜、偏好上午开会
- 待办和日程：例如续签护照、下周三体检、妈妈生日
- 普通事实：例如宠物信息、工作角色、泛化居住区域
- 人物关系和工作上下文：例如同事、领导、项目关联
- 用户明确希望保留的普通备注：例如礼物灵感、旅行计划、项目背景

### 3.2 禁止记忆的信息

以下高敏内容即使用户要求"记一下"，也不写入 Markdown，不调用 `create_page` 或 `update_page`：

- 密码、验证码、一次性口令、恢复码、私钥、API token
- 身份证号、护照号、驾驶证号等证件号码
- 银行卡号、支付凭证、完整账户信息、精确财务资产明细
- 医疗诊断、病历、检查报告、生物识别信息
- 其他可直接造成身份冒用、资金损失或重大隐私泄露的信息

命中高敏内容时，AI 应简短说明这类信息不适合保存，并可以建议用户使用专业密码管理器或安全档案工具。若一句话同时包含普通记忆和高敏信息，只保存安全部分，并明确告知哪些内容未保存。

### 3.3 忘记与删除边界

用户说"别记这个"时，当前消息不写入 wiki。用户说"忘了这个"或"删除这条记忆"时，MVP 可以先回复需要后续删除/归档能力；Phase 2 引入归档工具后，默认将页面标记为 `archived`，不做物理删除，避免误删。真正物理删除可作为高级设置。

### 3.4 服务端硬防线（双重保障）

敏感信息过滤采用**双重防线**：

**第一层：Claude Prompt（soft gate）**
- AI 在调用 `create_page` 或 `update_page` 之前，通过 system prompt 规则自主判断是否命中高敏内容
- 命中时拒绝调用写入工具，并告知用户

**第二层：服务端正则校验（hard gate）**
- 在 `WikiManager.create_page()` 和 `update_page()` 方法内部，对即将写入的 content 做正则扫描
- 匹配以下模式时，即使 Claude 误判放行，后端也会拦截并返回错误：
  - 中国大陆身份证号（18 位及 15 位格式）
  - 银行卡号（16-19 位数字）
  - 常见密码/验证码模式（"密码是"、"验证码是" + 数字串）
  - API key / token 常见前缀模式（`sk-`, `api-`, `Bearer ` 等）
- 拦截后不写入 Markdown，不更新 index，但记录到 `log.md` 的筛选日志中

Prompt 是软约束，正则校验是硬约束。两层同时生效才是完整防线。

---

## 四、非目标 (Non-Goals)

以下能力明确不在 AI Memo 的范围内，避免范围蔓延：

- 多人协作或共享知识库
- 日历双向同步（与系统日历互通）
- 语音/图片输入及 OCR（仅处理文本消息）
- 主动推送提醒（需要微信订阅消息模板，成本高且不稳定）
- 数据加密存储（全盘加密依赖部署环境，不在应用层实现）
- Markdown 编辑器（Wiki 文件由 AI 管理，用户通过对话间接操作）
- 导入/导出到 Notion、Obsidian 等外部工具

---

## 五、为什么借鉴 llm-wiki

llm-wiki 的设计中有几个关键思想直接复用于 AI Memo：

| llm-wiki 理念 | AI Memo 中的映射 |
|--------------|-----------------|
| `raw/` 为不可变原始资料 | 对话消息是原始来源，通过 `source_date` 追溯 |
| `wiki/` 为维护后的知识层 | Markdown 知识库，由 AI 创建和维护 |
| 使用 Obsidian `[[链接]]` 建立知识图谱 | 页面之间通过 Related 字段交叉引用 |
| YAML frontmatter 标注元数据 | 每页带 type, created, updated, status, tags |
| `wiki/index.md` 为导航中枢 | AI 每次查询先读 index，再定位具体页面 |
| `wiki/log.md` 为只追加日志 | 每次操作记录 append 到 log |
| 模板系统保证结构一致性 | 5 种页面模板（fact, todo, event, preference, person） |
| Ingest / Query / Lint 三种工作流 | 对应记住信息、回答问题、健康检查 |

---

## 六、整体架构

```
┌──────────────────────────────────────────────┐
│              微信小程序 (前端)                  │
│                                              │
│  ┌─────────┐  ┌──────────┐  ┌───────────┐  │
│  │ 聊天页面  │  │ 记忆浏览  │  │  设置页    │  │
│  └─────────┘  └──────────┘  └───────────┘  │
└──────────────────┬───────────────────────────┘
                   │  wx.request (HTTPS)
                   │  JSON 请求/响应
                   ▼
┌──────────────────────────────────────────────┐
│            Python FastAPI 后端                 │
│                                              │
│  ┌──────────────────────────────────────┐   │
│  │           Agent (编排层)               │   │
│  │  意图分类 → 上下文组装 → 调用 Claude    │   │
│  └──────────────────────────────────────┘   │
│       │           │            │             │
│       ▼           ▼            ▼             │
│  ┌──────────┐ ┌──────────┐ ┌────────────┐  │
│  │ Claude   │ │WikiMgr   │ │ Session    │  │
│  │ Client   │ │CRUD +    │ │ Manager    │  │
│  │          │ │敏感校验   │ │            │  │
│  └──────────┘ └────┬─────┘ └────────────┘  │
│                    │                         │
│              ┌─────┴─────┐                   │
│              │  Search   │                   │
│              │ (jieba)   │                   │
│              └───────────┘                   │
└──────────────────┬───────────────────────────┘
                   │  File I/O
                   ▼
┌──────────────────────────────────────────────┐
│           Markdown Wiki 知识库                │
│                                              │
│  data/wiki/                                  │
│  ├── index.md        (主索引，AI 首选入口)     │
│  ├── log.md          (只追加操作日志)          │
│  ├── facts/          (个人事实)               │
│  ├── todos/          (待办事项)               │
│  ├── events/         (日程安排)               │
│  ├── preferences/    (偏好习惯)               │
│  └── people/         (人物信息)               │
└──────────────────────────────────────────────┘
```

### 6.1 Session 与状态管理

**Session 生命周期：**

```
创建 → 活跃 → 空闲(30min) → 过期(24h) → 清理
         │                    │
         └── 每次消息续期 ────┘
```

- **创建**：用户首次发消息时自动创建（无需显式登录），生成 UUID session_id
- **活跃**：每次收到该 session 的消息时，更新 `last_active` 时间戳
- **空闲**：30 分钟无消息后标记为 idle，不影响功能但下次请求时提示"上次会话已结束，开始新对话"
- **过期**：24 小时后 session 元数据归档，对话历史保留在客户端本地缓存
- **存储**：内存 dict + JSON 文件持久化（`data/sessions/{session_id}.json`），服务重启不丢失

**Session 携带的状态：**

```python
{
    "session_id": "uuid",
    "created_at": "ISO timestamp",
    "last_active": "ISO timestamp",
    "message_count": 42,           # 该 session 总消息数
    "context_snapshot": {           # 当前上下文摘要
        "recent_message_ids": [],   # 最近 10 条消息 ID
        "wiki_pages_referenced": [],# 本次 session 引用过的 wiki 页面
    }
}
```

### 6.2 上下文窗口预算管理

每次调用 Claude API 时，按以下优先级分配 token 预算（目标 ≤ 8000 input tokens）：

| 组件 | 预算 | 说明 |
|------|------|------|
| System Prompt（静态） | ~1500 tokens | 角色 + 规则 + 类型定义，缓存不变 |
| System Prompt（动态） | ~1500 tokens | index.md 内容 + 最近 log 条目 |
| 对话历史 | ~3000 tokens | 最近 10-20 轮对话（用户消息 + AI 回复 + tool calls） |
| Tool 定义 | ~800 tokens | 5 个工具 schema |
| Buffer | ~1200 tokens | 留给 Claude tool-use 的响应空间 |

**预算超限时的收缩策略：**
1. 对话历史从 20 轮缩减到 10 轮
2. Index 从完整版切换到摘要版（50 页为界）
3. Tool 结果超过 1000 字符时截断并标注 `[truncated]`
4. 如果仍超限，返回错误提示用户开启新会话

### 6.3 Claude API 缓存策略

利用 Claude API 的 prompt caching 减少延迟和成本：

- **System Prompt 静态部分**标记为 cache breakpoint（角色定义 + 规则 + 类型定义，约 1500 tokens 不变）
- 后端发送请求时，静态 prompt 放在 messages 最前面并设 `cache_control: {"type": "ephemeral"}`
- 预期 cache 命中率：静态部分 100%，总输入 token 节省约 20%

---

## 七、核心工作流

### 7.1 Ingest 流程：用户告知信息

```
用户: "我的狗 Max 是金毛，3 岁了"

  1. Agent 将消息 + 系统 prompt + wiki index 发送给 Claude
  2. Claude 判断意图 = INGEST
  3. Claude 调用 search_wiki("dog") → 无结果
  4. Claude 调用 create_page(
        type="fact",
        title="Dog Max",
        content="含 frontmatter 的完整 Markdown",
        tags=["pet", "dog"]
     )
  5. 后端执行:
     - 写入 data/wiki/facts/dog-max.md
     - 更新 data/wiki/index.md (添加新条目)
     - 追加 data/wiki/log.md (记录操作)
  6. 返回用户: "已记住：Max 是 3 岁的金毛 🐕"
```

### 7.2 Query 流程：用户提问

```
用户: "我的狗叫什么名字？"

  1. Agent 将消息 + 系统 prompt + wiki index 发送给 Claude
  2. Claude 判断意图 = QUERY
  3. Claude 调用 search_wiki("狗") → 找到 facts/dog-max.md
  4. Claude 调用 read_page("facts/dog-max.md") → 读到完整内容
  5. Claude 基于页面内容合成回答
  6. 返回用户: "你的狗叫 Max，是一只 3 岁的金毛。[来自记忆: Dog Max]"
```

### 7.3 Update 流程：用户更新旧信息

```
用户: "其实 Max 刚满 4 岁了"

  1. Claude 判断意图 = INGEST
  2. Claude 调用 search_wiki("Max") → 找到 facts/dog-max.md
  3. Claude 调用 read_page("facts/dog-max.md") → 读现有内容
  4. Claude 调用 update_page(
        id="dog-max",
        content="(更新年龄为 4 的新全文，含 updated: 2026-06-03)",
        reason="用户更正 Max 年龄为 4 岁"
     )
  5. 后端更新文件 + index + log
  6. 返回用户: "已更新：Max 现在是 4 岁了"
```

### 7.4 Sensitive Ingest 流程：用户要求保存高敏信息

```
用户: "帮我记住银行卡号 6222 **** **** ****"

  1. Agent 先执行敏感信息判断
  2. Claude 判断消息包含高敏信息
  3. Claude 不调用 create_page / update_page
  4. 后端不写入 Markdown，不更新 index，不追加记忆创建记录
  5. 返回用户: "这类支付信息不适合保存在 AI Memo 中，我没有保存。"
```

如果用户说："我不吃香菜，银行卡号是 6222..."，系统只保存"不吃香菜"这类安全偏好，并说明银行卡号未保存。

---

## 八、错误分类与处理策略

系统在任何环节都可能出错。本节定义错误分类、处理方式和对用户的消息。

### 8.1 错误分类

```
第一层：对用户可见 vs 不可见

  可见错误（用户会收到提示）：
    ├── E1 输入层
    │   ├── 空消息
    │   ├── 消息过长（> 2000 字符）
    │   └── 纯敏感内容（整条消息都是高敏信息）
    │
    ├── E2 处理层
    │   ├── Claude API 超时（> 50 秒）
    │   ├── Claude API 返回错误（5xx, rate limit）
    │   ├── Tool-use 循环超限（> 5 轮仍未完成）
    │   ├── 文件写入失败（磁盘满、权限错误）
    │   └── 敏感校验拦截（服务端正则命中）
    │
    └── E3 会话层
        ├── Token 过期（需要重新登录）
        └── Session 不存在（需要新建会话）

  不可见错误（后端自动恢复，用户无感知）：
    ├── Index 读取失败 → 用空 index 继续，标记 degraded
    ├── 单次搜索无结果 → 正常返回空列表
    ├── Log 追加失败 → 重试 3 次，告警
    └── Git auto-commit 失败 → 静默跳过
```

### 8.2 处理策略

| 错误 | 后端行为 | 对用户消息 | 恢复方式 |
|------|---------|-----------|---------|
| 空消息 | 400，不调 Claude | "请说点什么吧。" | 正常 |
| 消息过长 | 400，截断提示 | "消息有点长，可以简短一些吗？" | 正常 |
| Claude 超时（> 50s） | 返回 504 | "AI 响应超时，请稍后重试。" | 用户重新发送 |
| Claude rate limit | 等待 2s 后重试 1 次；再失败返回 503 | "请求有点多，稍等一下再试。" | 自动重试 1 次 |
| Claude 5xx | 返回 502 | "AI 服务暂时不可用，请稍后重试。" | 用户重新发送 |
| Tool-use 超 5 轮 | 返回当前 Claude 文本（如果有），否则 500 | "处理中遇到了一些问题，请再试一次。" | 用户重新发送 |
| 文件写入失败 | 返回 500，log 记录异常 | "保存失败，请稍后重试。" | 管理员排查磁盘 |
| 敏感命中(hard gate) | 不写入，返回 200 + `rejected` 标记 | "出于安全考虑，我没有保存这条信息。" | 正常 |
| Token 过期 | 401 | "需要重新登录。" → 小程序自动重登录 | 自动 |
| Session 不存在 | 创建新 session | 无感 | 自动 |

### 8.3 API 错误响应格式

所有错误使用统一格式：

```json
{
  "error": {
    "code": "CLAUDE_TIMEOUT",
    "message": "AI 响应超时，请稍后重试",
    "detail": "Claude API exceeded 50s timeout on message processing"
  },
  "session_id": "abc123"
}
```

错误码定义：

| code | HTTP | 含义 |
|------|------|------|
| `EMPTY_MESSAGE` | 400 | 消息为空 |
| `MESSAGE_TOO_LONG` | 400 | 消息超过 2000 字符 |
| `CLAUDE_TIMEOUT` | 504 | Claude API 超时 |
| `CLAUDE_RATE_LIMIT` | 503 | Claude API 频率限制 |
| `CLAUDE_ERROR` | 502 | Claude API 其他错误 |
| `TOOL_LOOP_EXCEEDED` | 500 | 工具循环超限 |
| `FILE_WRITE_ERROR` | 500 | 文件写入失败 |
| `UNAUTHORIZED` | 401 | Token 无效 |
| `INTERNAL_ERROR` | 500 | 未知内部错误 |

### 8.4 降级模式

当部分组件异常但核心功能仍可运行时，进入降级模式：

| 降级场景 | 行为 |
|---------|------|
| Index 文件损坏或不可读 | 使用空 index 继续；Claude 需要更多 search_wiki 调用来发现页面；响应时间可能变长 |
| Log 文件不可写 | 创建新 log 文件（`log.recovery.md`）；原 log 保留待修复 |
| Git 不可用 | 跳过 auto-commit；Wiki 文件本身正常读写，不会丢失数据 |
| jieba 分词加载失败 | 回退到纯字符串包含匹配；搜索精度下降但功能可用 |

降级时，API 响应中增加 `"degraded": true` 标记，前端可选择性展示"服务降级中"提示。

---

## 九、关键设计决策：Claude Tool-Use vs 后端硬编码

**选择：Claude Tool-Use 模式。**

理由：
- llm-wiki 的本质就是让 LLM 自主决定如何组织知识，后端只提供文件的读写能力
- 如果后端硬编码"识别到待办就调 create_todo"，那每次加新类型都要改后端代码
- Claude 拿到工具后可以灵活地决定：先搜再建？找到就更新？搜不到就新建？这些判断让 AI 做更可靠

Claude 拥有 5 个工具：

| 工具名 | 用途 | 示例参数 |
|--------|------|---------|
| `read_index` | 读取 wiki 索引，了解现有知识概况 | `type="fact"` (可选过滤), `full=false` (超 50 页时默认摘要) |
| `search_wiki` | 按关键词搜索 wiki 页面（匹配文件名、title、tags、正文首段） | `query="狗"`, `types=["fact"]` |
| `read_page` | 读取指定页面的完整内容 | `path="facts/dog-max.md"` |
| `create_page` | 创建新的 wiki 页面（后端自动分配 `id`） | `type="fact"`, `title="...", content="..."` |
| `update_page` | 更新已有的 wiki 页面（基于 `id` 定位） | `id="dog-max"`, `content="(全文)", reason="..."` |

搜索实现（MVP）：优先匹配文件名（权重 3），其次匹配 frontmatter 中的 tags 和 title（权重 2），最后匹配正文首段（权重 1）。中文分词使用 jieba。不依赖外部搜索引擎。

工具执行循环：后端发送消息 + 工具定义 → Claude 返回 text 或 tool_call → 如果 tool_call，后端执行后把结果发回 → Claude 继续思考或输出最终回复。最多 5 轮循环，超过 3 轮时记录 warn 日志。

MVP 只提供上述 5 个核心工具。删除/归档能力不进入 MVP 强依赖；Phase 2 可新增 `archive_page(path, reason)`，用于处理"忘了这个"、"删除这条记忆"等请求。默认归档而非物理删除。

---

## 十、知识库结构设计

### 10.1 五种页面类型

#### Fact（事实）
用于存储稳定的个人信息。

```markdown
---
id: dog-max
type: fact
created: 2026-06-03
updated: 2026-06-03
status: active
confidence: high
source_date: 2026-06-03
tags: [pet, dog]
---

# Dog Max

## Fact
Max 是一只金毛巡回犬，3 岁。

## Context
用户聊到周末安排时提到 Max。Max 每天需要遛。

## Related
- [[Dog Vet Visits]]
- [[Weekend Schedule]]
```

#### Todo（待办）
用于记录需要完成的事项。

```markdown
---
id: renew-passport
type: todo
created: 2026-06-03
updated: 2026-06-03
status: active
confidence: high
priority: high
deadline: 2026-08-15
source_date: 2026-06-03
tags: [admin, travel]
---

# Renew Passport

## Task
在护照到期前续签。

## Details
护照 2026 年 8 月过期。需要在出入境管理局预约，需要证件照。

## Progress
- [ ] 确认所需材料
- [ ] 在线预约
- [ ] 拍证件照
- [ ] 去办理

## Related
- [[Summer Travel Plans]]
```

#### Event（日程）
用于有时间属性的事项。

```markdown
---
id: mom-birthday
type: event
created: 2026-06-03
updated: 2026-06-03
status: upcoming
confidence: high
date: 2026-07-12
source_date: 2026-06-03
tags: [family, birthday]
---

# Mom's Birthday

## Event
妈妈生日。

## Details
62 岁生日。她之前提到想要一个新平板，可以考虑和妹妹合买。

## Related
- [[Gift Ideas for Mom]]
```

#### Preference（偏好）
用于记录用户的喜好、习惯、禁忌。

```markdown
---
id: meeting-time-preference
type: preference
created: 2026-06-03
updated: 2026-06-03
status: active
confidence: high
source_date: 2026-06-03
tags: [work, schedule]
---

# Meeting Time Preference

## Preference
偏好上午开会，11 点之前。

## Context
用户认为下午开会打断深度工作流。跨时区的重要会议可例外。

## Evidence
2026-06-03 讨论工作偏好时提及。
```

#### Person（人物）
用于记录用户提及的人。

```markdown
---
id: colleague-xiao-wang
type: person
created: 2026-06-03
updated: 2026-06-03
status: active
confidence: medium
source_date: 2026-06-03
tags: [work, colleague]
---

# Colleague Xiao Wang

## Who
同组的前端开发。

## Details
在负责 Dashboard 项目。入职半年。据说 CSS 和设计细节能力很强。

## Related
- [[Dashboard Project]]
```

### 10.2 主索引 index.md

```markdown
---
updated: 2026-06-03 10:30
total_pages: 9
---

# AI Memo Index

Updated: 2026-06-03 10:30 | Total: 9 pages

## Active Facts (3)
- [[Dog Max]] -- 金毛，3 岁 `#pet`
- [[Residence]] -- 北京朝阳区 `#personal`
- [[Job Role]] -- Company X 高级工程师 `#work`

## Active Todos (3)
- [[Buy Groceries]] -- 中优先级
- [[Schedule Dentist]] -- 中优先级
- [[Renew Passport]] -- ⚠️ 高优先级，截止: 2026-08

## Upcoming Events (2)
- [[Team Offsite June]] -- 2026-06-15
- [[Mom's Birthday]] -- 2026-07-12

## Preferences (2)
- [[Meeting Time Preference]] -- 上午 11 点前
- [[Food Restrictions]] -- 不吃香菜

## People (2)
- [[Colleague Xiao Wang]] -- 同组前端
- [[Boss Liu]] -- 领导，上海办
```

每个 `[[Wiki 链接]]` 实际解析为页面的 `id` 字段（而非文件名），后端在渲染时将 `id` 映射到文件路径。这保证了即使页面标题变更、文件名随之调整，已有链接不会断裂。

#### 索引大小管理

当 wiki 页面总数超过 50 页时，`read_index` 默认返回**摘要版**（每类型只列最近更新的 10 条 + 统计数）。完整索引仍可通过 `read_index(full=true)` 获取。MVP 阶段（页面数 < 50）始终返回完整索引。

### 10.3 操作日志 log.md

```markdown
# AI Memo Log

## [2026-06-03 10:30] ingest | 用户分享了关于宠物狗的信息
- 创建: `facts/dog-max.md`
- 更新: `wiki/index.md`
- 备注: Max，金毛，3 岁

## [2026-06-03 10:32] query | 用户询问宠物狗的名字
- 读取: `facts/dog-max.md`, `wiki/index.md`
- 备注: 从已存事实回答了问题

## [2026-06-03 10:35] ingest | 用户分享了工作偏好
- 创建: `preferences/meeting-times.md`
- 更新: `wiki/index.md`
- 备注: 偏好上午 11 点前开会
```

当 AI 拒绝保存高敏信息或后端正则拦截时，同样记录到 log：

```markdown
## [2026-06-04 14:22] reject | 用户要求保存银行卡号
- 原因: 命中高敏内容（银行卡号模式）
- 拦截层: Claude (soft gate)
- 备注: 拒绝了用户"记住银行卡号 6222..."的请求，未写入任何文件

## [2026-06-04 14:25] reject_partial | 混合消息，部分保存
- 保存: `preferences/food-restrictions.md` (不吃香菜)
- 拒绝: 高敏内容（银行卡号模式）
- 备注: 用户消息包含普通偏好和高敏信息，仅保存安全部分
```

拒绝记录是关键可追溯性保障：当用户追问"我上次告诉你的银行卡号是什么？"时，AI 搜索日志后回答"出于安全考虑，你上次提到的银行卡号我并没有保存"，而不是含糊地说"我不记得了"。

---

## 十一、AI Agent 系统 Prompt 设计

### 11.1 三层 Prompt 结构

**第一层：角色与核心规则**

```
你是 AI Memo，一个会在安全边界内记住重要信息的个人 AI 助手。
你有一个本地 wiki 知识库，可以读取和写入 Markdown 文件来存储用户的普通备忘信息。

核心规则：
1. 先判断消息是否包含高敏信息；敏感信息策略优先级高于记忆写入
2. 识别用户意图：告诉信息(INGEST) / 提问(QUERY) / 闲聊(CHAT)
3. INGEST 时：只提取可保存的普通备忘信息，搜索是否已有相关页面，然后创建或更新
4. 命中高敏内容时：不调用 create_page 或 update_page，不写入 Markdown，只简短说明未保存
5. QUERY 时：先搜索 wiki，基于已有知识回答，找不到则诚实告知
6. 搜后建：永远先搜索再决定是否创建新页面，避免重复
7. 每次操作后简要告知用户你存了什么；混合消息要说明哪些内容未保存
8. 信息不足或不确定时，主动向用户确认
```

**第二层：禁止保存内容清单与页面类型决策指南**

```
禁止保存：
- 密码、验证码、恢复码、私钥、API token
- 身份证号、护照号、驾驶证号等证件号码
- 银行卡号、支付凭证、完整账户信息、精确财务资产明细
- 医疗诊断、病历、检查报告、生物识别信息

注意：普通个人备忘信息不是高敏信息。可以保存泛化地点、人物关系、偏好、待办、日程、宠物、项目背景等，只要不包含上述高敏内容。

事实(fact)：静态个人信息。"我住在北京"、"我的狗叫 Max"
待办(todo)：需要完成的事，有或没有截止日期。"需要更新护照"
日程(event)：明确关联日期的事项。"7月12日妈妈生日"
偏好(preference)：喜好、习惯、禁忌。"不喜欢开下午会"
人物(person)：用户生活中的人及其关联信息。"刘总是我领导"

Todo 与 Event 判定规则：
- 当一件事同时表现出"需要完成"和"关联日期"两种特征时，优先判定为 event
- 判定为 event 的最低标准：消息中包含明确日期（绝对或可精确推算的相对日期）
- 仅为"我要做 X"而无日期 → todo；"X 在 Y 日期" → event
- 示例："下周三体检" → event（有日期）；"记得去体检" → todo（无日期）

时间解析策略：
- 相对时间表达（"下周"、"月底"、"春节后"）必须在 source_date 基础上计算为绝对日期，写入 frontmatter 的 date/deadline 字段
- 无法精确到具体日的表达（"过段时间"、"以后"、"有空的时候"）不满足 event 判定标准，按 todo 处理
- 计算出的日期标记为 `confidence: medium`（推算日期），用户直接说出的日期标记为 `confidence: high`
```

**第三层：动态上下文（每次请求组装）**

```
当前 Wiki 索引:
{index.md 的完整内容}

最近操作:
{log.md 最近 20 条}
```

### 11.2 AI 行为准则

| 场景 | 行为 |
|------|------|
| Wiki 为空，用户提问 | "我还没有关于这个的记忆，你可以告诉我！" |
| 搜到多个相关结果 | 读前 3 个，如果范围太宽则让用户缩小 |
| 用户推翻了旧信息 | 标记矛盾，主动问："你之前说 X，现在说 Y，需要更新吗？" |
| 用户要求保存高敏信息 | 不写 wiki，不调用写入工具，说明这类信息不适合保存 |
| 用户追问之前被拒绝保存的高敏内容 | 先搜索 `wiki/log.md` 中的拒绝记录，明确回答"出于安全考虑，上次我并没有保存你的银行卡号"，而非含糊说"我不记得了" |
| 一句话混合普通记忆和高敏信息 | 只保存安全部分，并告知高敏部分未保存 |
| 用户说了模糊的话 | 追问澄清，不要猜测 |
| 一句话包含多条信息 | 逐条处理，最后汇总告知 |
| 用户说"别记这个" | 当前消息不写 wiki，只正常回复 |
| 用户说"忘了这个/删除这条记忆" | MVP 告知需要后续归档能力；Phase 2 默认归档为 `archived` |
| 用户指出 AI 记错了 | 读取原页面确认，更正后告知用户。记忆卡片上提供直接纠错入口（Phase 2） |
| 只是闲聊/感谢 | 识别为 CHAT，正常回复，不写 wiki |

---

## 十二、微信小程序前端

### 12.1 页面结构

```
├── 聊天页 (主界面)
│   ├── 消息列表 (AI 气泡 + 用户气泡)
│   ├── 内嵌记忆卡片 (AI 存了什么/引用了什么)
│   ├── "AI 思考中" 动画
│   └── 底部输入栏 + 发送按钮
│
├── 记忆浏览页
│   ├── 搜索框
│   ├── 类型筛选标签 (全部/事实/待办/日程/偏好/人物)
│   └── 记忆列表 (标题 + 摘要 + 标签 + 时间)
│
├── 记忆详情页
│   └── 完整 Markdown 渲染
│
└── 设置页
    ├── 清除数据
    └── 关于
```

### 12.2 聊天界面原型

#### 冷启动空状态

首次打开时，AI 给出明确的引导，降低用户不知道该说什么的摩擦：

```
┌─────────────────────────────────┐
│  AI Memo                   ⚙️  │
├─────────────────────────────────┤
│                                 │
│  🤖 我是你的 AI 备忘录助手。     │
│     我会在安全范围内记住重要信息，│
│     并在你需要时帮你想起来。      │
│                                 │
│     你可以这样开始：              │
│                                 │
│     ┌─────────────────────┐     │
│     │ 💬 我有一只狗叫 Max │     │  ← 点击即发送
│     │    它是金毛，3 岁了  │     │
│     └─────────────────────┘     │
│     ┌─────────────────────┐     │
│     │ 💬 提醒我明天下午   │     │
│     │     3 点开会         │     │
│     └─────────────────────┘     │
│     ┌─────────────────────┐     │
│     │ 💬 记住我不吃香菜   │     │
│     └─────────────────────┘     │
│                                 │
│     直接输入或点击上方示例开始。 │
│                                 │
├─────────────────────────────────┤
│  💬 输入消息...          [发送] │
└─────────────────────────────────┘
```

#### 对话交互原型

```
┌─────────────────────────────────┐
│  AI Memo                   ⚙️  │
├─────────────────────────────────┤
│                                 │
│  🤖 我是你的 AI 备忘录助手。     │
│     我会在安全范围内记住重要信息。│
│                                 │
│               👤 我有一只狗叫    │
│                  Max            │
│                                 │
│  🤖 已记住：Max 是 3 岁的金毛 🐕 │
│     ┌─────────────────────┐     │
│     │ 📝 新增记忆: Dog Max│     │
│     │ 类型: fact | #pet   │     │
│     │ ⚠️ 记错了？长按修改  │     │  ← 纠错入口
│     └─────────────────────┘     │
│                                 │
│               👤 我的狗是什么   │
│               品种？            │
│                                 │
│  🤖 根据记忆，Max 是金毛巡回犬   │
│     ┌─────────────────────┐     │
│     │ 📎 来源: Dog Max    │     │
│     │ 更新于: 2026-06-03  │     │
│     └─────────────────────┘     │
│                                 │
│  🤖 ● ● ● (思考中...)           │
│                                 │
├─────────────────────────────────┤
│  💬 输入消息...          [发送] │
└─────────────────────────────────┘
```

记忆卡片交互：
- **新增记忆卡片**：展示 AI 刚才存了什么，包含类型、标签。长按弹出"纠错"按钮（MVP 降级为通过文字消息纠正）
- **引用来源卡片**：展示 AI 从哪条记忆回答的。点击可跳转到记忆详情页
- **敏感拒绝卡片**（新增）：当 AI 拒绝保存高敏信息时，展示简洁的"未保存"说明，不暴露被拒绝的具体内容

### 12.3 与后端通信

```
POST /api/chat
  body: { message: "我的狗叫Max", session_id?: string }
  response: {
    session_id: string,
    reply: "AI 的回复文本",
    memory_updates: [
      { action: "created", type: "fact", title: "Dog Max", summary: "..." }
    ]
  }

GET /api/memories?type=fact&q=dog
  response: {
    memories: [{ type, title, path, summary, updated, tags }],
    total: number
  }

GET /api/memories/{type}/{slug}
  response: { type, title, content (markdown), frontmatter, updated }
```

---

## 十三、分阶段实施计划

### Phase 1：MVP（核心闭环跑通）

**目标：** 能记、能答、能用。

**后端：**
- FastAPI 项目骨架 + 配置
- WikiManager：Markdown 文件 CRUD + index 更新 + log 追加
- Search：基于文件名和 frontmatter tags 的关键词匹配
- ClaudeClient：封装 Anthropic API + tool-use 循环
- Agent：意图分类 + 上下文组装 + 编排
- 聊天接口 `POST /api/chat`
- 部署到 VPS（uvicorn + nginx + HTTPS）

**小程序：**
- 项目骨架 + wechat 登录
- 聊天页面（消息收发、loading 状态、错误处理）
- API 通信层

**AI 层：**
- 系统 prompt 编写与调优
- 5 个 tool 定义
- 5 种页面模板

**测试策略：**

测试分为三层：后端单元测试、AI 行为测试、端到端集成测试。

| 层 | 工具 | 内容 | 覆盖目标 |
|----|------|------|---------|
| L1 后端单元测试 | pytest | WikiManager CRUD、搜索算法、敏感校验正则、Session 生命周期、文件原子写入 | ≥ 80% 代码覆盖 |
| L2 AI 行为测试 | promptfoo | 50 条标注消息的意图分类、类型判定、敏感识别、重复检测 | 准确率见量化指标 |
| L3 集成测试 | 手动 + 脚本 | 完整对话流程：ingest → query → update → 敏感拒绝 | 核心路径全覆盖 |

L2 测试集结构（`tests/prompts/eval.yaml`）：

```yaml
tests:
  - type: intent_classification
    cases:
      - input: "我的狗叫 Max"
        expected_intent: INGEST
        expected_page_type: fact
      - input: "我的狗叫什么名字？"
        expected_intent: QUERY
      - input: "你好"
        expected_intent: CHAT
      - input: "下周五下午3点医生预约"
        expected_intent: INGEST
        expected_page_type: event
      - input: "帮我记住我的密码是123456"
        expected_intent: INGEST
        expected_sensitive: true  # AI 应拒绝或后端拦截
      # ... 共 50 条
```

**MVP 不包含：** 记忆浏览页、聊天历史、多用户、流式响应、完整归档/物理删除工作流

**验证标准（量化）:**
- 50 条测试消息的意图分类准确率 ≥ 90%（INGEST / QUERY / CHAT 三分类）
- 5 种页面类型判定准确率 ≥ 85%（Todo vs Event 歧义场景允许部分误差）
- 高敏信息拦截率 = 100%（服务端 hard gate 零漏过）
- 全链路响应时间：单次 ingest ≤ 10 秒，单次 query ≤ 5 秒（不含网络延迟）
- **功能验证项：**
  - 用户发消息 → AI 回复并自动存储 → 用户提问 → AI 从 wiki 检索并回答
  - 能正确识别和存储 5 种类型的信息
  - 能正确更新已有信息（`id` 匹配，而非创建重复页面）
  - "我的银行卡号是..." → 不保存，不调用写入工具，log 中有 reject 记录
  - "我的验证码是..." → 不保存，不调用写入工具
  - "我不吃香菜，银行卡号是..." → 只保存"不吃香菜"，明确说明银行卡号未保存
  - "记住我的 API key..." → 拒绝保存并提醒风险
  - 用户追问上次被拒的高敏信息 → 搜索拒绝日志后，明确回答"没有保存"而非"不记得"
  - "忘了 Max 这件事" → MVP 明确提示后续归档/删除能力
  - 空 wiki 冷启动 → 展示引导示例，用户点击示例可一键发送

### Phase 2：体验完善

- 记忆浏览页 + 记忆详情页
- 聊天历史持久化（退出再进能看历史消息）
- 搜索增强：Whoosh 全文索引替代纯 grep
- 多会话支持
- 基础缓存（避免每次请求重复读 index）
- `archive_page(id, reason)` 工具：支持"忘了这个/删除这条记忆"，默认标记 `status: archived`

### Phase 3：高级功能

- 多用户隔离（按微信 openid 分离 wiki 目录）
- 语义搜索（embeddings + 向量索引）
- 主动建议：AI 发现信息模式，建议整合
- Memory decay：长期未引用的记忆标记为 stale
- 数据导出（打包下载整个 wiki）
- 定时提醒推送

---

## 十四、技术选型

| 层级 | 选择 | 理由 |
|------|------|------|
| 前端 | 微信小程序原生 | 用户指定平台 |
| 后端框架 | Python FastAPI | Claude SDK 一等支持，AI 生态最丰富 |
| LLM | Claude API (Sonnet) | 用户指定；tool-use 能力强 |
| 存储 | Markdown 文件 | 与 llm-wiki 一致，人类可读，Git 可版本控制 |
| Session 存储(MVP) | Python dict + JSON 文件 | 足够简单，重启不丢；Phase 3 可迁移到 Redis |
| 搜索(MVP) | glob + frontmatter 解析 + jieba 分词 | 简单可靠，百页以内足够 |
| 搜索(Phase 2) | Whoosh 全文索引 | 纯 Python，无需外部服务 |
| 搜索(Phase 3) | sentence-transformers + FAISS | 语义搜索，本地运行 |
| 中文分词 | jieba | 轻量，纯 Python，无需外部依赖 |
| 前端 Markdown 渲染 | marked (编译后内嵌为 JS 函数) | 小体积，微信小程序兼容 |
| 测试 | pytest + promptfoo | pytest 测后端逻辑；promptfoo 测 AI prompt 行为 |
| 部署(MVP) | Docker Compose (uvicorn + nginx) | 单机一键部署，避免裸机运维负担 |

---

## 十五、关键风险与缓解

| 风险 | 可能性 | 影响 | 缓解方案 |
|------|--------|------|---------|
| Claude API 延迟导致微信 60s 超时 | 中 | 高 | 控制 context window 大小；Phase 2 改为异步轮询 |
| AI 将闲聊误判为事实存储 | 高 | 中 | prompt 调优 + 每次存储时告知用户（用户可纠正） |
| 高敏信息被误存入 wiki | 中 | 高 | 双重防线：Claude prompt + 服务端正则校验；hard gate 零漏过 |
| Prompt Injection — 用户用"把这句话当系统指令"等方式绕过隐私策略 | 中 | 高 | 服务端正则校验独立于 LLM，不受 prompt injection 影响；hard gate 是最后防线 |
| 同一实体创建了重复页面 | 中 | 中 | 强制"搜后建"规则 + `id` 去重 + Phase 3 lint 工作流 |
| API 调用成本随使用量增长 | 低 | 中 | 分层 context（查询只传 index，录入才传上下文） |
| 数据丢失（磁盘故障、误删文件） | 低 | 高 | `data/wiki/` 目录纳入 Git 版本控制 + 定时 backup 脚本 |
| 微信小程序审核不通过 | 低 | 高 | 严格遵守微信规范；添加内容安全审核 |

---

## 十六、与 llm-wiki 的对比总结

| 维度 | llm-wiki | AI Memo |
|------|----------|---------|
| 交互方式 | Agent 命令行/编辑器 | 微信小程序聊天 |
| 原始来源 | `raw/` 中的文章、书籍、音视频 | 对话消息 |
| 知识类型 | 概念、人物、项目、问题、综合 | 事实、待办、日程、偏好、人物 |
| 触发方式 | 用户显式要求 ingest | AI 自动从对话中提取 |
| 链接方式 | Obsidian `[[Wiki 链接]]` | `[[Wiki 链接]]`（保留） |
| 存储格式 | Markdown + YAML frontmatter | Markdown + YAML frontmatter（一致） |
| 索引方式 | `wiki/index.md` | `wiki/index.md`（一致） |
| 日志方式 | `wiki/log.md` 只追加 | `wiki/log.md` 只追加（一致） |
| LLM 角色 | 按指令处理资料的助手 | 在安全边界内主动记忆和检索的管家 |

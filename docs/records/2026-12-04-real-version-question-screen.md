# 2026-12-04：真实缺版本问题限量筛选

记录时间与时区：2026-12-04，Asia/Shanghai。状态：review_complete。操作者：助手。

## 目标和方法

用户授权按[预先写下的计划](../review/2026-12-04-real-version-question-screen-plan.md)做有限筛选；计划在首次检索前写入工作区，但未事先独立提交或封存。按四组查询各最多三个不同 issue，去重最多 12 个，查看原帖、可见上下文及必要评论；无模型、GPU 或候选代码执行。搜索分批运行，后三组曾合并搜索，随后单独搜索确认每组顺序；搜索排序可能变化，以下以单独搜索得到的顺序为准。结果摘要和后续评论可能在判断前暴露，非盲筛。

## 筛选记录

| 查询及顺序 | issue | 判断 |
|---|---|---|
| 1-1 | [debugpy #1893](https://github.com/microsoft/debugpy/issues/1893) | 原正文列 3.14 和降级 3.12.10；虽有追问，不能判缺版本。现有标题是后续修改，正文也可能编辑，历史版本未独立核验。 |
| 1-2 | [YOLOX #1801](https://github.com/Megvii-BaseDetection/YOLOX/issues/1801) | 安装错误；原帖 traceback 的环境路径显示 `python3.12`。后续有人追问、作者称降到 3.9 并同时更改依赖后成功；无法将效果单独归因 Python 版本。 |
| 1-3 | [coveragepy #2082](https://github.com/coveragepy/coveragepy/issues/2082) | 性能报告明确列 Python 3.14.0、coverage 版本。 |
| 2-1 | [Homebrew #3964](https://github.com/Homebrew/brew/issues/3964) | 原帖列 2.7.10 和 3.6.4；问默认命令指向及配置。 |
| 2-2 | [pipx #940](https://github.com/pypa/pipx/issues/940) | 跨平台指定解释器的功能需求，明确以 3.11 为例，非未知运行版本的行为问题。 |
| 2-3 | [AutoGPT #2027](https://github.com/Significant-Gravitas/AutoGPT/issues/2027) | 原帖写文件时报告 `PosixPath` 无 `is_relative_to`，未发现所用 Python 版本；有版本相关线索，但文档不能回答完整故障，见下。 |
| 3-1 | [Python-Markdown #760](https://github.com/Python-Markdown/markdown/issues/760) | 版本支持时间线／维护政策，非当前未知版本导致的具体行为。正文有后续编辑，未核历史修订。 |
| 3-2 | [searxng #5869](https://github.com/searxng/searxng/issues/5869) | 项目对多个 Python 版本的支持政策讨论，非未知版本的具体调用。 |
| 3-3 | [CPython #149328](https://github.com/python/cpython/issues/149328) | 安装管理器用户目录路径问题，原帖说明测试 3.14。 |
| 4-1 | [setup-python #1321](https://github.com/actions/setup-python/issues/1321) | 指定 3.15.0-beta.2 特定构建及平台的问题。 |
| 4-2 | [colcon-uv #13](https://github.com/nzlz/colcon-uv/issues/13) | 原帖给出约束及 3.12+ 的实际行为，问工具是否遵守约束，不是未知版本的 API 行为。 |
| 4-3 | [py-spy #823](https://github.com/benfred/py-spy/issues/823) | 原帖明确 Python 3.14 与 py-spy 0.4.1。 |

共查看 **12 个不同 issue，合格 0，相关但未满足完整条件 1（AutoGPT）**。以搜索结果列表到最后一个选中 issue 为止，跳过 9 个非 issue 页面（第 2、3、4 查询分别 4、4、1），未遇到需计数的重复或打不开的 issue；搜索摘要可能显示其他结果，但不作为已查看 issue。页面为当前可见版本，不保证还原初始发帖字节或隐藏／被编辑内容；关于当时缺失的判断限于所见上下文。该 0/12 是本轮预定范围内结果，不是总体发生率。

## 最接近案例：AutoGPT #2027

**原问题和缺口。** 原发帖描述 AutoGPT 尝试写文件时出现 `PosixPath` 缺少 `is_relative_to` 的错误；未提供 Python 版本，原帖也没有完整调用栈、实际解释器路径或明确的 AutoGPT 提交版本。用户实际需要解决写文件故障，而不是单纯询问该方法在哪个版本存在。当前页面有多名后续参与者，不能把他们的版本或修复直接当作原发帖者的环境或结果。

**候选版本出处。** 研究者选 3.8 与 3.9 作为方法引入前后的受控对照：一名后续评论者讨论 3.8 兼容，另一名评论者链接文档并指出 3.9 新增。原问题没有限定这两版，也可能是其他版本或环境。有人讨论检查实际解释器／容器，另有人报告不同版本仍有同类错误；这支持继续查执行环境，不证明单一原因或给原作者的修复已经成功。

**文档支持。** [Python 3.9 pathlib 文档](https://docs.python.org/3.9/library/pathlib.html#pathlib.PurePath.is_relative_to)说明该方法及其 3.9 新增，并说明具体路径类继承纯路径类；只支持相关 API 可用性的窄命题。尝试打开 `https://docs.python.org/3.8/library/pathlib.html` 及两个 CPython 版本标签的原始文档均被网页工具报告不可访问，因此本轮未完成独立的 3.8 原文核验，不把文档未列出当作行为证明。即使 3.9 方法存在，也不能由文档确定 AutoGPT 此次写文件将成功，不能排除解释器不一致、项目版本及其他原因。原发帖者是否补充版本、升级后是否成功亦未确认。

**决定。** 这是值得保留的真实需求线索，不满足预定入选条件：两版原始文档未完整核查，且所见文档无法为原问的完整故障给出两版明确异答。将原问改写成“标准库方法在 3.8／3.9 是否提供”是研究者构造的窄问题，不能当原帖提出的同一问题。没有构造同答对照；不存在可报告的合格案例。

## 产物、恢复与边界

本阶段只保存本记录、计划和链接／事实概述，没有保存源网页快照或新运行现场；动态页面未来可变，链接本身不能恢复当时字节，来源真实性和引用／再发布许可未独立认证。此前两个 CPython 开发现场仍位于 Git 忽略的 `runs/cpython-version-feasibility-20261204/` 和 `runs/cpython-asyncio-feasibility-20261204/`，恢复和 seal 见[阶段收尾](2026-12-04-software-feasibility-close.md)与[迁移说明](../server-migration.md)；外部备份、迁移和权限仍未核。本轮不读取 380 正文、不覆盖任何运行。模型和 GPU 未使用；IRS 短答合并、多规则采集与旧十题暂停，380 封存，原门禁预算不变。

可选择另行预注册一个更聚焦真实 API 行为的搜索范围，或先审阅此结果；不要把 AutoGPT 的窄 API 题冒充原用户问题。后续任何新范围须单独记录曝光和分母。

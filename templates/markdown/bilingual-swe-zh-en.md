# 林深 / Shen Lin

**后端开发工程师 / Backend Software Engineer**
上海 / Shanghai (Remote / Relocation Open) · +86 138-0000-0192 · shen.lin@example.com · github.com/shenlin-example

---

## 核心技术栈 / Technical Skills

- **语言 / Languages**: Go, TypeScript, Python, SQL
- **后端与存储 / Backend & Storage**: Gin, Node.js (Express), PostgreSQL, Redis, Kafka, gRPC
- **工程与运维 / Infrastructure**: Docker, Kubernetes, GitHub Actions, Prometheus, OpenTelemetry, Linux

---

## 工作经历 / Work Experience

### 星澜云科技 / Xinglan Cloud Tech — 后端开发工程师 (Backend Engineer)
*2023.07 – 至今 (Present) · 上海 / Shanghai*

- **高并发订单与幂等重构 / Order Idempotency & Throughput**: 负责核心交易下单链路，基于 Redis 分布式锁 + 数据库唯一索引重构支付回调幂等机制，将重复扣款工单降至 0，大促峰值 P99 延迟由 480ms 降至 145ms。
  - Re-architected payment webhook idempotency using Redis locks and unique DB constraints; eliminated duplicate-charge incidents and cut peak P99 latency from 480ms to 145ms.
- **异步任务队列治理 / Async Queue Reliability**: 将同步 PDF 导出与通知任务拆入 Kafka 消费者组，增加死信队列与指数退避重试，单日 120K 导出任务成功率由 96.4% 提升至 99.85%。
  - Migrated synchronous PDF export and notification jobs to Kafka consumer groups with DLQ and exponential backoff, raising daily 120K-job success rate from 96.4% to 99.85%.
- **慢查询治理与索引优化 / PostgreSQL Query Tuning**: 排查生产慢日志，合并 6 组冗余联合索引并改写分页游标查询，核心列表接口数据库 CPU 峰值下降 42%。
  - Audited slow query logs, consolidated 6 redundant composite indexes, and replaced offset pagination with keyset cursors, cutting peak DB CPU by 42%.

### 极光数据 / Aurora Data — 后端开发实习生 (Backend Intern)
*2022.07 – 2022.12 · 杭州 / Hangzhou*

- **日志聚合管道 / Log Ingestion Pipeline**: 使用 Go 编写轻量日志采集代理，支持批量压缩与断点续传，单节点吞吐达 18K events/s，带宽占用降低 35%。
  - Built a lightweight Go log ingestion agent with batch compression and checkpointing (18K events/s per node, -35% bandwidth).
- **接口自动化回归 / API Regression Suite**: 为 24 个核心 REST 接口补充隔离测试库集成用例并接入 CI，上线前拦截 9 次数据一致性回归。
  - Added isolated PostgreSQL integration tests for 24 core REST endpoints in CI, catching 9 data-consistency regressions prior to release.

---

## 开源与代表项目 / Selected Projects

### 轻量分布式任务调度器 / MiniCron (Go, PostgreSQL, Redis)
*github.com/shenlin-example/minicron*

- 设计基于时间轮与租约抢占的分布式调度节点，支持节点宕机 10 秒内自动接管、单任务幂等锁与 Web 状态面板；单集群压测支撑 50K 并发定时任务。
- Designed a lease-based distributed scheduler with hashed timing wheels, <10s failover, per-job idempotency locks, and a web dashboard (benchmarked at 50K concurrent scheduled jobs).

---

## 教育背景 / Education

**华东理工大学 / East China University of Science and Technology** — 计算机科学与技术 本科 (B.S. in Computer Science)
*2019.09 – 2023.06* · GPA 3.7/4.0 · 校级一等奖学金 / First-Class Scholarship

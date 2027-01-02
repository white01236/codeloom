# CodeLoom 判题沙箱资源限制方案

> 状态:设计稿 v1(2027-01-02) · 对应代码:`app/judge.py`
> 目标:在引入容器之前,先明确现有隔离的边界与升级路径,保证"学习者提交"与"恶意代码"之间有可信防线。

## 一、现状盘点(L0:单机骨架)

`app/judge.py` 当前已实现的隔离手段:

| 手段 | 实现 | 限制住的攻击 |
|------|------|--------------|
| 时间墙 | `subprocess.run(timeout=4.0)`(编译与运行各 4s) | 死循环、指数复杂度 |
| 输出截断 | stdout/stderr 截 20000 字符 | 无限打印刷屏 |
| 独立临时目录 | `TemporaryDirectory` + `cwd=tmp` | 污染工作目录 |
| 最小环境变量 | `_minimal_env`:只传 PATH/LANG 等 6 项 | 环境变量泄露 |
| Python 隔离模式 | `python -I`(忽略用户 site-packages/环境) | 依赖注入、启动钩子 |

**未限制**——这是本方案要补的口子:

1. **内存**:提交可 `malloc` 到 OOM 拖垮宿主(`[0]*10**9` 即可)。
2. **进程数**:Python/C++ 都能 `fork`/`system`,fork bomb 直接冻结判题机。
3. **文件系统**:可写满磁盘、可读宿主任意 PATH 可及文件(如源码、密钥)。
4. **网络**:可外联扫描,或作为跳板。
5. **权限**:以判题服务同权限运行,逃逸即接管服务。

## 二、威胁模型

学习者代码默认**不可信**。四类典型攻击必须全部被拦截且宿主无损:

```
fork 炸弹        while True: os.fork()            → 进程数配额
内存炸弹         bytearray(2**40)                  → 内存配额
磁盘炸弹         while True: open(f,"w").write(...) → 文件大小 + 磁盘配额
网络探测         socket.connect(...)               → 断网
```

## 三、分级方案(L1 → L3)

### L1:单机进程级限制(跨平台,1~2 天,当前仓库可直接落地)

**Linux/macOS——`resource.setrlimit` + `preexec_fn`**(子进程创建前生效):

| 资源 | 参数 | 建议值 |
|------|------|--------|
| 地址空间 | `RLIMIT_AS` | 256 MiB |
| CPU 时间 | `RLIMIT_CPU` | 5s(略大于时间墙,双保险) |
| 单文件大小 | `RLIMIT_FSIZE` | 8 MiB |
| 子进程数 | `RLIMIT_NPROC` | 64 |
| 打开文件数 | `RLIMIT_NOFILE` | 128 |

超限后进程收到 SIGXCPU/SIGXFSZ/SIGKILL,判题器按"运行错误"分类返回。

**Windows——Job Object**(`ctypes` 调 `CreateJobObject`,无需第三方库):

- `JOB_OBJECT_LIMIT_PROCESS_MEMORY = 256 MiB`
- `JOB_OBJECT_LIMIT_ACTIVE_PROCESS = 64`(进程数上限)
- `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`(判题结束整体收割,防孤儿进程)
- 每个用例进程 `AssignProcessToJobObject` 进同一 Job,超限即整组终止。

**配套补强**(不分平台):
- 判题服务降权运行:专用低权限账户,`PATH` 不含用户目录;
- 静态黑名单预检:`os.system`/`subprocess`/`socket`/`ctypes` 等出现即拒绝提交(误伤可控,题目白名单豁免);
- 磁盘配额:临时目录放独立分区或 `tmpfs`,设 `quota`/容量监控。

### L2:单机容器化(1 周,推荐终点)

每个用例一次 `docker run`,资源四件套 + 断网 + 只读根:

```bash
docker run -i --rm \
  --memory=256m --memory-swap=256m \
  --cpus=0.5 --pids-limit=64 \
  --network=none \
  --read-only \
  --tmpfs /tmp:rw,size=8m,noexec \
  --security-opt=no-new-privileges \
  --ulimit fsize=8388608 --ulimit nproc=64 \
  --cap-drop=ALL \
  -v "$PWD/work:/box:rw" \
  codeloom-judge:py312 \
  python -I /box/solution.py < input.txt
```

- **镜像分语言三份**:`codeloom-judge:py312 / :jdk21 / :gcc13`(预热到本地,编译+运行在容器内);
- `judge.py` 改造点:`_prepare()` 产出容器命令;`TIMEOUT_SECONDS` 映射 `docker run` 外层超时 + `--cpus` 内层 CPU 墙;判题结果解析容器退出码;
- **进阶**:gVisor(runsc)作为运行时,把系统调用再过滤一层,抗内核逃逸;Firecracker microVM 适合多租户生产环境;
- Windows 宿主可跑 Docker Desktop(WSL2 后端),与现有部署兼容。

### L3:判题机池化(远期,Online Judge 规模)

- HTTP 判题 Worker 池(K8s Job / 自研队列),API 服务只投递"提交事件";
- 每题并发用例在同一容器内顺序跑,容器总数 = min(并发提交, 配额);
- 结果回写 Redis/DB,判题机可水平扩容;宿主机器定期重建镜像防残留。

## 四、推荐参数表(汇总)

| 项 | L1 单机 | L2 容器 |
|----|---------|---------|
| 时间墙 | 4s(现状) | 外层 4s + `--cpus=0.5` |
| 内存 | `RLIMIT_AS`/JobObject 256 MiB | `--memory=256m` |
| 进程数 | `RLIMIT_NPROC`/JobObject 64 | `--pids-limit=64` |
| 文件写入 | `RLIMIT_FSIZE` 8 MiB | `--ulimit fsize` + tmpfs 8m |
| 网络 | 黑名单拒绝 socket | `--network=none` |
| 文件系统 | 低权限账户 + 独立临时分区 | `--read-only` + 挂载 work 目录 |

## 五、落地路线图

1. **阶段 1(立即)**:`judge.py` 增加 `_apply_limits()`——Linux 用 `preexec_fn` 设 rlimit,Windows 用 Job Object;新增 `tests/test_sandbox_limits.py` 跑四个攻击样例断言失败且宿主存活。
2. **阶段 2(一周内)**:补 Dockerfile ×3 与 `judge_docker.py` 适配层,环境变量 `CODELOOM_SANDBOX=docker|local` 切换,默认保持 local 以兼容无 Docker 环境。
3. **阶段 3(按需)**:接入判题队列与池化,在线版(当前静态部署)开启 Docker 判题前需先迁移到可运行容器的宿主。

## 六、验收清单(做完必须全绿)

- [ ] `while True: os.fork()` → 60s 内判题返回"运行错误",宿主存活
- [ ] `bytearray(2**40)` → 被 256 MiB 上限杀死,宿主内存无峰值
- [ ] 无限写文件 → 8 MiB 截断,磁盘占用不增长
- [ ] `socket` 外联 → 直接拒绝提交或连接失败
- [ ] 正常 50 题提交回归:184 用例全过,耗时无显著劣化(<20%)

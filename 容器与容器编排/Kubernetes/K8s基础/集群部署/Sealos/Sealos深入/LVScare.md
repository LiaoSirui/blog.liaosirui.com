## LVScare

LVScare 是一款基于 IPVS 技术的轻量级负载均衡和健康检查工具，可以实时监控和管理后端服务，与 Sealos 集成，通过配合 LVScare 的轻量级，0 依赖，高可用的特性，可以非常有效地保证 Kubernetes 集群的稳定性和可靠性，当然也可为其它服务实现高可用，通过命令行或者容器创建 vip。

- <https://github.com/labring/lvscare>

LVScare 通过 IPVS 实时监控后端服务（real servers）的健康状态。如果某个服务变得不可用，LVScare 会立即将其权重设为 0（用于 TCP 优雅终止），并在下一次检查期间从服务列表中移除。服务恢复正常后，LVScare 会自动将其重新加入到服务列表。LVScare 的这种设计使得它具备轻量级，0 依赖，高可用的特性。占用资源少，稳定可靠，类似于 kube-proxy 的实现，可以通过 ipvs 实现的 localLB 保证服务的持续可用。

通过 `sealctl static-pod` 命令生成 LVScare 的配置

```bash
# 通过 `sealctl static-pod` 命令生成 LVScare 的配置
# 并将其放入`/etc/kubernetes/manifests`目录
sealctl static-pod lvscare \
  --vip 10.103.97.2:6443 \
  --name lvscare \
  --image ghcr.nju.edu.cn/labring/lvscare:v5.1.1 \
  --masters 192.168.0.2:6443,192.168.0.3:6443 \
  --interval 5 \
  --mode route
```

当 master 节点有变化时，Sealos 只需重新执行 `sealctl static-pod` 命令即可调整 master 节点，简化了维护静态 Pod 的逻辑。在集群 join 节点之前，需要调用 `sealctl ipvs`（该命令直接调用 LVScare sdk）手动启动 IPVS 规则，维护好 IPVS 集群。节点 join 成功后，Kubernetes 的静态 Pod 就可以接管 IPVS 规则了。

以下是 `lvscare care` 全部参数的表格解析：

| 参数                            | 类型 / 默认值               | 说明                                                         |
| :------------------------------ | :-------------------------- | :----------------------------------------------------------- |
| `--vs`                          | string                      | 虚拟服务地址（VIP），格式 `IP:Port`，如 `10.20.172.236:6443` |
| `--rs`                          | strings                     | 真实后端地址，可多个，格式 `IP:Port`，如 `10.20.172.235:6443` |
| `--mode`                        | string，默认 `route`        | 转发模式：`route` / `link`。同机转发必须用 `link`            |
| `--scheduler`                   | string，默认 `rr`           | IPVS 调度算法，可选 `rr`、`wrr`、`lc` 等                     |
| `-i, --iface`                   | string，默认 `lvscare`      | `link` 模式下创建的 dummy 接口名，行为类似 kube-proxy 的 kube-ipvs0 |
| `--ip`                          | ip                          | `route` 模式下的目标网关 IP，仅与 route 模式配合             |
| `--health-path`                 | string，默认 `/healthz`     | 健康检查 URL 路径                                            |
| `--health-schem`                | string，默认 `https`        | 健康检查协议（注意拼写为 `schem`）                           |
| `--health-insecure-skip-verify` | bool，默认 `true`           | 跳过 TLS 证书校验，适合自签名证书的 API Server               |
| `--health-timeout`              | duration，默认 `10s`        | 单次健康探测超时时间                                         |
| `--interval`                    | durationOrSecond，默认 `0s` | 健康检查间隔。默认 0 表示不循环检查，需显式设置如 `5`        |
| `--health-status`               | ints                        | 额外视为健康的状态码（大于 400 的），默认仅 200 算健康       |
| `--health-req-method`           | string，默认 `GET`          | 健康检查 HTTP 方法                                           |
| `--health-req-body`             | string                      | 健康检查请求体                                               |
| `--health-req-headers`          | stringToString，默认 `[]`   | 健康检查请求头                                               |
| `--masqueradebit`               | int                         | IPTables masquerade 位                                       |
| `-C, --clean`                   | bool                        | 清理已有 IPVS 规则后退出                                     |
| `--run-once`                    | bool                        | 只创建转发规则就退出，不常驻                                 |
| `--logger`                      | string，默认 `INFO`         | 日志级别：`DEBG` / `INFO`                                    |
| `-h, --help`                    | bool                        | 显示帮助                                                     |

## link 模式

VScare 的 route（DR）模式，要求后端真实服务器直接将响应包发回给客户端，而不是经过调度器。这需要后端把 VIP 绑定在自己的 loopback 接口上，并且关闭 ARP 响应，否则回包路径会出问题。若场景是 VIP 和后端都在同一节点，回包根本不需要跨节点转发，route 模式反而会因为 ARP 或路由回环问题导致连接超时。

根据 lvscare 官方文档，如果真实服务器监听在**同一台主机**上，**必须使用 `link` 模式**。link 模式会自动创建 dummy 接口绑定 VIP，并设置必要的 iptables 和 conntrack 规则，让回包路径正确。

例如，真实服务器在同一主机上监听，**必须** 使用 `link` 模式运行，现在启动一些 echoserver 作为真实服务器。

```bash
docker run -p 8081:80 --name echoserver1 -d cilium/echoserver
docker run -p 8082:80 --name echoserver2 -d cilium/echoserver
docker run -p 8083:80 --name echoserver3 -d cilium/echoserver
```

在同一台主机前台运行 lvscare 命令

```bash
lvscare care \
  --vs 169.254.0.1:80 \
  --rs 127.0.0.1:8081 --rs 1.0.0.1:8082 --rs 127.0.0.1:8083 \
  --logger DEBG --health-schem http --health-path / \
  --mode link
```

`link` 模式实际上会自动设置以下规则

```bash
ip link add lvscare type dummy
ip addr add 169.254.0.1/32 dev lvscare

# enable conntrack for ipvs
echo 1 | tee /proc/sys/net/ipv4/vs/conntrack

iptables -t nat -N VIRTUAL-SERVICES
iptables -t nat -A PREROUTING -m comment --comment "virtual service portals" -j VIRTUAL-SERVICES

iptables -t nat -N VIRTUAL-MARK-MASQ
# create ipset
ipset create VIRTUAL-IP hash:ip,port -exist
iptables -t nat -A VIRTUAL-SERVICES -m comment --comment "virtual service ip + port for masquerade purpose" -m set --match-set VIRTUAL-IP dst,dst -j VIRTUAL-MARK-MASQ
# do mark
iptables -t nat -A VIRTUAL-MARK-MASQ -j MARK --set-xmark 0x2/0x2
# do snat at POSTROUTING
iptables -t nat -N VIRTUAL-POSTROUTING
iptables -t nat -A POSTROUTING -m comment --comment "virtual service postrouting rules" -j VIRTUAL-POSTROUTING
iptables -t nat -A VIRTUAL-POSTROUTING -m mark ! --mark 0x2/0x2 -j RETURN
iptables -t nat -A VIRTUAL-POSTROUTING -m comment --comment "virtual service traffic requiring SNAT" -m mark --mark 0x2 -j MASQUERADE

iptables -t nat -A OUTPUT -m comment --comment "virtual service portals" -j VIRTUAL-SERVICES
```


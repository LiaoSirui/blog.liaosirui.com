## 2026.12

本次升级：v1.33.6 -> v1.37.4

（1）升级 containerd 版本到 2.42 后开始升级操作

（2）sealos 用自定义版本、镜像改用自定义版本。注意初始化的 Clusterfile 要添加下后面加入集群的节点，避免升级过程丢失节点。

（3）去掉一些配置

回退下静态 CPU 配置节点避免重启 kubelet 失败

```yaml
    # - name: feature-gates
    #   value: DynamicResourceAllocation=true
    # - name: runtime-config
    #   value: resource.k8s.io/v1beta1=true,resource.k8s.io/v1beta2=true

# 改下配置文件 /var/lib/sealos/data/default/etc/kubeadm-init.yaml
# 改下 /etc/kubernetes/manifests/kube-apiserver.yaml
# 改下 kubectl edit configmap -n kube-system kubeadm-config
# 改下 kubectl edit configmap -n kube-system kubelet-config
```

OIDC 参数会丢失，写入到 kubeadm-config

```yaml
# - --oidc-issuer-url=https://cpaas.dev.alpha-quant.cn/sys-apps/dex-idp
# - --oidc-client-id=dex-idp
# - --oidc-username-claim=name
# - --oidc-username-prefix=-
# - --oidc-groups-claim=groups
data:
  ClusterConfiguration: |
    apiServer:
      extraArgs:
      - name: oidc-issuer-url
        value: "https://cpaas.dev.alpha-quant.cn/sys-apps/dex-idp"
      - name: oidc-client-id
        value: "dex-idp"
      - name: oidc-username-claim
        value: "name"
      - name: oidc-username-prefix
        value: "-"
      - name: oidc-groups-claim
        value: "groups"
```

sealos 本身不支持跳过  coerdns/kube-proxy 的检查，只能注入参数并手动编译：

```bash
--- a/lifecycle/pkg/runtime/kubernetes/upgrade.go
+++ b/lifecycle/pkg/runtime/kubernetes/upgrade.go
@@ -36,8 +36,8 @@ import (
 )

 const (
-       upgradeApplyCmd              = "kubeadm upgrade apply %s --yes --ignore-preflight-errors=SystemVerification,ControlPlaneNodesReady,CreateJob"
-       upgradeApplyCmdNoCertRenewal = "kubeadm upgrade apply %s --certificate-renewal=false --yes --ignore-preflight-errors=SystemVerification,ControlPlaneNodesReady,CreateJob"
+       upgradeApplyCmd              = "kubeadm upgrade apply %s --yes --ignore-preflight-errors=SystemVerification,ControlPlaneNodesReady,CreateJob,CoreDNSUnsupportedPlugins,CoreDNSMigration --skip-phases=addon/coredns,addon/kube-proxy"
+       upgradeApplyCmdNoCertRenewal = "kubeadm upgrade apply %s --certificate-renewal=false --yes --ignore-preflight-errors=SystemVerification,ControlPlaneNodesReady,CreateJob,CoreDNSUnsupportedPlugins,CoreDNSMigration --skip-phases=addon/coredns,addon/kube-proxy"
        upgradeNodeCmd               = "kubeadm upgrade node --skip-phases preflight"
        upgradeNodeCmdNoCertRenewal  = "kubeadm upgrade node --certificate-renewal=false --skip-phases preflight"
        //drainNodeCmd    = "kubectl drain %s --ignore-daemonsets"
```


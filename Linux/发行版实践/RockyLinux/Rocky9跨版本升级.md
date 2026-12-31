Rocky Linux 9 升级至 Rocky Linux 10

前置准备

建议使用 tmux 后台升级

```bash
dnf -y update
reboot
```

卸载旧版本发行包

```bash
rpm -e --nodeps `rpm -qa|grep rocky-release`
rpm -e --nodeps `rpm -qa|grep rocky-gpg-keys`
rpm -e --nodeps `rpm -qa|grep rocky-repos`
```

安装 `rockylinux 10` 发行版包

注:

- 当前最新发行版： `RockyLinux 10.3`
- 官方发行包 [仓库地址](https://download.rockylinux.org/pub/rocky/10.3/BaseOS/x86_64/os/Packages/r/) 以下的文件地址在此网页可找到, 注意包出包的小版本一致

强制安装 Rocky Linux 10.3（`x86_64`）的 GPG 公钥包、发行版标识包和软件源配置包

```bash
rpm -ivh --nodeps --force https://download.rockylinux.org/pub/rocky/10.3/BaseOS/x86_64/os/Packages/r/rocky-gpg-keys-10.3-1.1.el10.noarch.rpm

rpm -ivh --nodeps --force https://download.rockylinux.org/pub/rocky/10.3/BaseOS/x86_64/os/Packages/r/rocky-release-10.3-1.1.el10.noarch.rpm

rpm -ivh --nodeps --force https://download.rockylinux.org/pub/rocky/10.3/BaseOS/x86_64/os/Packages/r/rocky-repos-10.3-1.1.el10.noarch.rpm

# 清理 cache
dnf clean all
```

安装 RockLinux 系统包

```bash
# 如果是阿里云
# rpm -e --justdb --nodeps cloud-init

# 升级 Rocky Linux 10
dnf -y --releasever=10 --allowerasing --best --setopt=deltarpm=false --nogpgcheck distro-sync
```

重建 RPM 数据库索引

```bash
rpm --rebuilddb
```

安装内核/基础环境

```bash
dnf -y install kernel
dnf -y install kernel-core
dnf -y install shim
dnf -y group install minimal-environment 
```

检查内核引导

```bash
# 确认引导目录
# export grubcfg=`find /boot/ -name rocky`

# 备份 / 生成一份新的 GRUB2 启动配置文件
cp -a /boot/grub2/grub.cfg /boot/grub2/grub.cfg.bak.$(date +%F)
grub2-mkconfig -o $grubcfg/grub.cfg

# 重启前检查, 引导的内核是否是 6.12.x
## 查看引导内核(如果是非6.12内核那么需要自己设置)
grubby --default-kernel
# 预期: /boot/vmlinuz-6.12.0-264.29.1.el10_3.x86_64

## 列出 GRUB2 环境变量文件
# grub2-editenv list
```

重启

```bash
reboot
```

等机器重启检查

```bash
cat /etc/os-release
```

## 升级

更新系统小版本到最新版

```bash
dnf -y install epel-release
dnf -y update
reboot
```

卸载旧版本发行包

```bash
rpm -e --nodeps `rpm -qa|grep rocky-release`
rpm -e --nodeps `rpm -qa|grep rocky-gpg-keys`
rpm -e --nodeps `rpm -qa|grep rocky-repos`
```

安装 `rockylinux9` 发行版包

- 当前最新发行版： `RockyLinux 9.9`
- 官方发行包 [仓库地址](https://download.rockylinux.org/pub/rocky/9.9/BaseOS/x86_64/os/Packages/r/) 以下的文件地址在此网页可找到

强制安装 Rocky Linux 9.9（`x86_64`）的 GPG 公钥包、发行版标识包和软件源配置包

```bash
rpm -ivh --nodeps --force https://download.rockylinux.org/pub/rocky/9.9/BaseOS/x86_64/os/Packages/r/rocky-gpg-keys-9.9-1.1.el9.noarch.rpm

rpm -ivh --nodeps --force https://download.rockylinux.org/pub/rocky/9.9/BaseOS/x86_64/os/Packages/r/rocky-release-9.9-1.1.el9.noarch.rpm

rpm -ivh --nodeps --force https://download.rockylinux.org/pub/rocky/9.9/BaseOS/x86_64/os/Packages/r/rocky-repos-9.9-1.1.el9.noarch.rpm

# 清理 cache
dnf clean all
```

安装 RockLinux 系统包

```bash
# 升级 Rocky Linux 9
dnf -y --releasever=9 --allowerasing --setopt=deltarpm=false distro-sync
```

错误处理

- 卸载冲突包
- audit 包安装太久处理

卸载冲突包

```bash
# 如出现以下报错,卸载 conflicts with file from package 后面的包名, 如果没报错接着执行下一步错误：事物测试失败
#    file /usr/share/redhat-logos from install of rocky-logos-86.2-1.el8.x86_64 conflicts with file from package rocky-logos-86.2-1.el8.x86_64

rpm -e --nodeps rocky-logos-86.2-1.el8.x86_64
```

audit 包安装太久处理

```bash
# audit 包安装太久发行卡住了, 新开终端 ssh 也无法连接会出现连接被拒绝错误`connection refused`
# 有耐心的可以多等会, 我用了`ctrl+c`跳过了, 跳过后会继续执行安装，保险起见安装成功后再次执行安装
dnf -y --releasever=9 --allowerasing --setopt=deltarpm=false distro-sync
```

重新安装

```bash
# 卸载完后重新执行下面的命令
dnf clean all
dnf -y --releasever=9 --allowerasing --setopt=deltarpm=false distro-sync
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

dnf -y update

# 重启前检查, 引导的内核是否是 5.14.x
## 查看引导内核(如果是非5.14x内核那么需要自己设置)
grubby --default-kernel
# 预期: /boot/vmlinuz-5.14.0-741.38.1.el9_9.x86_64

## 列出 GRUB2 环境变量文件
# grub2-editenv list
```

清理 el8 模块元数据残留

```bash
dnf module reset -y
	container-tools \
	go-toolset \
	httpd \
	nginx \
	perl \
	perl-IO-Socket-SSL \
	perl-libwww-perl \
	python36 \
	ruby
```

重启

```bash
reboot
```

等机器重启检查

```bash
cat /etc/os-release
```

## 参考资料

- <https://www.rockylinux.cn/notes/strong-rocky-linux-8-sheng-ji-zhi-rocky-linux-9-strong.html>

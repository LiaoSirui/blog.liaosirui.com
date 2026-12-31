## 简介

MySQL Shell 是 MySQL 的高级客户端和代码编辑器。它除了基本的 SQL 功能外，还提供一套使用 Javascript 和 Python 的 API 去管理 MySQL。

能使用它提供的 XDevAPI 操作 MySQL 8.0 提供的关系型数据库和文档数据库，还可以使用 AdminAPI 管理 InnoDB 集群。

## 特点

* 支持使用 Javascript、Python、SQL 三种方式操作数据库
* 支持交互式代码执行
* 批处理代码执行
* AdminAPI 能管理 MySQL 实例、InnoDB 集群、Innodb 副本集、MySQL Cluster、MySQL Router
* XDevAPI 能管理 RDS 和 NOSQL
* 输出格式化
* 日志和调试
* 全局 Session

## MySQL Shell 命令

## 全局对象

在启动 MySQL Shell 可以使用内置的全局对象，分别使：

* dba 管理 MySQL 实例、集群、副本集
* mysql 管理传统 SQL 模式
* mysqlx 管理 X 协议支持 RDS 和 NoSQL
* shell 提供访问各种 MySQL Shell 函数

  * shell.option 管理 MySQL Shell 配置
  * shell.reports 管理用户定义的 MySQL Shell 配置
* util 工具包
* cluster InnoDB
* rs 副本集
* db 可用在全球建立了会话使用 X 协议连接指定一个默认的数据库和模式的代表。

## 启动 MySQL Shell

使用 `mysqlsh` 启动 MySQL Shell，例如：

```markdown
> mysqlsh
```

通过 X Protocol 连接 MySQL 服务器

```css
> mysqlsh --mysqlx -u root -h localhost -P 33060
```

使用传统模式连接 MySQL 服务器

```bash
> mysqlsh --uri mysql://user@localhost:3306
> mysqlsh mysql://user@localhost:3306
> mysqlsh --mysql --uri user@localhost:3306
```

启动 MySQL Shell 后连接 MySQL 服务器

```bash
mysql-js> \connect mysqlx://user@localhost:33060
mysql-js> \connect --mysqlx user@localhost:33060
mysql-js> shell.connect('mysqlx://user@localhost:33060')
mysql-js> shell.connect( {scheme:'mysqlx', user:'*user*', host:'localhost', port:33060} )
```

### 在 Javascript 和 Python 模式中使用脚本对象

### 全局对象

在 JS 和 PY 模式下可以使用 `mysqlx` 和 `mysql` 对象。
使用 `getSession` 函数可以获取一个 session 对象，例如：

```ini
mysql-js> var s1 = mysqlx.getSession('user@localhost:33060', 'password')
mysql-js> var s2 = mysql.getClassicSession('user@localhost:33060', 'password')
mysql-js> var s3 = shell.open_session('mysqlx://user@localhost:33060?compression=required', 'password')
```
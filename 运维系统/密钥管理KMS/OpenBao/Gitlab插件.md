启动 OpenBao

```yaml
x-extras: &extras
  restart: unless-stopped
  networks:
    - public
  logging:
    driver: "json-file"
    options:
      max-size: "1m"
      max-file: "1"

networks:
  public:
    name: public
    external: true

services:
  openbao:
    image: ghcr.io/openbao/openbao:2.7.3
    container_name: openbao
    ports:
      - "8200:8200"
    volumes:
      - ./plugins:/openbao/plugins:ro # 挂载包含插件二进制文件的目录
    environment:
      BAO_ADDR: "http://127.0.0.1:8200"
      BAO_DEV_ROOT_TOKEN_ID: dev-only-token
      BAO_DEV_LISTEN_ADDRESS: 0.0.0.0:8200
    command:
      - "server"
      - "-dev"
      - "-dev-plugin-dir=/openbao/plugins" # 指定插件目录
    cap_add:
      - IPC_LOCK
    <<: *extras

```

注册插件 <https://github.com/ilijamt/vault-plugin-secrets-gitlab>

```bash
# 计算 SHA256 校验和并注册插件
SHA256=$(sha256sum /openbao/plugins/vault-plugin-secrets-gitlab | cut -d' ' -f1)
bao plugin register -sha256=$SHA256 secret vault-plugin-secrets-gitlab

# 启用 secrets engine
bao secrets enable -path=gitlab vault-plugin-secrets-gitlab
```

需要先提供一个拥有足够权限的管理员或 Service Account PAT 给 OpenBao，该插件支持自动轮转其自身使用的配置令牌：

```bash
bao write gitlab/config/default \
  base_url=https://gitlab.example.com \
  token=gitlab-super-secret-token \
  auto_rotate_token=true \
  auto_rotate_before=48h \
  type=self-managed

bao read gitlab/config/default
```

`auto_rotate_token=true`：OpenBao 会在配置令牌过期前（如 `48h`）自动调用 GitLab API 刷新该根令牌并更新自身配置，无需人工干预。

为业务系统创建一个角色（Role），指定令牌类型、权限范围（Scopes）和有效期（TTL）：

```bash
bao write gitlab/roles/personal \
  name='{{ .role_name }}-{{ .token_type }}-{{ randHexString 4 }}' \
  path=username \
  scopes="read_repository" \
  token_type=personal \
  ttl=48h

bao read gitlab/token/personal/username
```

使用方式：业务方或 CI/CD 只需执行 `bao read gitlab/token/personal/username`，即可获得一个全新的 PAT；当 `ttl` 到期后，OpenBao 或 GitLab 会自动将其吊销。
HashiCorp Vault 的分支：OpenBao 最初是 HashiCorp 旗下知名开源项目 HashiCorp Vault 的开源代码分支（Fork）。

```yaml
services:
  openbao-dev:
    image: ghcr.io/openbao/openbao:2.7.3
    container_name: openbao-dev
    command: ["server", "-dev"]
    ports:
      - "8200:8200"
    cap_add:
      - IPC_LOCK
    environment:
      BAO_DEV_ROOT_TOKEN_ID: dev-only-token
      BAO_DEV_LISTEN_ADDRESS: 0.0.0.0:8200
```

## PrometheusAlert

项目列表：

- <https://github.com/feiyu563/PrometheusAlert>

## 告警信息结构体

告警信息，其结构如下

```json
{
    "receiver":"webhook",
    "status":"firing",
    "alerts":[
        {
            "status":"firing",
            "labels":{
                "alertname":"Nacos Down",
                "instance":"localhost:8848",
                "job":"nacos",
                "severity":"emergency",
                "target":"nacos"
            },
            "annotations":{
                "description":"description",
                "summary":"localhost:8848 已停止运行超过 1 分钟！"
            },
            "startsAt":"2021-09-22T02:23:24.38636357Z",
            "endsAt":"0001-01-01T00:00:00Z",
            "generatorURL":"http://DESKTOP-GQBQ1GQ:9090/graph?g0.expr=up%7Bjob%3D%22nacos%22%7D+%3D%3D+0\u0026g0.tab=1",
            "fingerprint":"451c9ca7ae1697e6"
        }
    ],
    "groupLabels":{
        "target":"nacos"
    },
    "commonLabels":{
        "alertname":"Nacos Down",
        "instance":"localhost:8848",
        "job":"nacos",
        "severity":"emergency",
        "target":"nacos"
    },
    "commonAnnotations":{
        "description":"description",
        "summary":"localhost:8848 已停止运行超过 1 分钟！"
    },
    "externalURL":"http://DESKTOP-GQBQ1GQ:9093",
    "version":"4",
    "groupKey":"{}:{target=\"nacos\"}",
    "truncatedAlerts":0
}

```

可以使用的预置变量参数说明如下：

| 参数                  | 说明                                                         |
| --------------------- | ------------------------------------------------------------ |
| alarmId               | 原始告警 ID。                                                |
| alerts                | 原始告警事件，类型 `List<Alert>`。                           |
| alerts.annotations    | 原始告警的注释，类型 `Map<String, String>`。                 |
| alerts.endsAt         | 原始告警的结束时间。结束时间=告警发生时间+恢复时长           |
| alerts.startsAt       | 原始告警的发生时间。                                         |
| alerts.fingerprint    | 原始告警指纹标识，同一组标签的告警其指纹相同。               |
| alerts.labels         | 原始告警的标签。                                             |
| alerts.status         | 原始告警状态：firing：正触发；resolved：已恢复               |
| commonAnnotations     | 一组原始告警中相同的注释。                                   |
| commonLabels          | 一组原始告警中相同的标签。                                   |
| groupLabels           | 分组标签，根据通知策略中的分组条件设置的标签进行分组。       |
| status                | 告警组状态：firing：正触发 resolved：已恢复                   |
| level（需要自己定义） | 告警等级：veryCritical：P0；critical：P1；error：P2；warning：P3；page：P4 |


### API 发送信息

示例发送

```python
"""
Refer: https://github.com/prometheus/alertmanager/blob/v0.32.0/docs/configuration.md#webhook_config
"""

from datetime import datetime

import requests

access_token = "YOUR_TOKEN"

url = (
    "https://prometheus-alert.alpha-quant.tech/prometheusalert?"
    "type=wx&tpl=prom-wx"
    f"&wxurl=https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key={access_token}"
)

labels = {
    "alertname": "测试告警",
    "instance": "localhost:8848",
    "job": "test-job",
    "severity": "veryCritical",
}

annotations = {
    "description": "测试告警详情 description",
    "summary": "测试告警详情 summary",
}

payload = {
    "version": "4",
    # groupKey: key identifying the group of alerts (e.g. to deduplicate)
    "groupKey": "{}:" + str(labels),
    "status": "firing",
    "receiver": "webhook",
    "alerts": [
        {
            "status": "firing",
            "labels": labels,
            "annotations": annotations,
            "startsAt": f"{datetime.now().isoformat()}",
            "endsAt": "0001-01-01T00:00:00Z",
            "fingerprint": "451c9ca7ae1697e6",
        }
    ],
    "groupLabels": labels,
    "commonLabels": labels,
    "commonAnnotations": annotations,
    # externalURL: backlink to the AlertManager or Grafana.
    "externalURL": "https://cpaas.alpha-quant.tech/sys-apps/grafana/alerting/groups?alertState=active",
    "truncatedAlerts": 0,
}

response = requests.request(
    "POST",
    url,
    headers={"Content-Type": "application/json"},
    json=payload,
    verify=False,
    timeout=10,
)
print(response.text)

```

### 模板

- 钉钉模板

```tpl
{{ range $k,$v:=.alerts -}}
{{- if eq $v.status "resolved" -}}
### [Prometheus恢复信息]({{$v.generatorURL}})

##### <font color="#02b340">告警名称</font>：{{$v.labels.alertname}}
##### <font color="#02b340">告警级别</font>：{{$v.labels.severity}}
##### <font color="#02b340">触发时间</font>：{{GetCSTtime $v.startsAt}}
##### <font color="#02b340">结束时间</font>：{{GetCSTtime $v.endsAt}}
##### <font color="#02b340">主机名称</font>：{{$v.labels.instance}} {{$v.labels.nodename}} {{$v.labels.hostname}}
##### <font color="#02b340">告警内容：**{{$v.annotations.summary}}**</font>

{{ else }}
### [Prometheus告警信息]({{$v.generatorURL}})

##### <font color="#FF0000">告警名称</font>：{{$v.labels.alertname}}
##### <font color="#FF0000">告警级别</font>：{{$v.labels.severity}}
##### <font color="#FF0000">触发时间</font>：{{GetCSTtime $v.startsAt}}
##### <font color="#FF0000">主机名称</font>：{{$v.labels.instance}} {{$v.labels.nodename}} {{$v.labels.hostname}}
##### <font color="#FF0000">告警内容：**{{$v.annotations.summary}}**</font>

**{{ $v.annotations.description }}**
{{- end -}}
{{- end }}

```

- 企业微信

```
{{ range $k,$v:=.alerts -}}
{{- if eq $v.status "resolved" -}}
[PROMETHEUS-恢复信息]({{$v.generatorURL}})

> <font color="info">告警名称:</font> {{$v.labels.alertname}}
> <font color="info">告警级别:</font> {{$v.labels.severity}}
> <font color="info">触发时间:</font> {{GetCSTtime $v.startsAt}}
> <font color="info">结束时间:</font> {{GetCSTtime $v.endsAt}}
> <font color="info">主机名称:</font> {{$v.labels.instance}} {{$v.labels.nodename}} {{$v.labels.hostname}}
> <font color="info">**{{$v.annotations.description}}**</font>

{{- else -}}

[PROMETHEUS-告警信息]({{$v.generatorURL}})

> <font color="warning">告警名称:</font> {{$v.labels.alertname}}
> <font color="warning">告警级别:</font> {{$v.labels.severity}}
> <font color="warning">开始时间:</font> {{GetCSTtime $v.startsAt}}
> <font color="warning">主机名称:</font> {{$v.labels.instance}} {{$v.labels.nodename}} {{$v.labels.hostname}}
> <font color="warning">**{{$v.annotations.description}}**</font>

**{{ $v.annotations.description }}**

{{- end -}}
{{- end }}

```


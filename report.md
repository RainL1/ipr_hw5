# Отчет по ДЗ 5

Я нарешал на **10**

## 4. Готовый инструмент на localhost

Сначала из starter запустил сервер

```bash
.venv/bin/python server.py --host 127.0.0.1 --port 8000
```

Также сделал запрос на инициализацию

```bash
curl -i -X POST http://127.0.0.1:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"rain","version":"1.0"}}}'
```

```text
HTTP/1.1 200 OK
date: Thu, 17 Dec 2026 17:37:13 GMT
server: uvicorn
content-type: application/json
content-length: 275

{"jsonrpc":"2.0","id":1,"result":{"capabilities":{"prompts":{"listChanged":false},"resources":{"listChanged":false,"subscribe":false},"tools":{"listChanged":false}},"protocolVersion":"2025-11-25","serverInfo":{"name":"Клубное расписание","version":"0.1.0"}}}
```

Сервер вернул версию протокола 2025-11-25.

Потом отправил notifications/initialized.

```bash
curl -i -X POST http://127.0.0.1:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H 'MCP-Protocol-Version: 2025-11-25' \
  -d '{"jsonrpc":"2.0","method":"notifications/initialized"}'
```

```text
HTTP/1.1 202 Accepted
date: Thu, 17 Dec 2026 17:37:13 GMT
server: uvicorn
content-type: application/json
content-length: 0
```

Ну и получил 202 и пустой ответ. Посмотрю на тулзы

```bash
curl -i -X POST http://127.0.0.1:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H 'MCP-Protocol-Version: 2025-11-25' \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'
```

```text
HTTP/1.1 200 OK
date: Thu, 17 Dec 2026 17:37:13 GMT
server: uvicorn
content-type: application/json
content-length: 334

{"jsonrpc":"2.0","id":2,"result":{"tools":[{"description":"Проверить связь с сервером","inputSchema":{"properties":{},"type":"object","title":"pingArguments"},"name":"ping","outputSchema":{"properties":{"result":{"title":"Result","type":"string"}},"required":["result"],"type":"object","title":"pingOutput"}}]}}
```

В inputSchema у ping пустой properties, поэтому вызвал его без аргументов.

```bash
curl -i -X POST http://127.0.0.1:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H 'MCP-Protocol-Version: 2025-11-25' \
  -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"ping","arguments":{}}}'
```

```text
HTTP/1.1 200 OK
date: Thu, 17 Dec 2026 17:37:13 GMT
server: uvicorn
content-type: application/json
content-length: 131

{"jsonrpc":"2.0","id":3,"result":{"content":[{"text":"pong","type":"text"}],"isError":false,"structuredContent":{"result":"pong"}}}
```

Получил pong, кайфы.

## 6. Поиск аудитории на localhost

Расписание лежит в schedule.json. Я в тупую прохожусь по всем клубам и чекаю, совпадает ли club_id.

Саму функцию написал в [tools.py](starter/tools.py), в [server.py](starter/server.py) импортнул ее так же, как ping.

Запустил тесты

```bash
.venv/bin/python -m unittest discover -s tests -v
```

```text
test_all_clubs (test_lookup.LookupTests.test_all_clubs) ... ok
test_lookup_is_case_sensitive (test_lookup.LookupTests.test_lookup_is_case_sensitive) ... ok
test_unknown_club (test_lookup.LookupTests.test_unknown_club) ... ok
test_ping (test_ping.PingTests.test_ping) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.000s

OK
lookup_club_room orbit Б-204
lookup_club_room rook А-112
lookup_club_room prism В-305
lookup_club_room ORBIT Клуб не найден
lookup_club_room missing Клуб не найден
```

Тесты вызывают саму функцию, так что я еще перезапустил сервер, повторил первые два запроса и посмотрел, что теперь лежит в списке инструментов.

```bash
curl -i -X POST http://127.0.0.1:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H 'MCP-Protocol-Version: 2025-11-25' \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'
```

```text
HTTP/1.1 200 OK
date: Thu, 17 Dec 2026 17:37:14 GMT
server: uvicorn
content-type: application/json
content-length: 767

{"jsonrpc":"2.0","id":2,"result":{"tools":[{"description":"Проверить связь с сервером","inputSchema":{"properties":{},"type":"object","title":"pingArguments"},"name":"ping","outputSchema":{"properties":{"result":{"title":"Result","type":"string"}},"required":["result"],"type":"object","title":"pingOutput"}},{"description":"Найти аудиторию клуба по точному идентификатору","inputSchema":{"properties":{"club_id":{"title":"Club Id","type":"string"}},"required":["club_id"],"type":"object","title":"lookup_club_roomArguments"},"name":"lookup_club_room","outputSchema":{"properties":{"result":{"title":"Result","type":"string"}},"required":["result"],"type":"object","title":"lookup_club_roomOutput"}}]}}
```

Теперь есть и lookup_club_room. Ему нужно передать одну строчку club_id. Посмотрю, что он вернет для orbit.

```bash
curl -i -X POST http://127.0.0.1:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H 'MCP-Protocol-Version: 2025-11-25' \
  -d '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"lookup_club_room","arguments":{"club_id":"orbit"}}}'
```

```text
HTTP/1.1 200 OK
date: Thu, 17 Dec 2026 17:37:14 GMT
server: uvicorn
content-type: application/json
content-length: 135

{"jsonrpc":"2.0","id":4,"result":{"content":[{"text":"Б-204","type":"text"}],"isError":false,"structuredContent":{"result":"Б-204"}}}
```

А теперь поменяю на ORBIT.

```bash
curl -i -X POST http://127.0.0.1:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H 'MCP-Protocol-Version: 2025-11-25' \
  -d '{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"lookup_club_room","arguments":{"club_id":"ORBIT"}}}'
```

```text
HTTP/1.1 200 OK
date: Thu, 17 Dec 2026 17:37:14 GMT
server: uvicorn
content-type: application/json
content-length: 175

{"jsonrpc":"2.0","id":5,"result":{"content":[{"text":"Клуб не найден","type":"text"}],"isError":false,"structuredContent":{"result":"Клуб не найден"}}}
```

У меня в расписании есть только orbit, поэтому для ORBIT получил Клуб не найден. В обоих случаях isError false типо все норм функа выполнилась ровно так, как должна была, без raise'ов.

## 8. Контейнер на ВМ

У меня уже есть своя виртуалка на убунте, на ней и запустил сервер. Закинул туда файлы из starter и собрал образ

```bash
cd starter
docker build --network=host -t clubs .
docker run -d --rm --name clubs -p 127.0.0.1:8000:8000 clubs
```

Проверил запуск контрейнера и там же на виртуалке повторил запросы

```text
docker ps
CONTAINER ID   IMAGE     COMMAND                  CREATED          STATUS          PORTS                      NAMES
a6e54d423706   clubs     "python -u server.py…"   45 seconds ago   Up 45 seconds   127.0.0.1:8000->8000/tcp   clubs
curl -si -X POST http://127.0.0.1:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"rain","version":"1.0"}}}'; echo
HTTP/1.1 200 OK
date: Sat, 19 Dec 2026 13:31:47 GMT
server: uvicorn
content-type: application/json
content-length: 275

{"jsonrpc":"2.0","id":1,"result":{"capabilities":{"prompts":{"listChanged":false},"resources":{"listChanged":false,"subscribe":false},"tools":{"listChanged":false}},"protocolVersion":"2025-11-25","serverInfo":{"name":"Клубное расписание","version":"0.1.0"}}}
curl -si -X POST http://127.0.0.1:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H 'MCP-Protocol-Version: 2025-11-25' \
  -d '{"jsonrpc":"2.0","method":"notifications/initialized"}'; echo
HTTP/1.1 202 Accepted
date: Sat, 19 Dec 2026 13:31:47 GMT
server: uvicorn
content-type: application/json
content-length: 0


curl -si -X POST http://127.0.0.1:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H 'MCP-Protocol-Version: 2025-11-25' \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'; echo
HTTP/1.1 200 OK
date: Sat, 19 Dec 2026 13:31:47 GMT
server: uvicorn
content-type: application/json
content-length: 767

{"jsonrpc":"2.0","id":2,"result":{"tools":[{"description":"Проверить связь с сервером","inputSchema":{"properties":{},"type":"object","title":"pingArguments"},"name":"ping","outputSchema":{"properties":{"result":{"title":"Result","type":"string"}},"required":["result"],"type":"object","title":"pingOutput"}},{"description":"Найти аудиторию клуба по точному идентификатору","inputSchema":{"properties":{"club_id":{"title":"Club Id","type":"string"}},"required":["club_id"],"type":"object","title":"lookup_club_roomArguments"},"name":"lookup_club_room","outputSchema":{"properties":{"result":{"title":"Result","type":"string"}},"required":["result"],"type":"object","title":"lookup_club_roomOutput"}}]}}
curl -si -X POST http://127.0.0.1:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H 'MCP-Protocol-Version: 2025-11-25' \
  -d '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"lookup_club_room","arguments":{"club_id":"orbit"}}}'; echo
HTTP/1.1 200 OK
date: Sat, 19 Dec 2026 13:31:47 GMT
server: uvicorn
content-type: application/json
content-length: 135

{"jsonrpc":"2.0","id":4,"result":{"content":[{"text":"Б-204","type":"text"}],"isError":false,"structuredContent":{"result":"Б-204"}}}
```

Опять получил Б-204.

## 10. Вопрос ассистенту

Взял Алису в режиме действуй. У меня на этой же виртуалке уже был запущен nginx, так что я просто добавил в конфиг nginx еще один путь

```nginx
location = /hw5/mcp {
    proxy_set_header MCP-Protocol-Version 2025-11-25;
    proxy_pass http://127.0.0.1:8000/mcp;
}
```

В proxy_set_header указал ту же версию протокола, что и в первом пункте. Проверил и применил конфиг

```bash
nginx -t && systemctl reload nginx
```

В Алисе у меня плагин «Аудитории клубов». В настройках оставил Streamable HTTP и поменял адрес на https://prainl.baselinux.net/hw5/mcp.

Вот что получилось в чате

![Диалог с Алисой в режиме действуй](alice.jpg)

В чате аргументов не видно, так что я добавил в функцию обычный print. После ответа Алисы глянул docker logs clubs. Вот строка с ее вызовом

```text
lookup_club_room orbit Б-204
```

Алиса передала orbit, получила Б-204 и мне ответила то же самое. Все хорошо, можно радоваться жизни ;)

# CURL examples for TaskTracker API

Базовый адрес (по умолчанию):

-   `http://127.0.0.1:8000`

> Примечание про кириллицу в query-параметрах (`q=лабу`): используйте `--data-urlencode`, иначе сервер может отвечать `Invalid HTTP request received`.

---

## 0) Healthcheck

```bash
curl -s http://127.0.0.1:8000/health
```

---

## 1) Регистрация

```bash
curl -s -X POST "http://127.0.0.1:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"secret123"}'
```

---

## 2) Логин → получить токен (JWT)

```bash
curl -s -X POST "http://127.0.0.1:8000/auth/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=secret123"
```

### Сохранить токен в переменную (bash/zsh)

```bash
TOKEN=$(curl -s -X POST "http://127.0.0.1:8000/auth/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=secret123" | \
  python -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

echo "$TOKEN"
```

### Сохранить токен в переменную (PowerShell)

```powershell
$resp = curl -s -X POST "http://127.0.0.1:8000/auth/token" `
  -H "Content-Type: application/x-www-form-urlencoded" `
  -d "username=user@example.com&password=secret123"
$TOKEN = ( $resp | ConvertFrom-Json ).access_token
$TOKEN
```

---

## 3) Создать задачу

```bash
curl -s -X POST "http://127.0.0.1:8000/tasks" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Сделать лабу","description":"FastAPI + Postgres","due_date":"2025-12-21"}'
```

---

## 4) Получить список задач (без фильтров)

```bash
curl -s "http://127.0.0.1:8000/tasks" \
  -H "Authorization: Bearer $TOKEN"
```

---

## 5) Фильтрация задач

### 5.1) По статусу

```bash
curl -s "http://127.0.0.1:8000/tasks?status=done" \
  -H "Authorization: Bearer $TOKEN"
```

### 5.2) Поиск по title (ASCII)

```bash
curl -sG "http://127.0.0.1:8000/tasks" \
  --data-urlencode "q=demo" \
  -H "Authorization: Bearer $TOKEN"
```

### 5.3) Поиск по title (кириллица) — ПРАВИЛЬНО

```bash
curl -sG "http://127.0.0.1:8000/tasks" \
  --data-urlencode "q=лабу" \
  -H "Authorization: Bearer $TOKEN"
```

### 5.4) Диапазон due_date

```bash
curl -s "http://127.0.0.1:8000/tasks?due_from=2025-12-01&due_to=2025-12-31" \
  -H "Authorization: Bearer $TOKEN"
```

### 5.5) Пагинация

```bash
curl -s "http://127.0.0.1:8000/tasks?limit=10&offset=0" \
  -H "Authorization: Bearer $TOKEN"
```

### 5.6) Комбинация фильтров (пример)

```bash
curl -sG "http://127.0.0.1:8000/tasks" \
  --data-urlencode "q=лабу" \
  --data-urlencode "status=in_progress" \
  --data-urlencode "due_from=2025-12-01" \
  --data-urlencode "due_to=2025-12-31" \
  --data-urlencode "limit=50" \
  --data-urlencode "offset=0" \
  -H "Authorization: Bearer $TOKEN"
```

---

## 6) Получить задачу по id

### 6.1) Достать любой task_id из списка (bash/zsh)

```bash
TASK_ID=$(curl -s "http://127.0.0.1:8000/tasks" \
  -H "Authorization: Bearer $TOKEN" | \
  python -c "import sys,json; data=json.load(sys.stdin); print(data[0]['id'] if data else '')")

echo "$TASK_ID"
```

### 6.2) Получить задачу

```bash
curl -s "http://127.0.0.1:8000/tasks/$TASK_ID" \
  -H "Authorization: Bearer $TOKEN"
```

---

## 7) Частично обновить задачу (PATCH)

### 7.1) Обновить title

```bash
curl -s -X PATCH "http://127.0.0.1:8000/tasks/$TASK_ID" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Сделать лабу (финал)"}'
```

### 7.2) Очистить description (установить null)

```bash
curl -s -X PATCH "http://127.0.0.1:8000/tasks/$TASK_ID" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"description": null}'
```

### 7.3) Обновить due_date

```bash
curl -s -X PATCH "http://127.0.0.1:8000/tasks/$TASK_ID" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"due_date":"2025-12-25"}'
```

---

## 8) Сменить статус задачи

```bash
curl -s -X PATCH "http://127.0.0.1:8000/tasks/$TASK_ID/status" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"status":"in_progress"}'
```

Допустимые статусы: `new`, `in_progress`, `done`, `canceled`.

---

## 9) Удалить задачу

```bash
curl -i -X DELETE "http://127.0.0.1:8000/tasks/$TASK_ID" \
  -H "Authorization: Bearer $TOKEN"
```

Ожидаемо: `204 No Content`.

---

## 10) Аналитика (pandas)

### 10.1) JSON-сводка

```bash
curl -s "http://127.0.0.1:8000/analytics/summary" \
  -H "Authorization: Bearer $TOKEN"
```

### 10.2) PNG-график (сохранить в файл)

```bash
curl -s "http://127.0.0.1:8000/analytics/status-plot.png" \
  -H "Authorization: Bearer $TOKEN" \
  -o status-plot.png
```

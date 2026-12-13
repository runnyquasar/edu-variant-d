# EdTech — Вариант D. Подтверждения

Ты отвечаешь за сервис **«Подтверждения»**. Твоя задача — реализовать метод `POST /confirmations`.

**Важно:** твой клиент запускает **первый шаг** цепочки. Ты вызываешь сервис A.

## Требования

- **D-1.** Тело: applicationId, applicationStatus — строки.
- **D-2.** При REGISTERED → 201, confirmationId + applicationId + status = CONFIRMED.
- **D-3.** При другом статусе → 422.
- **D-4.** Пустой applicationId или некорректная структура → 422.
- **D-5.** X-Trace-Id обязателен в заголовке.

## Запуск

```bash
docker compose up --build -d
curl http://localhost:8084/healthz
python run_scenario.py --case happy
```

## Интеграция: полный прогон через ngrok

Когда все 4 команды готовы, обменяйтесь ngrok URL:

| Команда | Порт | Вызывает | Получает вызов от |
|---------|------|----------|-------------------|
| A (каталог) | 8081 | B | D |
| B (допуск) | 8082 | C | A |
| C (заявки) | 8083 | D | B |
| D (подтверждения) | 8084 | A | C |

### 1. Каждый пробрасывает свой сервис

```bash
# Команда A
ngrok http 8081
# Команда B
ngrok http 8082
# Команда C
ngrok http 8083
# Команда D
ngrok http 8084
```

### 2. Обменяйтесь URL в чате

Каждый кидает свой ngrok URL. Собери все 4 URL.

### 3. Запусти полный прогон

```bash
CATALOG_URL=https://A_URL.ngrok-free.app \
ELIGIBILITY_URL=https://B_URL.ngrok-free.app \
APPLICATIONS_URL=https://C_URL.ngrok-free.app \
CONFIRMATIONS_URL=https://D_URL.ngrok-free.app \
python run_scenario.py --case happy
```

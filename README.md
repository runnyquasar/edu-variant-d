# EdTech — Вариант D. Подтверждения

Ты отвечаешь за сервис **«Подтверждения»**. Твоя задача — реализовать метод `POST /confirmations`.

**Важно:** твой клиент запускает **первый шаг** цепочки. Ты вызываешь сервис A.

## Требования к методу

- **D-1.** Тело: applicationId, applicationStatus — строки.
- **D-2.** При непустом applicationId и статусе REGISTERED → 201, confirmationId + applicationId + status = CONFIRMED.
- **D-3.** При другом статусе → 422.
- **D-4.** При пустом applicationId или некорректной структуре → 422.
- **D-5.** X-Trace-Id обязателен в заголовке.

## Ответы

| HTTP | Поле | Тип | Обяз. | Пример |
|------|------|-----|-------|--------|
| 201 | confirmationId | string | Да | conf-19 |
| 201 | applicationId | string | Да | app-42 (из запроса) |
| 201 | status | string | Да | CONFIRMED |

## Твой клиент — оркестратор

Ты запускаешь цепочку: **D → A → B → C → D**
1. Берёшь courseCode из входа, вызываешь A
2. Из ответа A берёшь courseId/cohortId, вызываешь B
3. Из ответа B (если ALLOWED) вызываешь C
4. Из ответа C вызываешь D (свой сервис)

## Запуск

```bash
docker compose up --build -d
curl http://localhost:8084/healthz
python run_scenario.py --case happy
```

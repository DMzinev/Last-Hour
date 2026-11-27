---
description: Записва важно решение в docs/decisions/ (по един файл на решение).
arguments:
  - description: Какво е решено, с едно изречение.
    required: true
includeContext: true
autoApprove: false
---
Запиши решението "{{1}}" във нов файл docs/decisions/<номер>-<short-name>.md. Номерът е следващият свободен (001, 002...), а краткото име е на английски (например 001-static-data-no-live-api.md). Използвай разговора и кода като източник и не измисляй факти.

Език: съдържанието на файла е на прост, ясен английски, дори ако решението е формулирано на български. С мен в чата говори на български.

Шаблон (запиши го точно с тези английски полета):
# <number>. <title>
- Date and time:
- Status: accepted
- Context: what the situation was and what problem we were solving.
- Options: at least two, with one sentence on pros and cons for each.
- Decision: what we chose.
- Reason: why.
- Consequences: what becomes easier, what becomes harder; what we will need to check.
- Related files: paths.

Ако нещо от контекста липсва, остави "(to be completed)" вместо да гадаеш.

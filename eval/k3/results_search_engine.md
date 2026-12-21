# Результаты сравнения поиска (движок `search_engine`, K=3)

Набор: eval/queries.json, sha256 `01587a45eda8`, запросов: 20 (в метриках 19, негативные считаются отдельно).

Потолок Precision@3 для этого набора: 0.53 (у большинства запросов релевантных объектов меньше K).

## Сводка

| Метод | P@3 | R@3 | NDCG@3 | MRR | Hit@3 |
|---|---|---|---|---|---|
| bm25 | 0.105 | 0.211 | 0.201 | 0.211 | 0.211 |
| semantic | 0.456 | 0.886 | 0.812 | 0.851 | 0.947 |
| hybrid | 0.456 | 0.886 | 0.812 | 0.851 | 0.947 |

## По запросам

| ID | Запрос | R@3 bm25 | R@3 semantic | R@3 hybrid | Пропущено (последний метод) |
|---|---|---|---|---|---|
| Q01 | Где хранятся данные о клиентах? | 0.00 | 1.00 | 1.00 | — |
| Q02 | Найди информацию о платежах и транзакциях | 0.00 | 1.00 | 1.00 | — |
| Q03 | Где можно посмотреть информацию о сотрудниках? | 0.00 | 1.00 | 1.00 | — |
| Q04 | В каких таблицах есть электронная почта? | 1.00 | 1.00 | 1.00 | — |
| Q05 | В каких таблицах хранятся номера телефонов? | 0.00 | 0.33 | 0.33 | chinook_db.Employee, hr_data.employees.csv |
| Q06 | Какая зарплата у сотрудников? | 0.00 | 1.00 | 1.00 | — |
| Q07 | Когда сотрудника приняли на работу? | 0.00 | 1.00 | 1.00 | — |
| Q08 | Адреса клиентов для отправки счетов | 0.00 | 1.00 | 1.00 | — |
| Q09 | Список песен и их длительность | 0.00 | 1.00 | 1.00 | — |
| Q10 | Исполнители и их альбомы | 0.00 | 1.00 | 1.00 | — |
| Q11 | Какие музыкальные жанры есть в каталоге? | 0.00 | 1.00 | 1.00 | — |
| Q12 | Сколько стоит одна песня и сколько раз её купили? | 0.00 | 0.50 | 0.50 | chinook_db.InvoiceLine |
| Q13 | customer email address | 1.00 | 1.00 | 1.00 | — |
| Q14 | transaction amount and currency | 1.00 | 1.00 | 1.00 | — |
| Q15 | employee salary and department | 1.00 | 1.00 | 1.00 | — |
| Q16 | мейлы покупателей | 0.00 | 1.00 | 1.00 | — |
| Q17 | Статус и дата создания операции | 0.00 | 0.00 | 0.00 | finance_data.transactions.csv |
| Q18 | Какие треки входят в плейлист? | 0.00 | 1.00 | 1.00 | — |
| Q19 | Кто чей руководитель среди сотрудников? | 0.00 | 1.00 | 1.00 | — |

## Топ-3 по каждому методу

**Q01. Где хранятся данные о клиентах?** — ожидается: chinook_db.Customer
- bm25 (R@3=0.00): пусто
- semantic (R@3=1.00): chinook_db.Customer, chinook_db.Invoice, chinook_db.Employee
- hybrid (R@3=1.00): chinook_db.Customer, chinook_db.Invoice, chinook_db.Employee

**Q02. Найди информацию о платежах и транзакциях** — ожидается: finance_data.transactions.csv, chinook_db.Invoice
- bm25 (R@3=0.00): пусто
- semantic (R@3=1.00): finance_data.transactions.csv, chinook_db.Invoice, chinook_db.Customer
- hybrid (R@3=1.00): finance_data.transactions.csv, chinook_db.Invoice, chinook_db.Customer

**Q03. Где можно посмотреть информацию о сотрудниках?** — ожидается: chinook_db.Employee, hr_data.employees.csv
- bm25 (R@3=0.00): пусто
- semantic (R@3=1.00): chinook_db.Employee, hr_data.employees.csv, chinook_db.Customer
- hybrid (R@3=1.00): chinook_db.Employee, hr_data.employees.csv, chinook_db.Customer

**Q04. В каких таблицах есть электронная почта?** — ожидается: chinook_db.Customer, chinook_db.Employee, hr_data.employees.csv
- bm25 (R@3=1.00): hr_data.employees.csv, chinook_db.Customer, chinook_db.Employee
- semantic (R@3=1.00): hr_data.employees.csv, chinook_db.Customer, chinook_db.Employee
- hybrid (R@3=1.00): hr_data.employees.csv, chinook_db.Customer, chinook_db.Employee

**Q05. В каких таблицах хранятся номера телефонов?** — ожидается: chinook_db.Customer, chinook_db.Employee, hr_data.employees.csv
- bm25 (R@3=0.00): пусто
- semantic (R@3=0.33): chinook_db.Customer, chinook_db.Invoice, chinook_db.InvoiceLine
- hybrid (R@3=0.33): chinook_db.Customer, chinook_db.Invoice, chinook_db.InvoiceLine

**Q06. Какая зарплата у сотрудников?** — ожидается: hr_data.employees.csv
- bm25 (R@3=0.00): пусто
- semantic (R@3=1.00): hr_data.employees.csv, chinook_db.Employee, chinook_db.Artist
- hybrid (R@3=1.00): hr_data.employees.csv, chinook_db.Employee, chinook_db.Artist

**Q07. Когда сотрудника приняли на работу?** — ожидается: chinook_db.Employee, hr_data.employees.csv
- bm25 (R@3=0.00): пусто
- semantic (R@3=1.00): chinook_db.Employee, hr_data.employees.csv, chinook_db.Customer
- hybrid (R@3=1.00): chinook_db.Employee, hr_data.employees.csv, chinook_db.Customer

**Q08. Адреса клиентов для отправки счетов** — ожидается: chinook_db.Customer, chinook_db.Invoice
- bm25 (R@3=0.00): пусто
- semantic (R@3=1.00): chinook_db.Customer, chinook_db.Invoice, chinook_db.Employee
- hybrid (R@3=1.00): chinook_db.Customer, chinook_db.Invoice, chinook_db.Employee

**Q09. Список песен и их длительность** — ожидается: chinook_db.Track
- bm25 (R@3=0.00): пусто
- semantic (R@3=1.00): chinook_db.Album, chinook_db.Track, chinook_db.Artist
- hybrid (R@3=1.00): chinook_db.Album, chinook_db.Track, chinook_db.Artist

**Q10. Исполнители и их альбомы** — ожидается: chinook_db.Artist, chinook_db.Album
- bm25 (R@3=0.00): пусто
- semantic (R@3=1.00): chinook_db.Album, chinook_db.Artist, chinook_db.Track
- hybrid (R@3=1.00): chinook_db.Album, chinook_db.Artist, chinook_db.Track

**Q11. Какие музыкальные жанры есть в каталоге?** — ожидается: chinook_db.Genre
- bm25 (R@3=0.00): пусто
- semantic (R@3=1.00): chinook_db.Album, chinook_db.Genre, chinook_db.Playlist
- hybrid (R@3=1.00): chinook_db.Album, chinook_db.Genre, chinook_db.Playlist

**Q12. Сколько стоит одна песня и сколько раз её купили?** — ожидается: chinook_db.Track, chinook_db.InvoiceLine
- bm25 (R@3=0.00): пусто
- semantic (R@3=0.50): chinook_db.Album, chinook_db.Track, chinook_db.Artist
- hybrid (R@3=0.50): chinook_db.Album, chinook_db.Track, chinook_db.Artist

**Q13. customer email address** — ожидается: chinook_db.Customer
- bm25 (R@3=1.00): chinook_db.Customer, chinook_db.Employee, hr_data.employees.csv
- semantic (R@3=1.00): chinook_db.Customer, chinook_db.Employee, hr_data.employees.csv
- hybrid (R@3=1.00): chinook_db.Customer, chinook_db.Employee, hr_data.employees.csv

**Q14. transaction amount and currency** — ожидается: finance_data.transactions.csv
- bm25 (R@3=1.00): finance_data.transactions.csv
- semantic (R@3=1.00): finance_data.transactions.csv, chinook_db.Invoice, chinook_db.InvoiceLine
- hybrid (R@3=1.00): finance_data.transactions.csv, chinook_db.Invoice, chinook_db.InvoiceLine

**Q15. employee salary and department** — ожидается: hr_data.employees.csv
- bm25 (R@3=1.00): hr_data.employees.csv, chinook_db.Employee
- semantic (R@3=1.00): hr_data.employees.csv, chinook_db.Employee, chinook_db.Customer
- hybrid (R@3=1.00): hr_data.employees.csv, chinook_db.Employee, chinook_db.Customer

**Q16. мейлы покупателей** — ожидается: chinook_db.Customer
- bm25 (R@3=0.00): пусто
- semantic (R@3=1.00): chinook_db.Customer, chinook_db.Employee, finance_data.transactions.csv
- hybrid (R@3=1.00): chinook_db.Customer, chinook_db.Employee, finance_data.transactions.csv

**Q17. Статус и дата создания операции** — ожидается: finance_data.transactions.csv
- bm25 (R@3=0.00): пусто
- semantic (R@3=0.00): chinook_db.Invoice, chinook_db.Employee, hr_data.employees.csv
- hybrid (R@3=0.00): chinook_db.Invoice, chinook_db.Employee, hr_data.employees.csv

**Q18. Какие треки входят в плейлист?** — ожидается: chinook_db.PlaylistTrack, chinook_db.Playlist
- bm25 (R@3=0.00): пусто
- semantic (R@3=1.00): chinook_db.Album, chinook_db.Playlist, chinook_db.PlaylistTrack
- hybrid (R@3=1.00): chinook_db.Album, chinook_db.Playlist, chinook_db.PlaylistTrack

**Q19. Кто чей руководитель среди сотрудников?** — ожидается: chinook_db.Employee
- bm25 (R@3=0.00): пусто
- semantic (R@3=1.00): chinook_db.Employee, hr_data.employees.csv, chinook_db.Customer
- hybrid (R@3=1.00): chinook_db.Employee, hr_data.employees.csv, chinook_db.Customer

**Q20. Прогноз погоды и температура воздуха** — ожидается: ничего (негативный запрос)
- bm25: пусто
- semantic: chinook_db.Invoice, chinook_db.Employee, chinook_db.InvoiceLine
- hybrid: chinook_db.Invoice, chinook_db.Employee, chinook_db.InvoiceLine

## Негативные запросы

| ID | Запрос | bm25: выдано / лучший score | semantic: выдано / лучший score | hybrid: выдано / лучший score |
|---|---|---|---|---|
| Q20 | Прогноз погоды и температура воздуха | 0 / — | 13 / 0.080 | 13 / 0.500 |

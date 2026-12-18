# Результаты сравнения поиска (движок `search_engine`, K=5)

Набор: eval/queries.json, sha256 `01587a45eda8`, запросов: 20 (в метриках 19, негативные считаются отдельно).

Потолок Precision@5 для этого набора: 0.32 (у большинства запросов релевантных объектов меньше K).

## Сводка

| Метод | P@5 | R@5 | NDCG@5 | MRR | Hit@5 |
|---|---|---|---|---|---|
| bm25 | 0.063 | 0.211 | 0.201 | 0.211 | 0.211 |
| semantic | 0.284 | 0.904 | 0.842 | 0.851 | 0.947 |
| hybrid | 0.284 | 0.904 | 0.842 | 0.851 | 0.947 |

## По запросам

| ID | Запрос | R@5 bm25 | R@5 semantic | R@5 hybrid | Пропущено (последний метод) |
|---|---|---|---|---|---|
| Q01 | Где хранятся данные о клиентах? | 0.00 | 1.00 | 1.00 | — |
| Q02 | Найди информацию о платежах и транзакциях | 0.00 | 1.00 | 1.00 | — |
| Q03 | Где можно посмотреть информацию о сотрудниках? | 0.00 | 1.00 | 1.00 | — |
| Q04 | В каких таблицах есть электронная почта? | 1.00 | 1.00 | 1.00 | — |
| Q05 | В каких таблицах хранятся номера телефонов? | 0.00 | 0.67 | 0.67 | hr_data.employees.csv |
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

## Топ-5 по каждому методу

**Q01. Где хранятся данные о клиентах?** — ожидается: chinook_db.Customer
- bm25 (R@5=0.00): пусто
- semantic (R@5=1.00): chinook_db.Customer, chinook_db.Invoice, chinook_db.Employee, finance_data.transactions.csv, chinook_db.InvoiceLine
- hybrid (R@5=1.00): chinook_db.Customer, chinook_db.Invoice, chinook_db.Employee, finance_data.transactions.csv, chinook_db.InvoiceLine

**Q02. Найди информацию о платежах и транзакциях** — ожидается: finance_data.transactions.csv, chinook_db.Invoice
- bm25 (R@5=0.00): пусто
- semantic (R@5=1.00): finance_data.transactions.csv, chinook_db.Invoice, chinook_db.Customer, chinook_db.Employee, chinook_db.InvoiceLine
- hybrid (R@5=1.00): finance_data.transactions.csv, chinook_db.Invoice, chinook_db.Customer, chinook_db.Employee, chinook_db.InvoiceLine

**Q03. Где можно посмотреть информацию о сотрудниках?** — ожидается: chinook_db.Employee, hr_data.employees.csv
- bm25 (R@5=0.00): пусто
- semantic (R@5=1.00): chinook_db.Employee, hr_data.employees.csv, chinook_db.Customer, chinook_db.Artist, chinook_db.Invoice
- hybrid (R@5=1.00): chinook_db.Employee, hr_data.employees.csv, chinook_db.Customer, chinook_db.Artist, chinook_db.Invoice

**Q04. В каких таблицах есть электронная почта?** — ожидается: chinook_db.Customer, chinook_db.Employee, hr_data.employees.csv
- bm25 (R@5=1.00): hr_data.employees.csv, chinook_db.Customer, chinook_db.Employee
- semantic (R@5=1.00): hr_data.employees.csv, chinook_db.Customer, chinook_db.Employee, finance_data.transactions.csv, chinook_db.Invoice
- hybrid (R@5=1.00): hr_data.employees.csv, chinook_db.Customer, chinook_db.Employee, finance_data.transactions.csv, chinook_db.Invoice

**Q05. В каких таблицах хранятся номера телефонов?** — ожидается: chinook_db.Customer, chinook_db.Employee, hr_data.employees.csv
- bm25 (R@5=0.00): пусто
- semantic (R@5=0.67): chinook_db.Customer, chinook_db.Invoice, chinook_db.InvoiceLine, chinook_db.Employee, chinook_db.Track
- hybrid (R@5=0.67): chinook_db.Customer, chinook_db.Invoice, chinook_db.InvoiceLine, chinook_db.Employee, chinook_db.Track

**Q06. Какая зарплата у сотрудников?** — ожидается: hr_data.employees.csv
- bm25 (R@5=0.00): пусто
- semantic (R@5=1.00): hr_data.employees.csv, chinook_db.Employee, chinook_db.Artist, chinook_db.Customer, chinook_db.InvoiceLine
- hybrid (R@5=1.00): hr_data.employees.csv, chinook_db.Employee, chinook_db.Artist, chinook_db.Customer, chinook_db.InvoiceLine

**Q07. Когда сотрудника приняли на работу?** — ожидается: chinook_db.Employee, hr_data.employees.csv
- bm25 (R@5=0.00): пусто
- semantic (R@5=1.00): chinook_db.Employee, hr_data.employees.csv, chinook_db.Customer, chinook_db.Invoice, chinook_db.Artist
- hybrid (R@5=1.00): chinook_db.Employee, hr_data.employees.csv, chinook_db.Customer, chinook_db.Invoice, chinook_db.Artist

**Q08. Адреса клиентов для отправки счетов** — ожидается: chinook_db.Customer, chinook_db.Invoice
- bm25 (R@5=0.00): пусто
- semantic (R@5=1.00): chinook_db.Customer, chinook_db.Invoice, chinook_db.Employee, finance_data.transactions.csv, hr_data.employees.csv
- hybrid (R@5=1.00): chinook_db.Customer, chinook_db.Invoice, chinook_db.Employee, finance_data.transactions.csv, hr_data.employees.csv

**Q09. Список песен и их длительность** — ожидается: chinook_db.Track
- bm25 (R@5=0.00): пусто
- semantic (R@5=1.00): chinook_db.Album, chinook_db.Track, chinook_db.Artist, chinook_db.Invoice, chinook_db.PlaylistTrack
- hybrid (R@5=1.00): chinook_db.Album, chinook_db.Track, chinook_db.Artist, chinook_db.Invoice, chinook_db.PlaylistTrack

**Q10. Исполнители и их альбомы** — ожидается: chinook_db.Artist, chinook_db.Album
- bm25 (R@5=0.00): пусто
- semantic (R@5=1.00): chinook_db.Album, chinook_db.Artist, chinook_db.Track, chinook_db.Customer, chinook_db.Employee
- hybrid (R@5=1.00): chinook_db.Album, chinook_db.Artist, chinook_db.Track, chinook_db.Customer, chinook_db.Employee

**Q11. Какие музыкальные жанры есть в каталоге?** — ожидается: chinook_db.Genre
- bm25 (R@5=0.00): пусто
- semantic (R@5=1.00): chinook_db.Album, chinook_db.Genre, chinook_db.Playlist, chinook_db.Track, chinook_db.Artist
- hybrid (R@5=1.00): chinook_db.Album, chinook_db.Genre, chinook_db.Playlist, chinook_db.Track, chinook_db.Artist

**Q12. Сколько стоит одна песня и сколько раз её купили?** — ожидается: chinook_db.Track, chinook_db.InvoiceLine
- bm25 (R@5=0.00): пусто
- semantic (R@5=0.50): chinook_db.Album, chinook_db.Track, chinook_db.Artist, chinook_db.Invoice, chinook_db.Customer
- hybrid (R@5=0.50): chinook_db.Album, chinook_db.Track, chinook_db.Artist, chinook_db.Invoice, chinook_db.Customer

**Q13. customer email address** — ожидается: chinook_db.Customer
- bm25 (R@5=1.00): chinook_db.Customer, chinook_db.Employee, hr_data.employees.csv, finance_data.transactions.csv
- semantic (R@5=1.00): chinook_db.Customer, chinook_db.Employee, hr_data.employees.csv, chinook_db.Invoice, finance_data.transactions.csv
- hybrid (R@5=1.00): chinook_db.Customer, chinook_db.Employee, hr_data.employees.csv, finance_data.transactions.csv, chinook_db.Invoice

**Q14. transaction amount and currency** — ожидается: finance_data.transactions.csv
- bm25 (R@5=1.00): finance_data.transactions.csv
- semantic (R@5=1.00): finance_data.transactions.csv, chinook_db.Invoice, chinook_db.InvoiceLine, chinook_db.Customer, chinook_db.Album
- hybrid (R@5=1.00): finance_data.transactions.csv, chinook_db.Invoice, chinook_db.InvoiceLine, chinook_db.Customer, chinook_db.Album

**Q15. employee salary and department** — ожидается: hr_data.employees.csv
- bm25 (R@5=1.00): hr_data.employees.csv, chinook_db.Employee
- semantic (R@5=1.00): hr_data.employees.csv, chinook_db.Employee, chinook_db.Customer, chinook_db.InvoiceLine, finance_data.transactions.csv
- hybrid (R@5=1.00): hr_data.employees.csv, chinook_db.Employee, chinook_db.Customer, chinook_db.InvoiceLine, finance_data.transactions.csv

**Q16. мейлы покупателей** — ожидается: chinook_db.Customer
- bm25 (R@5=0.00): пусто
- semantic (R@5=1.00): chinook_db.Customer, chinook_db.Employee, finance_data.transactions.csv, chinook_db.Invoice, hr_data.employees.csv
- hybrid (R@5=1.00): chinook_db.Customer, chinook_db.Employee, finance_data.transactions.csv, chinook_db.Invoice, hr_data.employees.csv

**Q17. Статус и дата создания операции** — ожидается: finance_data.transactions.csv
- bm25 (R@5=0.00): пусто
- semantic (R@5=0.00): chinook_db.Invoice, chinook_db.Employee, hr_data.employees.csv, chinook_db.Customer, chinook_db.Track
- hybrid (R@5=0.00): chinook_db.Invoice, chinook_db.Employee, hr_data.employees.csv, chinook_db.Customer, chinook_db.Track

**Q18. Какие треки входят в плейлист?** — ожидается: chinook_db.PlaylistTrack, chinook_db.Playlist
- bm25 (R@5=0.00): пусто
- semantic (R@5=1.00): chinook_db.Album, chinook_db.Playlist, chinook_db.PlaylistTrack, chinook_db.Track, chinook_db.Artist
- hybrid (R@5=1.00): chinook_db.Album, chinook_db.Playlist, chinook_db.PlaylistTrack, chinook_db.Track, chinook_db.Artist

**Q19. Кто чей руководитель среди сотрудников?** — ожидается: chinook_db.Employee
- bm25 (R@5=0.00): пусто
- semantic (R@5=1.00): chinook_db.Employee, hr_data.employees.csv, chinook_db.Customer, chinook_db.Artist, chinook_db.Track
- hybrid (R@5=1.00): chinook_db.Employee, hr_data.employees.csv, chinook_db.Customer, chinook_db.Artist, chinook_db.Track

**Q20. Прогноз погоды и температура воздуха** — ожидается: ничего (негативный запрос)
- bm25: пусто
- semantic: chinook_db.Invoice, chinook_db.Employee, chinook_db.InvoiceLine, chinook_db.Customer, chinook_db.Track
- hybrid: chinook_db.Invoice, chinook_db.Employee, chinook_db.InvoiceLine, chinook_db.Customer, chinook_db.Track

## Негативные запросы

| ID | Запрос | bm25: выдано / лучший score | semantic: выдано / лучший score | hybrid: выдано / лучший score |
|---|---|---|---|---|
| Q20 | Прогноз погоды и температура воздуха | 0 / — | 13 / 0.080 | 13 / 0.500 |

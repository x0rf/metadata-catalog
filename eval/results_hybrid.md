# Результаты сравнения поиска (движок `hybrid`, K=5, min_semantic_score=0.25)

Набор: eval/queries.json, sha256 `01587a45eda8`, запросов: 20 (в метриках 19, негативных 1).

Потолок Precision@5 для этого набора: 0.32 (у большинства запросов релевантных объектов меньше K).

## Сводка

| Метод | P@5 | R@5 | NDCG@5 | MRR | Hit@5 | NegFP |
|---|---|---|---|---|---|---|
| bm25 | 0.316 | 1.000 | 0.973 | 1.000 | 1.000 | 0.000 |
| semantic | 0.274 | 0.868 | 0.737 | 0.776 | 0.895 | 0.000 |
| hybrid | 0.316 | 1.000 | 0.970 | 0.974 | 1.000 | 0.000 |

## По запросам

| ID | Запрос | R@5 bm25 | R@5 semantic | R@5 hybrid | Пропущено (последний метод) |
|---|---|---|---|---|---|
| Q01 | Где хранятся данные о клиентах? | 1.00 | 1.00 | 1.00 | — |
| Q02 | Найди информацию о платежах и транзакциях | 1.00 | 1.00 | 1.00 | — |
| Q03 | Где можно посмотреть информацию о сотрудниках? | 1.00 | 1.00 | 1.00 | — |
| Q04 | В каких таблицах есть электронная почта? | 1.00 | 1.00 | 1.00 | — |
| Q05 | В каких таблицах хранятся номера телефонов? | 1.00 | 1.00 | 1.00 | — |
| Q06 | Какая зарплата у сотрудников? | 1.00 | 1.00 | 1.00 | — |
| Q07 | Когда сотрудника приняли на работу? | 1.00 | 1.00 | 1.00 | — |
| Q08 | Адреса клиентов для отправки счетов | 1.00 | 1.00 | 1.00 | — |
| Q09 | Список песен и их длительность | 1.00 | 1.00 | 1.00 | — |
| Q10 | Исполнители и их альбомы | 1.00 | 1.00 | 1.00 | — |
| Q11 | Какие музыкальные жанры есть в каталоге? | 1.00 | 1.00 | 1.00 | — |
| Q12 | Сколько стоит одна песня и сколько раз её купили? | 1.00 | 0.00 | 1.00 | — |
| Q13 | customer email address | 1.00 | 1.00 | 1.00 | — |
| Q14 | transaction amount and currency | 1.00 | 1.00 | 1.00 | — |
| Q15 | employee salary and department | 1.00 | 1.00 | 1.00 | — |
| Q16 | мейлы покупателей | 1.00 | 1.00 | 1.00 | — |
| Q17 | Статус и дата создания операции | 1.00 | 0.00 | 1.00 | — |
| Q18 | Какие треки входят в плейлист? | 1.00 | 0.50 | 1.00 | — |
| Q19 | Кто чей руководитель среди сотрудников? | 1.00 | 1.00 | 1.00 | — |

## Топ-5 по каждому методу

**Q01. Где хранятся данные о клиентах?** — ожидается: chinook_db.Customer
- bm25 (R@5=1.00): finance_data.transactions.csv, chinook_db.Customer, chinook_db.Invoice, hr_data.employees.csv, chinook_db.Track
- semantic (R@5=1.00): chinook_db.Customer, chinook_db.Invoice, chinook_db.Employee, hr_data.employees.csv, finance_data.transactions.csv
- hybrid (R@5=1.00): chinook_db.Customer, chinook_db.Invoice, finance_data.transactions.csv, hr_data.employees.csv, chinook_db.Employee

**Q02. Найди информацию о платежах и транзакциях** — ожидается: finance_data.transactions.csv, chinook_db.Invoice
- bm25 (R@5=1.00): finance_data.transactions.csv, chinook_db.Invoice, chinook_db.InvoiceLine, hr_data.employees.csv, chinook_db.Track
- semantic (R@5=1.00): finance_data.transactions.csv, chinook_db.Invoice, chinook_db.Customer, chinook_db.Employee, hr_data.employees.csv
- hybrid (R@5=1.00): finance_data.transactions.csv, chinook_db.Invoice, hr_data.employees.csv, chinook_db.Customer, chinook_db.Employee

**Q03. Где можно посмотреть информацию о сотрудниках?** — ожидается: chinook_db.Employee, hr_data.employees.csv
- bm25 (R@5=1.00): hr_data.employees.csv, chinook_db.Employee, finance_data.transactions.csv, chinook_db.PlaylistTrack, chinook_db.Track
- semantic (R@5=1.00): chinook_db.Employee, hr_data.employees.csv, chinook_db.Customer
- hybrid (R@5=1.00): hr_data.employees.csv, chinook_db.Employee, chinook_db.Customer, finance_data.transactions.csv, chinook_db.PlaylistTrack

**Q04. В каких таблицах есть электронная почта?** — ожидается: chinook_db.Customer, chinook_db.Employee, hr_data.employees.csv
- bm25 (R@5=1.00): hr_data.employees.csv, chinook_db.Customer, chinook_db.Employee, finance_data.transactions.csv, chinook_db.Track
- semantic (R@5=1.00): hr_data.employees.csv, chinook_db.Customer, chinook_db.Invoice, chinook_db.Employee, chinook_db.Artist
- hybrid (R@5=1.00): hr_data.employees.csv, chinook_db.Customer, chinook_db.Employee, finance_data.transactions.csv, chinook_db.Invoice

**Q05. В каких таблицах хранятся номера телефонов?** — ожидается: chinook_db.Customer, chinook_db.Employee, hr_data.employees.csv
- bm25 (R@5=1.00): hr_data.employees.csv, chinook_db.Customer, chinook_db.Employee, finance_data.transactions.csv, chinook_db.Track
- semantic (R@5=1.00): hr_data.employees.csv, chinook_db.Invoice, chinook_db.Customer, chinook_db.InvoiceLine, chinook_db.Employee
- hybrid (R@5=1.00): hr_data.employees.csv, chinook_db.Customer, chinook_db.Employee, finance_data.transactions.csv, chinook_db.Invoice

**Q06. Какая зарплата у сотрудников?** — ожидается: hr_data.employees.csv
- bm25 (R@5=1.00): hr_data.employees.csv, chinook_db.Employee, finance_data.transactions.csv, chinook_db.PlaylistTrack, chinook_db.Track
- semantic (R@5=1.00): chinook_db.Employee, hr_data.employees.csv
- hybrid (R@5=1.00): hr_data.employees.csv, chinook_db.Employee, finance_data.transactions.csv, chinook_db.PlaylistTrack, chinook_db.Track

**Q07. Когда сотрудника приняли на работу?** — ожидается: chinook_db.Employee, hr_data.employees.csv
- bm25 (R@5=1.00): hr_data.employees.csv, chinook_db.Employee, finance_data.transactions.csv, chinook_db.PlaylistTrack, chinook_db.Track
- semantic (R@5=1.00): chinook_db.Employee, hr_data.employees.csv
- hybrid (R@5=1.00): hr_data.employees.csv, chinook_db.Employee, finance_data.transactions.csv, chinook_db.PlaylistTrack, chinook_db.Track

**Q08. Адреса клиентов для отправки счетов** — ожидается: chinook_db.Customer, chinook_db.Invoice
- bm25 (R@5=1.00): chinook_db.Invoice, chinook_db.InvoiceLine, chinook_db.Customer, finance_data.transactions.csv, chinook_db.Employee
- semantic (R@5=1.00): hr_data.employees.csv, chinook_db.Invoice, finance_data.transactions.csv, chinook_db.Customer, chinook_db.Employee
- hybrid (R@5=1.00): chinook_db.Invoice, chinook_db.Customer, finance_data.transactions.csv, hr_data.employees.csv, chinook_db.Employee

**Q09. Список песен и их длительность** — ожидается: chinook_db.Track
- bm25 (R@5=1.00): chinook_db.Track, chinook_db.InvoiceLine, chinook_db.PlaylistTrack, hr_data.employees.csv, finance_data.transactions.csv
- semantic (R@5=1.00): chinook_db.Album, chinook_db.Genre, chinook_db.Playlist, chinook_db.Track
- hybrid (R@5=1.00): chinook_db.Track, chinook_db.Playlist, chinook_db.Genre, chinook_db.Album, chinook_db.InvoiceLine

**Q10. Исполнители и их альбомы** — ожидается: chinook_db.Artist, chinook_db.Album
- bm25 (R@5=1.00): chinook_db.Album, chinook_db.Artist, chinook_db.Track, finance_data.transactions.csv, hr_data.employees.csv
- semantic (R@5=1.00): chinook_db.Album, chinook_db.Genre, chinook_db.Artist, chinook_db.Playlist, chinook_db.Customer
- hybrid (R@5=1.00): chinook_db.Album, chinook_db.Artist, chinook_db.Playlist, chinook_db.Genre, chinook_db.Customer

**Q11. Какие музыкальные жанры есть в каталоге?** — ожидается: chinook_db.Genre
- bm25 (R@5=1.00): chinook_db.Genre, chinook_db.Track, finance_data.transactions.csv, chinook_db.PlaylistTrack, hr_data.employees.csv
- semantic (R@5=1.00): chinook_db.Genre, chinook_db.Playlist, chinook_db.Album, chinook_db.Track, chinook_db.Artist
- hybrid (R@5=1.00): chinook_db.Genre, chinook_db.Track, chinook_db.Playlist, chinook_db.MediaType, chinook_db.Album

**Q12. Сколько стоит одна песня и сколько раз её купили?** — ожидается: chinook_db.Track, chinook_db.InvoiceLine
- bm25 (R@5=1.00): chinook_db.InvoiceLine, chinook_db.Track, chinook_db.Invoice, chinook_db.PlaylistTrack, finance_data.transactions.csv
- semantic (R@5=0.00): пусто
- hybrid (R@5=1.00): chinook_db.InvoiceLine, chinook_db.Track, chinook_db.Invoice, chinook_db.PlaylistTrack, finance_data.transactions.csv

**Q13. customer email address** — ожидается: chinook_db.Customer
- bm25 (R@5=1.00): chinook_db.Customer, chinook_db.Invoice, chinook_db.Employee, hr_data.employees.csv, finance_data.transactions.csv
- semantic (R@5=1.00): hr_data.employees.csv, chinook_db.Customer, chinook_db.Invoice
- hybrid (R@5=1.00): chinook_db.Customer, hr_data.employees.csv, chinook_db.Invoice, chinook_db.Employee, finance_data.transactions.csv

**Q14. transaction amount and currency** — ожидается: finance_data.transactions.csv
- bm25 (R@5=1.00): finance_data.transactions.csv, chinook_db.Album, hr_data.employees.csv, chinook_db.PlaylistTrack, chinook_db.Track
- semantic (R@5=1.00): finance_data.transactions.csv, chinook_db.Invoice
- hybrid (R@5=1.00): finance_data.transactions.csv, chinook_db.Invoice, chinook_db.Album, hr_data.employees.csv, chinook_db.PlaylistTrack

**Q15. employee salary and department** — ожидается: hr_data.employees.csv
- bm25 (R@5=1.00): hr_data.employees.csv, chinook_db.Album, chinook_db.Employee, finance_data.transactions.csv, chinook_db.Track
- semantic (R@5=1.00): chinook_db.Employee, hr_data.employees.csv
- hybrid (R@5=1.00): hr_data.employees.csv, chinook_db.Employee, chinook_db.Album, finance_data.transactions.csv, chinook_db.Track

**Q16. мейлы покупателей** — ожидается: chinook_db.Customer
- bm25 (R@5=1.00): chinook_db.Customer, hr_data.employees.csv, finance_data.transactions.csv, chinook_db.Employee, chinook_db.Invoice
- semantic (R@5=1.00): hr_data.employees.csv, chinook_db.Customer, chinook_db.Invoice, finance_data.transactions.csv, chinook_db.Employee
- hybrid (R@5=1.00): chinook_db.Customer, hr_data.employees.csv, finance_data.transactions.csv, chinook_db.Invoice, chinook_db.Employee

**Q17. Статус и дата создания операции** — ожидается: finance_data.transactions.csv
- bm25 (R@5=1.00): finance_data.transactions.csv, hr_data.employees.csv, chinook_db.Employee, chinook_db.Invoice, chinook_db.Track
- semantic (R@5=0.00): chinook_db.Invoice
- hybrid (R@5=1.00): chinook_db.Invoice, finance_data.transactions.csv, hr_data.employees.csv, chinook_db.Employee, chinook_db.Track

**Q18. Какие треки входят в плейлист?** — ожидается: chinook_db.PlaylistTrack, chinook_db.Playlist
- bm25 (R@5=1.00): chinook_db.PlaylistTrack, chinook_db.Playlist, chinook_db.Track, chinook_db.InvoiceLine, finance_data.transactions.csv
- semantic (R@5=0.50): chinook_db.Playlist, chinook_db.Album
- hybrid (R@5=1.00): chinook_db.Playlist, chinook_db.Album, chinook_db.PlaylistTrack, chinook_db.Track, chinook_db.InvoiceLine

**Q19. Кто чей руководитель среди сотрудников?** — ожидается: chinook_db.Employee
- bm25 (R@5=1.00): chinook_db.Employee, hr_data.employees.csv, finance_data.transactions.csv, chinook_db.PlaylistTrack, chinook_db.Track
- semantic (R@5=1.00): chinook_db.Employee, hr_data.employees.csv, chinook_db.Customer
- hybrid (R@5=1.00): chinook_db.Employee, hr_data.employees.csv, chinook_db.Customer, finance_data.transactions.csv, chinook_db.PlaylistTrack

**Q20. Прогноз погоды и температура воздуха** — ожидается: ничего (негативный запрос)
- bm25: пусто
- semantic: пусто
- hybrid: пусто

## Негативные запросы

| ID | Запрос | bm25: FP / выдано / лучший score | semantic: FP / выдано / лучший score | hybrid: FP / выдано / лучший score |
|---|---|---|---|---|
| Q20 | Прогноз погоды и температура воздуха | no / 0 / — | no / 0 / — | no / 0 / — |

# Triage Labels

Skille mówią w kategoriach pięciu kanonicznych ról triage. Ten plik mapuje role na konkretne łańcuchy etykiet używane w trackerze tego repo.

| Rola | Etykieta u nas | Znaczenie |
| -------------------------- | -------------------- | ---------------------------------------- |
| `needs-triage`             | `needs-triage`       | Trzeba ocenić zgłoszenie |
| `needs-info`               | `needs-info`         | Czeka na informacje od zgłaszającego |
| `ready-for-agent`          | `ready-for-agent`    | W pełni wyspecyfikowane, gotowe dla agenta pracującego bez nadzoru |
| `ready-for-human`          | `ready-for-human`    | Wymaga pracy człowieka |
| `wontfix`                  | `wontfix`            | Nie będzie realizowane |

Etykiety są domyślne, bez własnych nazw. W trackerze lokalnym rolę niesie linia `Status:` w pliku ticketu — wartość to dokładnie łańcuch z kolumny „Etykieta u nas”.

Gdy skill wspomina rolę (np. „nadaj etykietę gotowości dla agenta”), użyj łańcucha z tej tabeli.

# Erklärung: KPI-Dashboard + KI-Assistent (Task 2 + 3)

## Überblick

Kopie des KPI-Dashboards aus Task 1 (KPIs von gestern, Tagesumsatz 30 Tage, Umsatz pro
Kategorie, Filter "Region") **plus ein Chat mit Google Gemini**. pandas berechnet die Umsätze
für 5 Zeiträume, jeweils auch nach Kategorie und Region, und schreibt sie als Text in den
**System-Prompt**. Gemini formuliert daraus nur die Antwort und darf nichts erfinden.
Der API-Key steht nie im Code, sondern in `st.secrets`.

**Datenfluss:** CSV → pandas → Filter → KPIs/Diagramme → Zahlen als Text → Gemini → Antwort

## Code in Kürze

Blöcke 1–6 (Laden mit Cache, Filter, KPIs, Diagramme) sind wie in Task 1. Neu:

```python
def describe_period(data, period_name, first_date, last_date):
    rows = data[data["order_date"] >= first_date]
    rows = rows[rows["order_date"] <= last_date]
```
Eine Funktion, die für einen Zeitraum Gesamtumsatz, Bestellungen, Umsatz pro Kategorie und pro
Region als Text zurückgibt. Sie wird 5-mal aufgerufen (gestern, 7 Tage, 30 Tage, Vorwoche,
90 Tage), immer mit `filtered` → die KI kennt nur die gewählte Region.

```python
this_monday = today - pd.Timedelta(days=today.weekday())
last_monday = this_monday - pd.Timedelta(days=7)
last_sunday = this_monday - pd.Timedelta(days=1)
```
Vorherige Kalenderwoche: `weekday()` ist 0 für Montag. Heute minus Wochentag = Montag dieser
Woche; davon minus 7 bzw. minus 1 Tag = Montag bzw. Sonntag der Vorwoche.

```python
system_prompt = (
    "Answer only based on the numbers below. "
    "Never invent numbers that are not listed below. "
```
Der System-Prompt (gekürzt gezeigt) sagt der KI: Rolle, heutiges Datum, aktiver Filter, Regeln
(nur diese Zahlen, Vergleichen erlaubt, nichts erfinden) und enthält am Ende alle Zahlen.
**Warum?** pandas rechnet exakt, die KI nur formuliert → keine Rechenfehler, keine Halluzination.

```python
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
if "messages" not in st.session_state:
    st.session_state.messages = []
```
Verbindung zu Gemini mit dem Key aus den Secrets. `session_state` bleibt zwischen den Reruns
erhalten, sonst wäre der Chatverlauf nach jeder Frage weg.

```python
question = st.chat_input("Ask about the revenue ...")
            response = client.models.generate_content(
                model="gemini-3.5-flash",
                contents=conversation,
                config=types.GenerateContentConfig(system_instruction=system_prompt),
```
Eingabefeld unten. Bei einer Frage: speichern und anzeigen, den **ganzen Chatverlauf** als Text
(damit Folgefragen funktionieren) plus System-Prompt an Gemini schicken, `response.text`
in einer Chat-Blase (`st.chat_message`) anzeigen und speichern.

## Task 3: API-Key sichern

- Im Code steht nur `st.secrets["GEMINI_API_KEY"]`, nie der Key selbst.
- Lokal: Key in `.streamlit/secrets.toml`; diese Datei steht in `.gitignore` → nie auf GitHub.
- Online: Key in Streamlit Community Cloud unter **App settings → Secrets**.
- Geprüft mit `git status` / `git check-ignore` und einer Suche nach dem Key vor jedem Push.

## Glossar

| Begriff | Bedeutung |
|---|---|
| API | Schnittstelle, über die ein Programm mit einem anderen spricht (hier: mit Gemini) |
| API-Key | Geheimer Schlüssel, mit dem sich die App bei Google ausweist |
| Gemini / LLM | Googles Sprachmodell, läuft auf Googles Servern |
| System-Prompt | Unsichtbare Anweisung an die KI: Rolle, Regeln, Zahlen |
| Halluzination | KI erfindet überzeugend klingende, falsche Zahlen oder Fakten |
| st.session_state | Speicher, der zwischen Reruns erhalten bleibt (Chatverlauf) |
| st.chat_input / st.chat_message | Chat-Eingabefeld / Chat-Blase |
| st.secrets / secrets.toml | Zugriff auf geheime Werte / lokale Datei mit dem Key |
| .gitignore | Dateien, die Git ignoriert und nie hochlädt |
| groupby / weekday() | Zeilen gruppieren / Wochentag als Zahl (0 = Montag) |

## 15 Prüfungsfragen

1. **Unterschied zu Task 1?** Gleiches Dashboard plus Chat; pandas liefert die Zahlen, Gemini die Antwort.
2. **Wer rechnet – KI oder Code?** pandas rechnet alle Summen; die KI formuliert und darf nur vergleichen.
3. **Warum nicht die KI rechnen lassen?** Sprachmodelle rechnen unzuverlässig und halluzinieren; pandas ist exakt.
4. **Was ist ein System-Prompt?** Unsichtbare Anweisung: Rolle, Datum, Filter, Regeln und alle Zahlen.
5. **Wie berechnest du die Vorwoche?** Heute minus `weekday()` = Montag dieser Woche; minus 7 bzw. 1 Tag = Montag bzw. Sonntag der Vorwoche.
6. **Region "North" + Frage?** Rerun, `filtered` nur North, die KI bekommt nur North-Zahlen.
7. **Wozu `st.session_state`?** Damit der Chatverlauf nach dem Rerun nicht verloren geht.
8. **Warum den ganzen Verlauf senden?** Damit die KI Folgefragen wie "und die letzten 7 Tage?" versteht.
9. **Was macht `with st.chat_message(...)`?** Alles Eingerückte darunter erscheint in dieser Chat-Blase.
10. **Was ist der API-Key?** Ein geheimer Schlüssel von Google; damit weiß Google, wer fragt, und zählt die Nutzung.
11. **Wo ist der Key gespeichert?** Lokal in `.streamlit/secrets.toml`, online in den Streamlit-Cloud-Secrets.
12. **Warum ist der Key nicht auf GitHub?** `secrets.toml` steht in `.gitignore`; vor jedem Push geprüft.
13. **Was, wenn der Key öffentlich wird?** Fremde könnten ihn auf meine Kosten nutzen → sofort bei Google sperren und neu erstellen.
14. **Wie bekommt die Online-App den Key?** Über App settings → Secrets; der Code bleibt gleich (`st.secrets`).
15. **Frage nach Daten, die fehlen (z. B. 2025)?** Die KI sagt laut Prompt, dass sie diese Daten nicht hat, und nennt die verfügbaren Zeiträume.

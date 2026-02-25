# Referee Scheduler & Email Helper

Scripts to pull intramural games from IMLeagues, auto-assign referees based on their availability, and format the schedule for email.

## Prerequisites
- Python 3.10+ (works in a venv on Windows)
- Google Chrome installed (Selenium drives Chrome in headless mode)
- Matching ChromeDriver is handled automatically by Selenium 4.x; just keep Chrome up to date.

## Install
Clone the repo, then install dependencies inside a virtualenv:

```powershell
git clone https://github.com/RylanBosquez/imleaguesRefereeScheduler.git
cd imleaguesRefereeScheduler
python -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements.txt
```

## Data Prep (referees.csv)
- Edit `referees.csv` with your refs, their team, and weekday availability (`y` or `n`).
- Columns must stay as shipped: `Referee,Team,Monday,Tuesday,Wednesday,Thursday,Friday`.
- If a ref plays on a team, set `Team` to that team name so the script avoids scheduling conflict games.
- You might have to update 'scheduleUrl' in the generateSchedule.py script

## Run the scheduler
1) Open `generateSchedule.py` and set:
   - `user` and `password` – your IMLeagues credentials.
   - `sport` – sport filter used on IMLeagues (e.g., `"Basketball"`).
   - `daySelect` – Allows for scheduling current or next week games.
2) Run:
   ```powershell
   python generateSchedule.py
   ```
3) The script logs into IMLeagues headlessly, switches to Week view, picks the date via the date picker, loads all games, and assigns refs. It writes `schedule.csv`.

## (Optional) Tweak the schedule
- Open `schedule.csv` and adjust assignments or game info as needed before emailing.

## Format email text
After running the schedule generating script run:
```powershell
python generateEmail.py
```
- Output is grouped by day and ready to copy/paste into Outlook (or any email client).

## Files
- `generateSchedule.py` – scrapes IMLeagues, picks the target week, assigns referees, saves `schedule.csv`.
- `generateEmail.py` – reads `schedule.csv`, groups games by date, prints a clean email body.
- `referees.csv` – input for referee availability and teams.
- `schedule.csv` – generated schedule; editable before emailing.
- `requirements.txt` – Python dependencies.


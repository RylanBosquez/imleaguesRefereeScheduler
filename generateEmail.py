import subprocess
from pyarrow.csv import read_csv

subprocess.run("cls", shell=True)

scheduleTable = read_csv("schedule.csv")


gameDayDict = {}
for row in scheduleTable.to_pylist():
    
    try:
        gameDayDict[row['Date']].append(row)
    except:
        gameDayDict[row['Date']] = [row]
    
for day, games in gameDayDict.items():
    
    print(f"\n\n{day}")
    
    for game in games:
        
        print(f"\n{game['Time']}")
        print(f"{game['Home Team']} vs {game['Away Team']} ({game['Gym']})")
        print(f"{game['Referee 1']} and {game['Referee 2']}")
import re
import sys
import time 
import subprocess


from getpass import getpass
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    NoSuchElementException,
    StaleElementReferenceException,
    ElementClickInterceptedException,
)
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options

from pyarrow.csv import read_csv, write_csv
from pyarrow import Table as pyTable


def cleanText(text) -> str:
    cleanText = re.sub(r'\s+', ' ', str(text)).strip()
    if cleanText == '' or cleanText == 'None':
        return None
    return cleanText


def dateToWeekday(date):
    
    weekDayInt = datetime.strptime(date, "%m/%d/%Y").weekday()
    
    match weekDayInt:
        case 0:
            return "Monday"
        case 1:
            return "Tuesday"
        case 2:
            return "Wednesday"
        case 3:
            return "Thursday"
        case 4:
            return "Friday"
        case _:
            return None


def dateToMonthDay(date):
    
    dateObjs = date.split("/")
    monthInt = dateObjs[0]
    
    match int(monthInt):
        case 1:
            month = "Jan"
        case 2:
            month = "Feb"
        case 3:
            month = "Mar"
        case 4:   
            month = "Apr"
        case 5:
            month = "May"
        case 6:
            month = "Jun"
        case 7:
            month = "Jul"
        case 8:
            month = "Aug"
        case 9:
            month = "Sep"
        case 10:
            month = "Oct"
        case 11:
            month = "Nov"
        case 12:
            month = "Dec"
        case _:
            month = None
    
    day = int(dateObjs[1])
    
    return month, day
        

subprocess.run("cls", shell=True)


waitTime = 1000
scheduleUrl = "https://www.imleagues.com/spa/network/39d7b8cb08db465ab4f27a061607a7c4/managegames"


refTable = read_csv("referees.csv")

allRefs = refTable.column("Referee").to_pylist()
allTeams = [team.lower().replace(" ", "") for team in refTable.column("Team").to_pylist()]
weekDayAvailibility = {
    "Monday": refTable.column("Monday").to_pylist(),
    "Tuesday": refTable.column("Tuesday").to_pylist(),
    "Wednesday": refTable.column("Wednesday").to_pylist(),
    "Thursday": refTable.column("Thursday").to_pylist(),
    "Friday": refTable.column("Friday").to_pylist(),
}

posRefsDict = {
    "Monday": [],
    "Tuesday": [],
    "Wednesday": [],
    "Thursday": [],
    "Friday": [],
}
for ref in allRefs:
    for day in weekDayAvailibility:
        if weekDayAvailibility[day][allRefs.index(ref)] == "y":
            posRefsDict[day].append(ref)


user = input("\nEnter imleagues username: ")
password = getpass("Enter imleagues password: ")
sport = input("Enter sport filter (Ex: 'Basketball', 'Football', ect): ")
print("\nRefs automatically scheduled by the week: (Sunday - Saturday)")
print("   1. Schedule This Week\n   2. Schedule Next Week")
daySelect = input("\nEnter a Week (1 or 2): ").strip()

if daySelect == "1":
    daySelect = (datetime.now()).strftime("%m/%d/%Y")
elif daySelect == "2":
    daySelect = (datetime.now() + timedelta(days=7)).strftime("%m/%d/%Y")
else:
    print("   Invalid week selection; defaulting to this week")
    daySelect = (datetime.now()).strftime("%m/%d/%Y")
    
month, day = dateToMonthDay(daySelect)

subprocess.run("cls", shell=True)

try:

    # Headless Chrome
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    print("Starting headless Chrome...", flush=True)
    driver = webdriver.Chrome(options=chrome_options)
    driver.set_page_load_timeout(waitTime)
    try:
        print(f"Opening schedule URL: {scheduleUrl}", flush=True)
        driver.get(scheduleUrl)
    except TimeoutException:
        print("Page load hit timeout; stopping load and continuing", flush=True)
        driver.execute_script("window.stop();")

    # wait for the field to be visible and ready
    emailInput = WebDriverWait(driver, waitTime).until(
        EC.element_to_be_clickable((By.ID, "email"))
    )
    print("Email field ready - entering username", flush=True)
    emailInput.click()
    emailInput.clear()
    emailInput.send_keys(user)

    nextButton = WebDriverWait(driver, waitTime).until(
        EC.element_to_be_clickable((By.ID, "btnBeforeLogin"))
    )
    print("Clicking Next", flush=True)
    nextButton.click()

    passInput = WebDriverWait(driver, waitTime).until(
        EC.element_to_be_clickable((By.ID, "password"))
    )
    print("Password field ready - submitting", flush=True)
    passInput.click()
    passInput.clear()
    passInput.send_keys(password + Keys.ENTER)


    try:
        toggle = WebDriverWait(driver, waitTime).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-id='selectView']"))
        )
        print("Switching schedule view to Week", flush=True)
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", toggle)
        try:
            toggle.click()
        except ElementClickInterceptedException:
            driver.execute_script("arguments[0].click();", toggle)

        option = WebDriverWait(driver, waitTime).until(
            EC.element_to_be_clickable(
                (By.CSS_SELECTOR, "div.bootstrap-select.open li[data-original-index='1'] a")
            )
        )
        option.click()
    except TimeoutException:
        print("Schedule view dropdown not found or not clickable")
        
    # < ---------------------- Enter Date picker logic.
    date_parts = daySelect.split("/")
    target_month_num = int(date_parts[0])
    target_day_num = int(date_parts[1])
    target_year = int(date_parts[2]) if len(date_parts) == 3 else datetime.now().year

    date_toggle = WebDriverWait(driver, waitTime).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "div.iml-choose-date"))
    )
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", date_toggle)
    driver.execute_script("arguments[0].click();", date_toggle)

    date_picker = WebDriverWait(driver, waitTime).until(
        EC.visibility_of_element_located((By.ID, "ui-datepicker-div"))
    )

    month_picker = WebDriverWait(driver, waitTime).until(
        EC.presence_of_element_located((By.CLASS_NAME, "ui-datepicker-month"))
    )
    Select(month_picker).select_by_value(str(target_month_num - 1))

    try:
        year_picker = WebDriverWait(driver, waitTime).until(
            EC.presence_of_element_located((By.CLASS_NAME, "ui-datepicker-year"))
        )
        Select(year_picker).select_by_value(str(target_year))
    except StaleElementReferenceException:
        # Datepicker re-renders after month change; grab a fresh select element
        year_picker = WebDriverWait(driver, waitTime).until(
            EC.presence_of_element_located((By.CLASS_NAME, "ui-datepicker-year"))
        )
        Select(year_picker).select_by_value(str(target_year))
    except NoSuchElementException:
        pass


    day_cell = WebDriverWait(driver, waitTime).until(
        EC.element_to_be_clickable(
            (
                By.XPATH,
                f"//table[contains(@class,'ui-datepicker-calendar')]//td[@data-month='{target_month_num - 1}'][@data-year='{target_year}']/a[text()='{target_day_num}']",
            )
        )
    )
    driver.execute_script("arguments[0].click();", day_cell)

    expected_date_text = f"{target_month_num}/{target_day_num}/{target_year}"
    WebDriverWait(driver, waitTime).until(
        EC.text_to_be_present_in_element((By.ID, "pNowDate"), expected_date_text)
    )

    filterInput = WebDriverWait(driver, waitTime).until(
        EC.visibility_of_element_located((By.ID, "inSearchText"))
    )
    print(f"Filter field ready; entering {sport}", flush=True)

    WebDriverWait(driver, waitTime).until(
        EC.invisibility_of_element_located((By.CSS_SELECTOR, ".bootstrap-select.open"))
    )

    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", filterInput)

    try:
        WebDriverWait(driver, waitTime).until(EC.element_to_be_clickable((By.ID, "inSearchText")))
        filterInput.click()
    except ElementClickInterceptedException:
        driver.execute_script("arguments[0].click();", filterInput)

    driver.execute_script("arguments[0].focus();", filterInput)
    filterInput.clear()
    filterInput.send_keys(sport)
    
    time.sleep(2)

    try:
        print("Waiting for game cards...", flush=True)
        WebDriverWait(driver, waitTime).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div.iml-game-info.text-center"))
        )
    except TimeoutException:
        print("No game cards found; are you stuck on the enterpass page?")
        input('Enter to close.')
        sys.exit(0)

    # load all game-day rows (page uses lazy load; scroll to fetch the rest)
    WebDriverWait(driver, waitTime).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "div.GameDayRow"))
    )
    last_count = 0
    print("Scrolling to load all GameDay rows", flush=True)
    for _ in range(5):  # a few scroll passes
        gameDayDivs = driver.find_elements(By.CSS_SELECTOR, "div.GameDayRow")
        if len(gameDayDivs) == last_count:
            break
        last_count = len(gameDayDivs)
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        print(f"   Loaded {len(gameDayDivs)} GameDay rows", flush=True)
        time.sleep(5)

    gameDayDivs = driver.find_elements(By.CSS_SELECTOR, "div.GameDayRow")
    print(f"Found {len(gameDayDivs)} GameDay rows", flush=True)

    matchDays = {}

    gamesOnDay = {day: False for day in posRefsDict}

    for gameDayDiv in gameDayDivs:

        date = gameDayDiv.find_element(By.CSS_SELECTOR, ".GameTypeRow").get_attribute("gameday")
        gameDayMatches = gameDayDiv.find_element(By.CSS_SELECTOR, ".GameTypeRow").find_elements(By.CSS_SELECTOR, ".match")
    
        for match in gameDayMatches:
            
            locationElement = match.find_element(By.CSS_SELECTOR, ".match-facility")
            location = cleanText(locationElement.text) if locationElement else "(no facility found)"
            
            homeTeamElement = match.find_element(By.CSS_SELECTOR, ".teamHome")
            homeTeam = cleanText(homeTeamElement.text) if homeTeamElement else "(no home team found)"
            
            awayTeamElement = match.find_element(By.CSS_SELECTOR, ".teamAway")
            awayTeam = cleanText(awayTeamElement.text) if awayTeamElement else "(no away team found)"
            
            timeHeaderElement = match.find_element(By.CSS_SELECTOR, ".iml-game-result")
            timeElement = timeHeaderElement.find_element(By.CSS_SELECTOR, ".status")
            gameTime = cleanText(timeElement.text) if timeElement else "(no time found)"
            
            if gameTime == "FINAL" or gameTime == None or location == None or homeTeam == None or awayTeam == None:
                continue

            weekday = dateToWeekday(date)
            gamesOnDay[weekday] = True
            
            conflictTeams = {homeTeam.lower().replace(" ", ""), awayTeam.lower().replace(" ", "")}
            posRefsDict[weekday] = [
                ref
                for ref in posRefsDict[weekday]
                if weekDayAvailibility[weekday][allRefs.index(ref)] == "y"
                and allTeams[allRefs.index(ref)] not in conflictTeams
            ]
            
            
            try:
                matchDays[weekday].append({
                    "Date": date,
                    "Day": weekday,
                    "Time": gameTime,
                    "Location": location,
                    "HomeTeam": homeTeam,
                    "AwayTeam": awayTeam
                })
                
            except:
                
                matchDays[weekday] = [{
                    "Date": date,
                    "Day": weekday,
                    "Time": gameTime,
                    "Location": location,
                    "HomeTeam": homeTeam,
                    "AwayTeam": awayTeam
                }]
            
    driver.quit()
    
except Exception as e:
    print(f"An error occurred: {e}")
    
    try:
        driver.quit()
    except:
        pass
    
    sys.exit(0)
    
    
subprocess.run("cls", shell=True)

refAbleCount = {ref: 0 for ref in allRefs}

refAvailibility = posRefsDict["Monday"] + posRefsDict["Tuesday"] + posRefsDict["Wednesday"] + posRefsDict["Thursday"] + posRefsDict["Friday"]
for ref in refAvailibility:
    refAbleCount[ref] += 1
    
refQue = [ref for ref, _ in sorted(refAbleCount.items(), key=lambda item: item[1])]
for day in posRefsDict:
    posRefsDict[day] = [ref for ref in refQue if ref in posRefsDict[day]]


scheduledRefs = []

for day in matchDays:
    
    numOfRefsNeeded = 4 if len(matchDays[day]) > 2 else 2
    
    availibleRefs = [ref for ref in posRefsDict[day] if ref not in scheduledRefs]
    selectedRefs = availibleRefs[:numOfRefsNeeded]
    
    if len(selectedRefs) < numOfRefsNeeded:
        selectedRefs = [ref for ref in posRefsDict[day]][:numOfRefsNeeded]
    
    scheduledRefs.extend(selectedRefs)
    
    flipFlop = True
    for match in matchDays[day]:
        
        if flipFlop:
            
            try:
                match["Referee 1"] = selectedRefs[0]
            except:
                match["Referee 1"] = None
                
            try:
                match["Referee 2"] = selectedRefs[1]
            except:
                match["Referee 2"] = None
                
            flipFlop = False
                
        else:
            
            try:
                match["Referee 1"] = selectedRefs[2]
            except:
                match["Referee 1"] = None
                
            try:
                match["Referee 2"] = selectedRefs[3]
            except:
                match["Referee 2"] = None
                
            flipFlop = True
            
            
print(f"\nScheduled refs for week of {daySelect}")
print(f"Unscheduled Refs: {[ref for ref in allRefs if ref not in scheduledRefs]}")
print(f'\nSchedules CSV has been saved to "schedule.csv" in the current directory')

tableDict = {
    "Date": [f'{match["Day"]} {match["Date"][:-5]}' for day in matchDays for match in matchDays[day]],
    "Time": [match["Time"] for day in matchDays for match in matchDays[day]],
    "Gym": [match["Location"] for day in matchDays for match in matchDays[day]],
    "Home Team": [match["HomeTeam"] for day in matchDays for match in matchDays[day]],
    "Away Team": [match["AwayTeam"] for day in matchDays for match in matchDays[day]],
    "Referee 1": [match["Referee 1"] for day in matchDays for match in matchDays[day]],
    "Referee 2": [match["Referee 2"] for day in matchDays for match in matchDays[day]],
}

table = pyTable.from_pydict(tableDict)
write_csv(table, "schedule.csv")

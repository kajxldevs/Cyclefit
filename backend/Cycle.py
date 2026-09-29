from datetime import datetime

def Phase(Perioddate, BleedDays=5):
    Start = datetime.strptime(Perioddate, "%d/%m/%Y")
    Today = datetime.today()
    DaysPassed = (Today - Start).days
    Current = (DaysPassed % 28)

    # Menstrual phase length now comes from the user's own reported bleed days,
    # instead of a fixed 5. Everything after it is scaled proportionally so the
    # remaining phases still fit inside the 28-day cycle.
    BleedDays = max(1, min(int(BleedDays or 5), 10))
    FollicularEnd = BleedDays + 8
    OvulatoryEnd = FollicularEnd + 3

    if Current <= BleedDays:
        Phase = "Menstrual"
    elif Current <= FollicularEnd:
        Phase = "Follicular"
    elif Current <= OvulatoryEnd:
        Phase = "Ovulatory"
    else:
        Phase = "Luteal"

    return (Current, Phase)


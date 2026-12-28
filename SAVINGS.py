import TRANSACTION
import math  #avoid infinity and nan (not a number)
import tkinter as tk #unused yet
import time
import datetime #detect current date and day

from TRANSACTION import ACCOUNT_BANK

day_current = datetime.datetime.today()  #still unused. 

def SAVING_GOAL_creator(username):
    ACCOUNT_BANK[username]["saving_goal"] = int(input("Enter your savings goal: "))
    print(f"Current savings goal: RM{ACCOUNT_BANK[username]["saving_goal"]}")
    return

def SPENDING_GOAL_creator(username): 
    SpendingGoal = int(input("Enter your maximum spending goal: "))
    day_pool = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
    while True: 
        day_selection = input("Enter the day(s) you wish to apply to: ").lower()
        day_selection = day_selection.split(",")
        day_selection = [day.strip() for day in day_selection]

        if not all(day in day_pool for day in day_selection): 
            print("Invalid input. Please try again. ")
            continue
        
        for day in day_selection:
            ACCOUNT_BANK[username]["spending_goal"][day] = SpendingGoal
        
        break

import math  #avoid infinity and nan (not a number)
import tkinter as tk #unused yet
import time
import datetime #soon to be used!

ACCOUNT_BANK = {}
max_decimals = 2
max_deposit_amount = 5000



#from ________ (registeration) import _______ (create account)
#username = create_account()

#placeholder
def PLACEHOLDER_username(username, password):
    wrong_attempt=0
    password_attempt = 3
    return username, password, wrong_attempt, password_attempt

def PLACEHOLDER_password_input(password, wrong_attempt, password_attempt, waiting_time, password_checker):
    if wrong_attempt >= password_attempt: 
        return False, wrong_attempt, "Too many failed attempts. "

    if password_checker != password:
        wrong_attempt += 1
        return False, wrong_attempt, f"Wrong password. {3-wrong_attempt} tries remainings."

    wrong_attempt = 0
    return True, wrong_attempt, "Password verified. "

    
            



def ACCOUNT_creation(username):
    ACCOUNT_BANK[username] = {"balance" : 0, "saving_goal" : 0, "saving_goal_progress" : 0, 
                              "spending_goal" : {"monday" : 0, "tuesday" : 0, "wednesday" : 0, "thursday" : 0, "friday" : 0, "saturday" : 0, "sunday" : 0},
                              "spending_current" : {"monday" : 0, "tuesday" : 0, "wednesday" : 0, "thursday" : 0, "friday" : 0, "saturday" : 0, "sunday" : 0}, 
                              "deposit_limit" : 10000, "transaction_limit" : 10000, "transaction_daily" : 0}
    return ACCOUNT_BANK[username]

def TRANSACTION_deposit_limit():
    while True: 
        try: 
            deposit_limit = int(input("Please enter your deposit limit: "))
        except ValueError:
            print("Please enter whole numbers. ")
            continue

        if deposit_limit < 500:
            print("Deposit limit must be at least RM500.")
            continue

        if deposit_limit > 1000000:
            print("Deposit limit exceeds the maximum limit (1,000,000)")
            continue

        else: 
            print(f"Current maximum deposit limit: {deposit_limit}")



def TRANSACTION_deposit(username, password, wrong_attempt, password_attempt, deposit_amount, password_checker, validation = False):
        try: 
            deposit_amount = float(deposit_amount)
        except ValueError:
            return False, "Please enter numbers only (e.g. 100, 499.99). ", wrong_attempt

        if not math.isfinite(deposit_amount):
            return False, "Please enter a  valid amount. ", wrong_attempt

        if deposit_amount <= 0:
            return False, "Please enter a valid amount. ", wrong_attempt

        if deposit_amount > 0 and deposit_amount <= 50:
            return False, "Deposit amount is too low. ", wrong_attempt

        if deposit_amount > 25000:
            return False, "Deposit amount exceeds the maximum limit.", wrong_attempt

        if round(deposit_amount, 2) != deposit_amount:
            return False, "Maximum 2 decimal places. Try again. ", wrong_attempt

        if validation: 
            return True, "Valid deposit amount. ", wrong_attempt

        verified, wrong_attempt, message = PLACEHOLDER_password_input(password, wrong_attempt, password_attempt, 60, password_checker)
            
        #TRANSACTION_deposit_description = input("Transaction description goes here")
        if not verified: 
            return False, message, wrong_attempt
        
        ACCOUNT_BANK[username]["balance"] += deposit_amount
        return True, "Deposit successful! ", wrong_attempt

def TRANSACTION_withdraw(username, password, wrong_attempt, password_attempt, password_checker):
     while True: 
        try: 
            withdraw_amount = float(input("Enter withdraw amount (RM) [min value: 1]: "))
        except ValueError:
            print("Please enter numbers only (e.g. 100, 499.99). ")
            continue
          
        if not math.isfinite(withdraw_amount):
            print("Please enter a  valid amount.")
            continue
          
        if withdraw_amount < 1:
            print("Withdraw amount is too low. ")
            continue
          
        if withdraw_amount > 5000:
            print("Withdraw amount exceeds the current balance.")
            continue
          
        if round(withdraw_amount, 2) != withdraw_amount:
            print("Maximum 2 decimal places. Try again. ")
            continue
          
        if withdraw_amount >= 1:
            PLACEHOLDER_password_input(password, wrong_attempt, password_attempt, 60, password_checker)
            #print(f"RM{withdraw_amount} has been withdrawn.")
            #TRANSACTION_withdraw_description = input("Transaction description goes here")
            pass


        if withdraw_amount > ACCOUNT_BANK[username]["balance"]:
            print("Insufficient money to withdraw. Do you wish to cancel transaction?")
            withdraw_cancel_validation = input("Please enter 'yes' or 'no': ").lower()
            if withdraw_cancel_validation == "yes":
                print("Transaction has been cancelled. ")
                break
            elif withdraw_cancel_validation == "no":
                print("Resuming...")
            else: 
                print("Invalid input. ")
                continue
            continue

        ACCOUNT_BANK[username]["transaction_daily"] = withdraw_amount
        ACCOUNT_BANK[username]["balance"] -= withdraw_amount
        TRANSACTION_weekday = datetime.datetime.today().strftime("%A").lower()
        ACCOUNT_BANK[username]["spending_current"][TRANSACTION_weekday] += withdraw_amount
        break
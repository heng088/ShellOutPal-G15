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
def PLACEHOLDER_username():
    username = input("Enter username: ")
    password = input("Enter password: ")
    wrong_attempt=0
    password_attempt = 3
    return username, password, wrong_attempt, password_attempt

def PLACEHOLDER_password_input(password, wrong_attempt, password_attempt, waiting_time):
    while True:
        if wrong_attempt == password_attempt: 
                    print(f"Too many failed attempts. Please try again in {waiting_time} seconds.")
                    time.sleep(waiting_time)
                    waiting_time *= 2 #Maybe for final password, have timer be 1, 2, 5, 10 minutes and then forced logout?
                    wrong_attempt = 2
                    continue
        
        password_checker = input("Please enter your password: ")

        if password_checker != password:
            wrong_attempt += 1
            print(f"Wrong password. {3-wrong_attempt} tries remaining. ")
            continue

        if password_checker == password: 
            wrong_attempt = 0
            break
            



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



def TRANSACTION_deposit(username, password, wrong_attempt, password_attempt):
    while True: 
        try: 
            deposit_amount = float(input("Enter deposit amount (RM) [min value: 50] [max value: 25000]: "))
        except ValueError:
            print("Please enter numbers only (e.g. 100, 499.99). ")
            continue

        if not math.isfinite(deposit_amount):
            print("Please enter a  valid amount.")
            continue

        if deposit_amount <= 0:
            print("Please enter a valid amount. ")
            continue

        if deposit_amount > 0 and deposit_amount <= 50:
            print("Deposit amount is too low. ")

        if deposit_amount > 25000:
            print("Deposit amount exceeds the maximum limit.")
            continue

        if round(deposit_amount, 2) != deposit_amount:
            print("Maximum 2 decimal places. Try again. ")
            continue

        if deposit_amount > 50:
            PLACEHOLDER_password_input(password, wrong_attempt, password_attempt, 60)
            pass
            
        #TRANSACTION_deposit_description = input("Transaction description goes here")
        
        ACCOUNT_BANK[username]["balance"] += deposit_amount
        break

def TRANSACTION_withdraw(username, password, wrong_attempt, password_attempt):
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
            PLACEHOLDER_password_input(password, wrong_attempt, password_attempt, 60)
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
        break
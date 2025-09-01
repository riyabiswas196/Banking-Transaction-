import os
import datetime
import platform
import mysql.connector
import pandas as pd
from datetime import date  # To find date difference in days

# Connect to database
mydb = mysql.connector.connect(
    host="localhost",
    user="root",
    passwd="",
    database="bank"
)

mycursor = mydb.cursor()
Cdate = datetime.datetime.now()  # Current date and time


# Function to set the date as: DD-MM-YYYY
def Set_DateFormat(d1, m1, y1):
    d11, m11, y11 = str(d1), str(m1), str(y1)
    if len(d11) == 1:
        d11 = '0' + d11
    if len(m11) == 1:
        m11 = '0' + m11
    return d11 + '-' + m11 + '-' + y11


# Function to create a new account
def New_Customer_Entry():
    L = []
    Accno = int(input("Enter the account number : "))
    L.append(Accno)
    Name = input("Enter the customer name: ")
    L.append(Name)
    Age = int(input("Enter age of the customer : "))
    L.append(Age)
    Occupation = input("Enter the customer occupation : ")
    L.append(Occupation)
    Address = input("Enter address of the customer : ")
    L.append(Address)
    MobileNo = int(input("Enter mobile number : "))
    L.append(MobileNo)
    AadharNo = int(input("Enter the Aadhar number "))
    L.append(AadharNo)
    Amount = float(input("Enter the deposit amount : "))
    L.append(Amount)
    AccountType = input("Enter the account type (Savings/Current) : ")
    L.append(AccountType)
    CurDt = str(Cdate)[0:10]
    L.append(CurDt)

    cust = tuple(L)
    sql = """Insert into account
             (Accno, Name, Age, Occupation, Address, MobileNo, AadharNo, Amount, AccountType, dt_of_Open)
             values (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""
    mycursor.execute(sql, cust)
    mydb.commit()


# Function to display account details
def View_Customers():
    print("Select a search criteria: ")
    print("1. Acc no")
    print("2. Name")
    print("3. Mobile")
    print("4. Aadhar")
    print("5. View All")
    ch = int(input("Enter the choice : "))

    if ch == 1:
        s = int(input("Enter account no.: "))
        mycursor.execute("select * from account where Accno=%s", (s,))
    elif ch == 2:
        s = input("Enter Name : ")
        mycursor.execute("select * from account where Name=%s", (s,))
    elif ch == 3:
        s = int(input("Enter mobile no.: "))
        mycursor.execute("select * from account where MobileNo=%s", (s,))
    elif ch == 4:
        s = input("Enter aadhar no.: ")
        mycursor.execute("select * from account where AadharNo=%s", (s,))
    elif ch == 5:
        mycursor.execute("select * from account")

    res = mycursor.fetchall()
    df = pd.DataFrame(res, columns=['Accno','Name','Age','Occupation','Address','MobileNo',
                                    'AadharNo','Amount','AccountType','dt_of_open'])
    print("The Customer details are as follows : ")
    print(df)
    runAgain()


# Function to modify Address or Mobile of customer
def Modify_Account():
    Accno = int(input("Enter the account number : "))
    print("Select the option to update : ")
    print("1. Address")
    print("2. Mobile")
    ch = int(input("Enter the choice : "))

    if ch == 1:
        Naddress = input("Enter new address : ")
        query = "update account set Address=%s where Accno=%s"
        mycursor.execute(query, (Naddress, Accno))
        mydb.commit()
    elif ch == 2:
        NMobile = input("Enter new mobile no.: ")
        query = "update account set MobileNo=%s where Accno=%s"
        mycursor.execute(query, (NMobile, Accno))
        mydb.commit()
    else:
        print("Wrong operation")
    runAgain()


# Function to deposit/withdrawal
def Daily_Transaction():
    dd, mm, yy = Cdate.day, Cdate.month, Cdate.year
    pDt = Set_DateFormat(dd, mm, yy)
    print('Date:', pDt)

    L = []
    TAccno = int(input("Enter the account number : "))
    L.append(TAccno)

    df = pd.read_sql("select Amount from account where Accno = " + str(TAccno), mydb)
    TAmount = float(input("Enter the amount: "))
    L.append(TAmount)

    CurDt = str(Cdate)[0:10]
    L.append(CurDt)

    Tran_Type = input("Enter the transaction type Deposit/Withdrawal ").strip()
    L.append(Tran_Type)

    Description = input("Enter the transaction description : ").strip()
    L.append(Description)

    if Tran_Type.lower() == 'deposit':
        Balance = int(df['Amount']) + TAmount
        mycursor.execute("update account set Amount=%s where Accno=%s", (Balance, TAccno))
        L.append(Balance)
        sql = """Insert into transaction (Accno, Trans_Amount, Dt_Tran, Tran_Type, Description, Balance)
                 values (%s, %s, %s, %s, %s, %s)"""
        mycursor.execute(sql, tuple(L))
        mydb.commit()
        runAgain()

    elif Tran_Type.lower() == 'withdrawal':
        Balance = int(df['Amount']) - TAmount
        mycursor.execute("update account set Amount=%s where Accno=%s", (Balance, TAccno))
        mydb.commit()
        L.append(Balance)
        sql = """Insert into transaction (Accno, Trans_Amount, Dt_Tran, Tran_Type, Description, Balance)
                 values (%s, %s, %s, %s, %s, %s)"""
        mycursor.execute(sql, tuple(L))
        mydb.commit()
        runAgain()


# Function to display statement of all accounts
def DisplayRecord():
    mysqldb = mysql.connector.connect(host="localhost", user="root", password="", database="bank")
    mycursor = mysqldb.cursor()
    try:
        mycursor.execute("select * from transaction")
        result = mycursor.fetchall()
        print("Account No  Trans_Amount  Date_Tran  Tran_Type  Description  Balance")
        for i in result:
            print(i[0], i[1], i[2], i[3], i[4], i[5])
    except:
        print('Error: Unable to fetch data.')
    mysqldb.close()


# Run again option
def runAgain():
    runAgn = input("\nDo you want to continue y/n: ")
    if runAgn.lower() == 'y':
        if platform.system() == "Windows":
            os.system('cls')
        else:
            os.system('clear')
        MenuSet()
    else:
        print("Bye Have a Nice Day")
        mycursor.close()
        mydb.close()


# Menu
def MenuSet():
    print("\n=====================================")
    print(" Banking Transaction System")
    print("=====================================")
    print("1 : Add Customer")
    print("2 : View Customer Details")
    print("3 : Deposit/Withdrawal of money")
    print("4 : Bank Statement of a Customer")
    print("5 : Modify Address or Phone Number of Customer")

    opt = input("Enter your choice: ")
    if opt == '1':
        New_Customer_Entry()
    elif opt == '2':
        View_Customers()
    elif opt == '3':
        Daily_Transaction()
    elif opt == '4':
        DisplayRecord()
    elif opt == '5':
        Modify_Account()
    else:
        print("Invalid input. Bye")
        runAgain()


# Start program
MenuSet()

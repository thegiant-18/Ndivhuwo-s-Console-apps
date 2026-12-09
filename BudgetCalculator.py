class Budget:
    def __init__ (self):
        self.entries = [] # Intializes an empty list to store the buget entries.

    def add_entry(self, userCode, grossIncome):
        self.entries.append({"userCode": userCode, "grossIncome": grossIncome}) # Appends a new dictionary that represents a budget entry to the list

    def calculate_income_tax(self, grossIncome):
        annualIncome = grossIncome *12 # Converts the monthy income to annual income

        # Apply tax brackets based of the annual income
        if annualIncome <= 237100:
            return 0
        elif annualIncome <= 370500:
            return (42678 + (annualIncome - 237100) * 0.26) / 12
        elif annualIncome <= 512800:
            return (77362 + (annualIncome - 370500) * 0.31) / 12
        elif annualIncome <= 673000:
            return (121475 + (annualIncome - 512800) * 0.36) / 12
        elif annualIncome <= 857900:
            return (179147 + (annualIncome - 673000) * 0.39) / 12
        elif annualIncome <= 1817000:
            return (251258 + (annualIncome - 857900) * 0.41) / 12
        else:
            return (644489 + (annualIncome - 1817000) * 0.45) / 12
    
    def calculate_expenses(self, incomeafterTax):
        #Create a dictionary for the expenses category to be stored.
        expenses = {
            "Utilities": incomeafterTax * 0.05,
            "Rent/Housing": incomeafterTax * 0.15,
            "Transportation": incomeafterTax * 0.30,
            "Healthcare": incomeafterTax * 0.03,
            "Groceries": incomeafterTax * 0.10,
            "Communication": incomeafterTax * 0.02,
        }
        return expenses # Return the dictionary containg the calculated expenses
    
    def display_budget(self, userCode):
        for entry in self.entries: 
            if entry["userCode"] == userCode:
                grossIncome = entry["grossIncome"]
                incomeTax = self.calculate_income_tax(grossIncome)
                incomeafterTax = grossIncome - incomeTax
                expenses = self.calculate_expenses(incomeafterTax)
                totalExpenses = sum(expenses.values())
                netIncome = incomeafterTax - totalExpenses

                # Print the budget details
                print(f"Monthly Budget for User Code: {userCode}")
                print(f"Gross Monthly Income: R{grossIncome:.2f}")
                print(f"Income Tax: R{incomeTax:.2f}")
                print(f"Gross Income After Tax: R{incomeafterTax:.2f}")
                print("Expenses:")
                for category, amount in expenses.items():
                    print(f" {category}: R{amount:.2f}")
                print(f"Total Expenses: R{totalExpenses:.2f}")
                print(f"Net Income: R{netIncome:.2f}")
                print("-" * 30)
                return
        print(f"User code {userCode} not found.") # Prints all messages if the user code is not found

def main():
    budget_calculator = Budget()

    # Starts an infinite loop to keep the application running
    while True:
        print("\nBudget Calculator Menu:")
        print("1. Create New Budget Entry")
        print("2. Display Budget")
        print("3. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            userCode = input("Enter user code: ")
            try:
                grossIncome = float(input("Enter gross monthly income: "))
                budget_calculator.add_entry(userCode, grossIncome)
                print("Budget entry added successfully.")
            except ValueError:
                        print("Invalid input for gross monthly income. Please enter a number")
        elif choice == "2":
            userCode = input("Enter user code to display budget: ")
            budget_calculator.display_budget(userCode)
        elif choice == "3":
            print("Extiting application.")
            break
        else:
            print("Invalid choice Please try again")

if __name__ == "__main__":
    main()

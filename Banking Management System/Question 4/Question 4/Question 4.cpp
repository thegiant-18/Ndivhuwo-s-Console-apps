#include <iostream>
#include <iomanip>
#include <string>

using namespace std;

//Functions for the menu
void createAccount(string& name, int& accountNumber, double& balance);
void displayAccountDetails(const string& name, const int& accountNumber, const double& balance);
void showBalance(double balance);
double deposit();
double withdraw(double balance);

int main() {
	string name; 
	int accountNumber;
	double balance = 0;
	int choice = 0;

	do {
		//Display the menu and select the choice.
		cout << "--Banking Management System--\n";
		cout << "1. Create Account\n";
		cout << "2. Deposit Money\n";
		cout << "3. Withdraw Money\n";
		cout << "4. Check Balance\n";
		cout << "5. Display Account details\n";
		cout << "6. Exit\n";
		cin >> choice;

		cin.clear();
		fflush(stdin);

		switch (choice) {
		case 1: createAccount(name, accountNumber, balance);
			break;
		case 2: balance += deposit();
			showBalance(balance);
			break;
		case 3: balance -= withdraw(balance);
			showBalance(balance);
			break;
		case 4: showBalance(balance);
			break;
		case 5: displayAccountDetails(name, accountNumber, balance);
			break;
		case 6: cout << "Thank you for visiting\n";
			break;
		default: cout << "Invalid choice\n";
		}
	} while (choice != 6);
	
	return 0;
}
//Function to create the account.
void createAccount(string& name, int& accountNumber, double& balance){
	cout << "Enter your name: \n";
	cin >> name;

	cout << "Enter your account number: \n";
	cin >> accountNumber;

	cout << "Enter initail balance: \n";
	cin >> balance;
}
//Function to display the account details.
void displayAccountDetails(const string& name, const int& accountNumber, const double& balance) {
	cout << "Name: " << name << endl;
	cout << "Account Number: " << accountNumber << endl;
	cout << "Balance: R" << setprecision(2) << fixed << balance << endl;
}
//Function to show the balance of the account.
void showBalance(double balance) {
	cout << "Your Balance is: R" << setprecision(2) << fixed << balance << '\n';
}
//Function for the deposit the money.
double deposit() {
	
	double amount = 0;

	cout << "Enter amount deposited: ";
	cin >> amount;
	//Makes sure that they can deposit an amount that is greater 0.
	if (amount > 0) {
		return amount;
	}
	else {
		cout << "That is not a valid amount: ";
		return 0;
	}

	return amount;
}
//Function to withdraw the money.
double withdraw(double balance) {
	
	double amount = 0;

	cout << "Enter amount withdrawn: ";
	cin >> amount;
	//This function is to make sure  the user does not withdraw more than the balance.
	if (amount > balance) {
		cout << "Insufficient funds\n";
		return 0;
	}
	//Function that makes sure user does not enter an invalid amount'
	else if (amount < 0) {
		cout << "That's not a valid amount\n";
		return 0;
	}
	else {
		return amount;
	}
}

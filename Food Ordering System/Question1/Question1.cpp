#include <iostream>
#include <fstream>
#include <iomanip>

using namespace std;

//Constant
const double DISCOUNT_RATE = 0.10;
const double DISCOUNT_THRESHOLD = 100.00;
const double COFFEE_PRICE = 15.00;
const double SANDWICH_PRICE = 30.00;
const double SALAD_PRICE = 25.00;
const double JUICE_PRICE = 10.00;
const double MUFFIN_PRICE = 20.00;
const double PIZZA_PRICE = 35.00;
const double SOUP_PRICE = 18.00;
const double BURGER_PRICE = 40.00;

// Function to display items on the menu
void displayMenu() {
	cout << "Menu:\n";
	cout << "1. Coffee - R" << COFFEE_PRICE << endl;
	cout << "2. Sandwich - R" << SANDWICH_PRICE << endl;
	cout << "3. Salad - R" << SALAD_PRICE << endl;
	cout << "4. Juice - R" << JUICE_PRICE << endl;
	cout << "5. Muffin - R" << MUFFIN_PRICE << endl;
	cout << "6. Pizza - R" << PIZZA_PRICE << endl;
	cout << "7. Soup - R" << SOUP_PRICE << endl;
	cout << "8. Burger - R" << BURGER_PRICE << endl;
}

//Function to get prices of the selected Item
double getItemPrice(int itemNumber) {
	switch (itemNumber) {
	case 1: return COFFEE_PRICE;
	case 2: return SANDWICH_PRICE;
	case 3: return SALAD_PRICE;
	case 4: return JUICE_PRICE;
	case 5: return MUFFIN_PRICE;
	case 6: return PIZZA_PRICE;
	case 7: return SOUP_PRICE;
	case 8: return BURGER_PRICE;
	default: return 0.0;
	}
}

int main() {
	string name, surname;
	int numItems;
	double totalBill = 0.0;
	
	//Prompt customer to enter their details
	cout << "Enter your name: ";
	cin >> name;
	cout << "Enter your surname: ";
	cin >> surname;
	
	//Prompt user to enter number of items ordered (up to 8)
	cout << "How many items are you ordering? (up to 8): ";
	cin >> numItems;

	if (numItems < 1 || numItems > 8) {
		cout << "Invalid number of items. Please restart the program and enter up to 8 items." << endl;
		return 1;
	}

	//Display the Menu
	displayMenu();

	//Process each item that is selected
	for (int i = 0; i < numItems; ++i) {
		int itemNumber;
		cout << "Select item #" << (i + 1) << ": ";
		cin >> itemNumber;

		if (itemNumber < 1 || itemNumber > 8) {
			cout << "Invalid item number. Please restart the program." << endl;
			return 1;
		}

		totalBill += getItemPrice(itemNumber);
	}

	//Apply discount if the total bill surpasses the threshold
	double discount = 0.0;
	if (totalBill > DISCOUNT_THRESHOLD) {
		discount = totalBill * DISCOUNT_RATE;
	}
	double finalBill = totalBill - discount;

	//Display the total bill
	cout << fixed << setprecision(2);
	cout << "Total bill: R" << totalBill << endl;
	if (discount > 0) {
		cout << "Discount applied: R" << discount << endl;
	}
	cout << "Final bill after the discount: R" << finalBill << endl;

	//Write file
	ofstream file("CafeteriaBill.txt");
	if (file.is_open()) {
		file << "Customer name: " << name << " " << surname << endl;
		file << "Total Bill: R" << finalBill << endl;
		file.close();
		cout << "The bill has been written to CafeteriaBill.txt" << endl;
	}
	else {
		cout << "Error: Could not open file to write bill." << endl;
	}

	return 0;
}
